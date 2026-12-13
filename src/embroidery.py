"""Original stitch pattern for the crimson close-up standard."""
import numpy as np
from pathlib import Path
import cv2 as cv
from math import *
N=1792
H=N*2
mask=np.zeros((H,N),np.uint8)
def pt(t):return np.array([round(k*N*.001) for k in t],np.int32)
def line(pts,size=3,k=255,closed=False):
    cv.polylines(mask,[np.array([pt(q) for q in pts])],closed,k,max(1,round(size*N*.001)),cv.LINE_AA)
def fill(pts,k=255):
    cv.fillPoly(mask,[np.array([pt(q) for q in pts])],k,cv.LINE_AA)
def ring(a,b,x,y,w,low=0,high=360,k=255):
    cv.ellipse(mask,pt((a,b)),pt((x,y)),0,low,high,k,round(w*N*.001),cv.LINE_AA)
def dot(a,b,r,k=255):
    cv.circle(mask,pt((a,b)),round(N*.001*r),k,-1,cv.LINE_AA)
def bez(pts):
    t=np.linspace(0,1,71)
    u=1-t;deg=len(pts)-1
    return sum((np.array(p).reshape(1,-1)*(t**j*u**(deg-j)*comb(deg,j)).reshape(-1,1)) for j,p in enumerate(pts))
def stroke(points,th,k=255):
    line(bez(points),th,k)
def leaf(x,y,dx,dy,w):
    n=hypot(dx,dy)
    t=np.array([-dy/n,dx/n])*w
    a=np.array([x,y]);b=a+np.array((dx,dy))
    q=a*.56+b*.44
    fill(list(bez([a,q+t*2,b]))+list(bez([b,q-t*1.67,a])))
    line([a,a*.24+b*.76],1.3,103)
def sun(x,y,r):
    for j in range(24):
        t=j*pi/12
        fill([(x+cos(t+u)*r*f,y+sin(t+u)*r*f) for u,f in [(-.127,.534),(0,.81 if j%2 else 1),(.127,.534)]])
    dot(x,y,.442*r);dot(x,y,.36*r,0);dot(x,y,.29*r)
def serif(x,y,w=37):
    line([(x-w/2,y),(x+w/2,y)],2.3)
    for s in (-1,1):
        fill([(x+w*s/2,y),(x+6*s,y-9 if y>620 else y+9),(x,y)])
def letters():
    # Optical spacing, thick and thin strokes of Roman inscriptional capitals
    line([(309,560),(310,594)],3)
    stroke([(309,572),(299,545),(244,547),(240,579)],5)
    stroke([(240,579),(238,609),(314,618),(308,660)],13)
    stroke([(308,659),(302,687),(240,685),(232,655)],5)
    line([(232,680),(232,645)],3)
    for x in [355,645]:
        line([(x,556),(x,676)],15)
        serif(x,555,44);serif(x,678,44)
        stroke([(x+3,555),(x+43,552),(x+65,557),(x+69,583)],5)
        stroke([(x+66,572),(x+79,592),(x+62,610)],13)
        stroke([(x+64,609),(x+49,620),(x+25,620),(x+6,618)],4)
    line([(679,619),(722,671)],14)
    stroke([(714,664),(725,680),(739,682),(750,679)],6)
    ring(531,617,65,66,5)
    for a in range(2):
        pts=[(531+60*cos(t),617+64*sin(t)) for t in np.linspace(-1.215+a*pi,1.215+a*pi,72)]
        widths=[8+6*cos(2*t) for t in np.linspace(-1.215+a*pi,1.215+a*pi,72)]
        for p,w in zip(pts,widths):dot(*p,w*.55)
    stroke([(519,669),(573,715),(615,723),(646,710)],8)
    stroke([(570,700),(624,735),(669,716)],2.5)
def design():
    for k in [12,22,78,87]:
        line([(k,k),(1000-k,k),(1000-k,2000-k),(k,2000-k)],2 if k in [22,78] else 4,closed=True)
    for sign in [-1,1]:
        for i in range(27):
            x=500+sign*454;y=79+i*69
            line([(x,y-34),(x-22,y-34),(x-22,y+20),(x+9,y+20),(x+9,y-7),(x-8,y-7),(x-8,y+5)],4.5)
            line([(x,y+34),(x+23,y+34),(x+23,y-21),(x-9,y-21)],4.5)
    for y in [52,1948]:
        for j in range(12):
            x=119+j*69
            line([(x-26,y),(x,y-16),(x+26,y),(x,y+16)],3,closed=True)
            dot(x,y,6)
    for sign in [-1,1]:
        def pos(a):return np.array((500+sign*sin(a)*302,635+cos(a)*349))
        line([pos(a) for a in np.linspace(-.11,2.822,100)],5)
        for j in range(22):
            a=.036+j*.126
            p=pos(a);d=pos(a+.234)-p
            out=np.array([sign*sin(a),cos(a)])
            for q in [-1,1]:
                v=d*.8+out*q*54
                leaf(*p,*v,10.36)
            if j%2==0:dot(*(p+out*.4),5)
        leaf(*pos(2.738),*(pos(2.99)-pos(2.738)),12.48)
        leaf(512,988,87*sign,71,13)
        leaf(500,989,144*sign,21,12)
        for j in range(5):dot(500+sign*330,829+34*j,3)
    orig=mask.copy()
    mask.fill(0)
    letters()
    glyph=cv.resize(mask,(round(N*.83),round(H*.93)),interpolation=cv.INTER_AREA)
    dx,dy=round(N*.093),round(N*.044)
    mask[:]=orig
    patch=mask[dy:dy+len(glyph),dx:dx+glyph.shape[1]]
    np.maximum(patch,glyph,out=patch)
    line([(401,775),(599,775)],2.5)
    for x in (456,500,544):dot(x,775,7)
    sun(500,398,86)
    for x in [153,847]:
        for y in [156,1844]:
            sun(x,y,44)
    for j in range(5):
        h=1130+j*139
        sun(500,h,38)
        line([(450,h),(500,h-53),(550,h),(500,h+53)],1.8,closed=True)
    for sign in [-1,1]:
        for j in range(10):
            x=500+sign*(126+j*20)
            line([(x,1136+j*9),(x,1648+j*9)],2)
    for j in range(45):dot(127+j*17,1876,2.2)
    dot(500,981,18);dot(500,981,13,51);dot(500,981,9)
    # A packed, non-color data field. Red is gilding, green micro-weave, blue raised threads.
    rng=np.random.default_rng(907)
    z=mask.astype('f')/255
    y,x=np.mgrid[0:H,0:N].astype('f')
    waves=(.051*np.sin(1.11*y+.35*np.sin(.07*x))+.05*np.cos(1.21*x+.12*np.sin(.03*y)))
    satin=(np.cos((y+x)*1.17)*.089+.09*np.cos(x*.083-y*.214))
    noise=cv.resize(rng.standard_normal((116,64),dtype='f'),(N,H),interpolation=cv.INTER_CUBIC)
    shade=.713+.047*noise+waves*(1-z)+satin*z+.074*rng.standard_normal((H,N),dtype='f')
    height=.27+.446*cv.GaussianBlur(z,(7,7),2.1)+waves*(1-z)+satin*z+.045*rng.standard_normal((H,N),dtype='f')
    field=np.stack((height,shade,z),axis=-1)
    out=Path(__file__).resolve().parents[1]/'work'/'maps'
    cv.imwrite(str(out/'Insigne.png'),np.uint8(np.clip(field*255,0,255)))
if __name__=='__main__':design()
