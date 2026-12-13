"""A three-dimensional cloud study for the morning travelling shot.
Compute a sun shadow through each vapour slice, then integrate sky and sunlight
along the camera's angular rays. The three stored channels are lighting
coefficients. The Blender world evaluates colour, haze and cloud drift.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from pathlib import Path
import cv2 as cv
import sys,time
cv.setNumThreads(1)
OUTPUT=Path(__file__).resolve().parents[1]/'work'/'maps'
def sat(v):return np.clip(v,0,1)
def soft(v):
    u=sat(v)
    return u*u*(3-2*u)

def transport(raw,seed=1337):
    """Anti-alias optical coefficients and add a final octave of turbulent drift.
    Slices are spaced vertically. A ray covers a wider angular interval per
    step at the top of the sky than at the horizon."""
    data=cv.imread(str(raw),cv.IMREAD_UNCHANGED).astype('f')*(1/65535.)
    h,w=data.shape[:2]
    fraction=np.linspace(1.,0.,h,dtype='f')[:,None,None]
    # Integrate overlapping angular footprints before the world shader.
    a=cv.GaussianBlur(data,(5,21),.614,sigmaY=2.69)
    b=cv.GaussianBlur(data,(5,39),.824,sigmaY=5.64)
    optical=a+(b-a)*soft((fraction-.143)*1.61)
    rng=np.random.default_rng(seed)
    def curl():
        q=np.zeros((h,w),'f')
        for size,strength in ((19,7.37),(43,4.85),(93,2.91),(197,1.56),(423,1.13),(883,.711)):
            q+=cv.resize(rng.standard_normal((size,round(w*size/h)),dtype='f')*strength,(w,h),interpolation=cv.INTER_CUBIC)
        return q
    x=curl()+np.arange(w,dtype='f')[None,:]
    y=curl()*.686+np.arange(h,dtype='f')[:,None]
    integrated=cv.remap(optical,x,y,cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
    # Keep a pool of open blue between the warm rims of the two main banks.
    bearing=x*(115./w)+61.;alt=20.5625-y*(21.5625/h)
    clear=np.exp(-((bearing-119.3)/9.971)**2-((alt-9.78)/3.918)**2)
    integrated*=1.-.594*clear[:,:,None]
    return sat(integrated)
def publish(file):
    data=transport(file)
    target=OUTPUT/'Cumulus.png'
    assert cv.imwrite(str(target),(data*65535+.5).astype('uint16'),[cv.IMWRITE_PNG_COMPRESSION,3])
    print('Packed sky lighting',target,data.shape,flush=True)

def cloud(fine=1.0,seed=23727):
    # Distances in kilometres, with positive y facing north.
    t=time.monotonic()
    rng=np.random.default_rng(seed)
    nx=int(2304*fine);ny=int(1728*fine)
    n=int(78*fine**.61)
    w=int(6144*fine);h=int(1152*fine)
    dx=52./nx
    y,x=(np.arange(k,dtype='f') for k in (ny,nx))
    x=x[None,:]*dx-34;y=y[:,None]*dx-.15
    a=np.deg2rad(np.linspace(61,176,w,dtype='f')[None,:])
    el=np.deg2rad(np.linspace(20.5625,-1,h,dtype='f')[:,None])
    v=1./np.maximum(.006,np.tan(el))
    dirx=np.cos(a)*v;diry=np.sin(a)*v
    # Envelope of a ragged weather front near the hills and high detached heads.
    def field(n,m,s=1.):
        return cv.resize(rng.standard_normal((m,n),dtype='f')*s,(nx,ny),interpolation=cv.INTER_CUBIC)
    def patch(az,dist,l,b):
        aa=np.deg2rad(az);c,q=np.cos(aa),np.sin(aa)
        return np.exp(-((x*c+y*q-dist)/l)**2-((x*q-y*c)/b)**2)
    weather=field(8,7,.133)+field(21,16,.077)+field(56,42,.038)
    weather+=.348*patch(140,12.849,4.474,3.126)+.312*patch(104,16.14,3.429,2.1)
    weather+=.283*patch(79,7.36,2.31,1.81)+.214*patch(115,24.3,6.712,6.257)
    weather-=.197*patch(120,12.61,4.2,2.357)
    weather+=.102*soft((y-15)/9)
    base=1.291+field(11,10,.048)+field(46,34,.012)
    # Continuous lattices interpolate along z, with small scales at the
    # cloud boundaries. A rounded cap rises further where there is more vapour.
    class Field:
        def __init__(self,width,weight):
            self.size=(int(width*.75),width)
            self.weight=weight;self.rate=width/46.4
            self.rng=np.random.default_rng(seed+width*111)
            self.last=None
        def plane(self):
            return self.rng.standard_normal(self.size,dtype=np.float32)*self.weight
        def at(self,z):
            u=(3.35-z)*self.rate
            idx=int(u);v=u-idx
            if idx!=self.last:
                self.p=self.plane() if self.last is None else self.q
                self.q=self.plane();self.last=idx
            # Smoothsteps avoid visible slabs between neighbouring slices.
            v=v*v*(3-2*v)
            a=cv.addWeighted(self.p,1-v,self.q,v,0)
            return cv.resize(a,(nx,ny),interpolation=cv.INTER_CUBIC if self.rate<8 else cv.INTER_LINEAR)
    lattices=[Field(width,weight) for width,weight in [(22,.113),(43,.095),(89,.062),(161,.043),
                    (342,.03),(601,.023),(1142,.017),(1717,.012)]]
    depth=np.zeros((ny,nx),'f')
    direct=np.zeros((h,w),'f');ambient=direct.copy();opacity=direct.copy()
    # Advect the sun's optical depth down through the column.
    az,alt=np.deg2rad([-129.7,23.25])
    dz=(3.32-1.11)/n
    step=dz/(np.tan(alt)*dx)
    projection=np.float32([[1,0,step*np.cos(az)],[0,1,step*np.sin(az)]])
    mag=1/np.maximum(np.sin(el),.023)
    for k in range(n):
        z=3.32-(k+.5)*dz
        rise=z-base
        vapor=weather.copy()
        for lattice in lattices:vapor+=lattice.at(z)
        upper=(np.maximum(.0,rise-.289)*.435)**1.409
        lower=(np.maximum(0,.141-rise)*5.21)**1.32
        body=soft((vapor-upper-lower-.136)*5.74)
        body*=soft((rise+.05)*7.5)*soft((3.191-z)*4.01)
        depth=cv.warpAffine(depth,projection,(nx,ny),flags=cv.WARP_INVERSE_MAP|cv.INTER_LINEAR)
        stepdepth=body*(dz*8.46/np.sin(alt))
        depth+=.5*stepdepth
        sun=np.exp(-depth)
        fill=.286+.473*np.exp(-.421*depth)+.144*sat(rise*.86)
        depth+=.5*stepdepth
        # The nearest slices are last. Scatter in proportion to the light
        # reaching that voxel and integrate back-to-front along each ray.
        xx=(dirx*z+34.)/dx;yy=(diry*z+.15)/dx
        def project(channel):return cv.remap(channel,xx,yy,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
        alpha=1-np.exp(project(body)*(-dz*8.46)*mag)
        mist=np.exp(-.0223*z*v)*soft((37.7-z*v)/8.714)
        trans=1-alpha
        opacity*=trans;opacity+=alpha*mist
        ambient*=trans;ambient+=alpha*mist*project(fill)
        direct*=trans;direct+=alpha*mist*project(sun)
        if k%10==0:print('Vapour',k+1,'of',n,'seconds',round(time.monotonic()-t,2),flush=True)
    data=cv.merge([opacity,ambient,direct])
    file=OUTPUT.parent/('Transport.png' if fine==1. else 'Light study.png')
    assert cv.imwrite(str(file),(65535*sat(data)+.5).astype('uint16'),[cv.IMWRITE_PNG_COMPRESSION,4])
    print('Stored sky coefficients',file,w,h,np.round(data.mean((0,1)),4),round(time.monotonic()-t,2),flush=True)
    if fine==1.:publish(file)
if __name__=='__main__':
    if '--integrate' in sys.argv:publish(OUTPUT.parent/'Transport.png')
    else:cloud(float(sys.argv[1]) if len(sys.argv)>1 else 1.)
