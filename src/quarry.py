"""Tileable mineral, plaster, wood, linen and sand fields. All generated mathematically."""
from pathlib import Path
import cv2 as cv
import numpy as np
rng=np.random.default_rng(59118)
out=Path(__file__).resolve().parents[1]/'work'/'maps';out.mkdir(exist_ok=True)
def reset(n):
    global N,x,y
    N=n
    y,x=np.mgrid[0:N,0:N].astype('f')/N
def p(u,v):return np.clip(u,0,v)
def sat(u):return np.clip(u,0,1)
def field(n,m=None,px=None,py=None):
    if m is None:m=n
    if px is None:px=x
    if py is None:py=y
    t=rng.standard_normal((m,n),dtype=np.float32)
    return cv.remap(t,(px*n).astype('f'),(py*m).astype('f'),cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
def fract(n,steps=6,power=.62,asp=1,px=None,py=None):
    return sum(field(n*2**i,int(n*asp)*2**i,px,py)*power**i for i in range(steps))
def save(name,vals):
    a=np.stack(vals,axis=-1) if isinstance(vals,(list,tuple)) else vals
    cv.imwrite(str(out/(name+'.png')),(sat(a)*255+.5).astype('uint8')[...,::-1].copy() if a.ndim==3 else (sat(a)*255+.5).astype('uint8'))
def marble():
    reset(2048)
    fine=field(N)
    p1=fract(5,7,.64)
    yy=y+.016*fract(4,7,.56)
    bands=.65*fract(8,5,.75,6,py=yy)+.46*field(88,391,py=yy)+.3*field(362,1234,py=yy)
    holes=sat((.82*field(610,1130)+.65*field(198,575)+.5*fine+.42*bands+.15*p1-1.91)*1.58)
    step=sat((bands-.47*p1-1.7)*1.35)
    age=.7*fract(18,6,.83)+.55*field(105,7)+.42*field(253,28)+.42*field(47,3)
    dark=sat(.58*age+.28*p1-1.26)
    c=.796-.091*bands+.045*p1+.043*fine-.32*holes-.065*step-.113*dark+.037*age
    save("Travertino",(c+.04+.013*p1,c-.058*step-.042*dark,c-.045-.032*bands-.08*step-.07*dark))
    save("Tufa relief",.61-.036*bands+.04*fine-.38*holes-.055*step+.019*age)
    q=fract(3,8,.6)
    veins=sat(.046/(.01+np.abs(q+.4*p1)))
    line=sat(.011/(.007+np.abs(q-.4*bands-.28*p1)))
    c=.85+.029*q-.25*veins-.09*line+.02*fine+.025*p1
    save("Carrara",(c+.025+veins*.07,c,c-.035))
    grain=.6*fract(6,5,.81,12,py=yy)+.45*field(52,1760,py=yy)
    save('Cedar',.47+grain*.14+.06*fine-.074*holes)
def floor():
    reset(2048)
    s=fract(5,7,.74)
    dunes=np.sin(y*2*np.pi*39+fract(7,6,.61)*2+x*2*np.pi*9)*.034
    pebbles=sat((field(840,975)-1.35)*1.5)
    sand=.72+.062*s+.09*field(N)+dunes-.29*pebbles
    save('Pozzolana',sand)
    # Rare chips in the tessellated surfaces
    f=field(N)*.065+fract(13,6,.73)*.041
    d=(x-.5)**2+(y-.5)**2
    hh=np.abs(np.sin(90*x*np.pi+.19*field(128)))
    vv=np.abs(np.sin(90*y*np.pi+.19*field(128)))
    grout=sat(1.43-np.minimum(hh,vv)*6)*.53
    vein=fract(4,6,.73)
    floor=.78+.09*vein+f-grout
    save('Tesserae',floor)
def fabric():
    reset(1024)
    fine=field(N)
    n=fract(4,6,.7)
    threads=field(512,4)+field(4,512)
    linen=.76+.052*threads+.048*fine+.039*n
    save('Linum',linen)
    # packing bronze corrosion and polish into the three falloff bands
    b=fract(7,7,.8)
    pits=sat((b-1.8)*1.55)
    m=.77+.06*fine+.068*n+.04*b
    save('Aes',(m-pits*.54,m-pits*.16,m+pits*.08))
if __name__=="__main__":
    marble();floor();fabric()
def arena():
    reset(3072)
    s=3072/94
    height=(.696+fract(47,6,.83)*.023+fract(11,7,.714)*.025).astype('f')
    px=(x-.5)*94;py=(y-.5)*94
    radius=np.sqrt((px/41.55)**2+(py/24.6)**2)
    line=fract(18,6,.74)
    def soft(r,w,drift):
        q=(radius-r+.0032*drift*line)/(w*r)
        return np.exp(-q*q)
    height-=.15*soft(1,.018,1)+.094*soft(.91,.029,1)+.121*soft(.894,.003,.5)
    height+=.04*soft(.884,.013,1)-.116*soft(.944,.004,.44)
    for i in [0,1.57,3.141,4.71]:
        c=np.cos(i);v=np.sin(i)
        u=px*c+py*v;w=py*c-px*v
        stop=17 if abs(c)>.7 else 11
        height-=np.maximum(0,np.minimum(1,(u-stop)*.16))*.129*np.exp(-((w+.35*line)/2.69)**2)
    traces=np.zeros_like(height)
    for _ in range(195):
        a,b=rng.uniform(-39,39),rng.uniform(-20,20)
        t=rng.uniform(0,6.28)
        for j in range(int(rng.uniform(4,36))):
            a+=np.cos(t)*.651;b+=np.sin(t)*.651;t+=rng.uniform(-.135,.135)
            x1=round(1536+s*(a+.088*np.sin(t)*(-1)**j));y1=round(1536+s*(b-.088*np.cos(t)*(-1)**j))
            cv.ellipse(traces,(x1,y1),(4,2),t*57.29,0,360,rng.uniform(.064,.229),-1)
    for i in range(80):
        a,b=rng.uniform(-41,41),rng.uniform(-23,23)
        t=rng.uniform(0,6.28)
        r=round(s*rng.uniform(1,18))
        cv.ellipse(traces,(round(1536+s*a),round(1536+s*b)),(r,round(r*.84)),t*57,0,rng.uniform(6,89),rng.uniform(.076,.195),int(rng.uniform(1,5)))
    height-=cv.GaussianBlur(traces,(5,5),.86)
    height+=field(N)*.032
    save("Scuffs",np.roll(np.roll(height,N//2,axis=0),N//2,axis=1))
if __name__=='__main__':arena()
