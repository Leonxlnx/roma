"""Optical finishing pipeline, designed in display space for the AgX master."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
import math,sys,functools,datetime,time,subprocess,shutil,json
import numpy as np
import cv2 as cv
cv.setNumThreads(2)
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Film'
WORK=ROOT/'work'
FPS=40 if '--40' in sys.argv else 25
FRAMES=WORK/('frames40' if FPS==40 else 'frames')
TAKES=tuple(1+round((k-1)*FPS/25) for k in (1,121,201,281,441,521,641,761,881,1001))
# The passage and crane move share a path and exposure at their handover.
CUTS=tuple(f for f in TAKES if f!=TAKES[3])
def shot(f):return min(8,max(i for i,t in enumerate(TAKES) if t<=f))
def sat(x):return np.clip(x,0.,1.)
def ramp(x,a,b):return sat((x-a)/(b-a))
def grey(bgr):return cv.transform(bgr,np.array([[.0722,.7152,.2126]],np.float32))
def mix(a,b,x):return a+(b-a)*x
def read(file):
    image=cv.imread(str(file),cv.IMREAD_UNCHANGED)
    if image is None:raise ValueError(file)
    return image[:,:,:3].astype('f')*(1/65535 if image.dtype==np.uint16 else 1/255)
@functools.lru_cache(maxsize=3)
def frame(f):
    bgr=read(FRAMES/('ROMA_%04d.png'%f))
    if bgr.shape!=(1080,1920,3):raise ValueError(f'Frame {f} is not full size')
    motion=cv.resize(grey(bgr),None,fx=.5,fy=.5,interpolation=cv.INTER_AREA)
    return bgr,(motion*255+.5).astype('uint8')
@functools.lru_cache(maxsize=3)
def pix(w,h):
    return cv.merge(np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f')))
def match(curr,before,after,method='balanced'):
    # Warp the two adjacent exposures to the time of the *current* rendered frame.
    # No time synthesis or frame insertion.
    image,base=curr
    h,w=image.shape[:2]
    lum=grey(image)
    points=pix(w,h)
    val=image.copy()
    weights=np.ones_like(lum)
    for incoming in (before,after):
        if incoming is None:continue
        ref,ng=incoming
        flow=cv.DISOpticalFlow.create(cv.DISOPTICAL_FLOW_PRESET_FAST)
        flow.setFinestScale(0 if method=='precise' else 1)
        flow.setVariationalRefinementIterations(3)
        motion=flow.calc(base,ng,None)
        coords=cv.resize(motion,(w,h),interpolation=cv.INTER_LINEAR)*2+points
        sample=cv.remap(ref,coords,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
        # Reject changes at occluding edges and preserve highlights
        diff=cv.absdiff(lum,grey(sample))
        mass=cv.boxFilter(diff,-1,(5,5))
        weight=.68/(1+((diff+mass)*14.25)**2)
        weight*=1-ramp(diff,.054,.126)
        weights+=weight
        val+=sample*weight[:,:,None]
    return val/weights[:,:,None]
def temporal(f):
    return match(frame(f),frame(f-1) if f not in CUTS else None,frame(f+1) if f+1 not in CUTS else None,'precise')
def blur(a,r):
    h,w=a.shape[:2]
    if r<2.8:return cv.GaussianBlur(a,(0,0),r)
    q=min(16,int(r/1.53))
    b=cv.resize(a,(w//q,h//q),interpolation=cv.INTER_AREA)
    return cv.resize(cv.GaussianBlur(b,(0,0),r/q),(w,h),interpolation=cv.INTER_LINEAR)
def bgr(b,g,r):return np.array((b,g,r),dtype=np.float32)
@functools.lru_cache(maxsize=3)
def coords(w,h):
    x=np.arange(w,dtype='f')[None,:]/w
    y=np.arange(h,dtype='f')[:,None]/h
    return x,y
def roll(a):
    high=np.maximum(0,a-.87)
    return a-high+.13*high/(high+.13)
def stock(a,f,style=1,grain=True):
    if not style:return a
    s=shot(f)
    u=(f-TAKES[s])/(TAKES[s+1]-TAKES[s])
    d_exit=max(0.,min(1.,((f-1)*25/FPS-252.)/43.))
    d_exit=d_exit*d_exit*(3.-2.*d_exit)
    h,w=a.shape[:2]
    scale=w/1920
    x,y=coords(w,h)
    # Three optical bands, in pixels at 1080p
    tone=grey(a)
    local=tone-blur(tone,15*scale)
    small=tone-blur(tone,.92*scale)
    peak=tone-blur(tone,3.8*scale)
    # Very gentle micro-contrast enhancement after temporal filtering
    detail=(.237*small+.077*peak+.073*local)/(1+1.55*np.abs(peak))
    detail*=.68+.37*ramp(tone,.105,.52)
    # Print response curve
    curve=[(0,.026),(.067,.064),(.172,.127),(.277,.214),(.416,.384),(.50,.491),(.61,.636),(.748,.798),(.886,.927),(.962,.984),(1,1.023)]
    if style==2:curve=[(0,.033),(.104,.09),(.26,.205),(.411,.386),(.512,.52),(.621,.66),(.86,.917),(.976,.99),(1,1.012)]
    if style==3:curve=[(0,.022),(.08,.063),(.18,.139),(.365,.335),(.505,.515),(.67,.723),(.89,.936),(1,1)]
    corridor=[(0,.032),(.085,.084),(.18,.159),(.34,.309),(.50,.512),(.68,.752),(.91,.957),(1,1.012)]
    if s==2 and d_exit==0:curve=corridor
    base=np.interp(tone,*zip(*curve)).astype('f')
    if 0.<d_exit<1.:
        base=mix(np.interp(tone,*zip(*corridor)).astype('f'),base,d_exit)
    shadow=(1-ramp(tone,.116,.525))*(.61+.39*ramp(tone,.03,.184))
    mid=4*tone*(1-tone)
    highlight=ramp(tone,.478,.815)
    sat1=(1.084 if style==1 else 1.16 if style==2 else .93)
    chroma=a-tone[:,:,None]
    amount=(sat1+.067*mid-.164*ramp(a.max(axis=2)-a.min(axis=2),.248,.565))
    # Hues are preserved in the stone. Bring warm natural ambers into sunlight and slate blue into shade.
    v=(base+detail)[:,:,None]+chroma*amount[:,:,None]
    grade1=[(0,0,0),(.039,.017,-.015),(.051,.026,-.024),(.024,.012,-.01)][style]
    grade2=[(0,0,0),(-.036,.004,.028),(-.052,.008,.035),(-.017,.003,.021)][style]
    v+=shadow[:,:,None]*bgr(*grade1)+highlight[:,:,None]*bgr(*grade2)
    if style==1:v+=mid[:,:,None]*bgr(.003,.007,-.005)
    if style==3:v+=mid[:,:,None]*bgr(.008,.003,.003)
    # Diffusion from bright stone and glints off metal, filtered at three radii
    lamp=(ramp(tone,.585,.939)**2.4)
    hot=blur(lamp,3.35*scale)*.032+blur(lamp,19.5*scale)*.115+blur(lamp,75.2*scale)*.098
    if s in [2,3,5]:hot*=1.24
    v+=(1-v)*hot[:,:,None]*bgr(.711,.899,1.16)
    # Off-axis glow at the edge facing the sun
    dx,dy,energy=[(-.134,.063,.149),(1.14,-.111,.182),(.5,.375,.028),(-.115,-.14,.093),(-.1,-.114,.061),(-.115,-.03,.095),(-.11,.044,.127),(.055,-.295,.066),(1.105,.117,.209)][s]
    r=(x-dx)**2+(y-dy)**2*.31640625
    light=energy*(.636*np.exp(-r*6.842)+.43*np.exp(-r*24.3))
    if 0.<d_exit<1.:
        def glow(a,b,w):
            r=(x-a)**2+(y-b)**2*.31640625
            return w*(.636*np.exp(-r*6.842)+.43*np.exp(-r*24.3))
        light=mix(glow(.5,.375,.028),glow(-.115,-.14,.093),d_exit)
    if s==1:light*=1.11+.28*math.cos(u*math.pi)
    if s==8:light*=.716+u*.536
    if style==3:light*=.49
    v+=(1-v)*light[:,:,None]*bgr(.384,.702,1.126)
    # Optical falloff gently concentrates contrast towards the monument
    d=(x-.506)**2*2.15+(y-.468)**2*1.651
    fall=1-.19*d**1.46
    v*=fall[:,:,None]
    v=roll(v)
    # Subtle scan grain is deterministic by frame index
    if grain:
        rng=np.random.default_rng(f+10257)
        noise=rng.standard_normal((h,w),dtype='f')
        noise=cv.GaussianBlur(noise,(3,3),max(.31,.403*scale))
        v+=(noise*(.00206+.00113*mid))[:,:,None]
    return sat(v)
def save(file,im,amount=1):
    im=np.uint8(np.clip(im*255+.5,0,255))
    if not cv.imwrite(str(file),im,[cv.IMWRITE_PNG_COMPRESSION,amount] if str(file).endswith('.png') else [cv.IMWRITE_JPEG_QUALITY,96]):raise OSError(file)
def proof():
    samples=WORK/'samples'
    names,fs=['last_0001','w_0154','p_0201','last_0384','last_0470','last_0607','last_0725','w_0807','w_1000'],[1,154,201,384,470,607,725,807,1000]
    for j in range(3):
        frames=[]
        for i in [j,j+3,j+6]:
            v=read(samples/(names[i]+'.png'))
            frames.append(np.hstack([cv.resize(stock(v,fs[i],style),(468,263),interpolation=cv.INTER_AREA) for style in range(4)]))
        save(samples/('finish'+str(j)+'.jpg'),np.vstack(frames))
if __name__=='__main__':proof()
