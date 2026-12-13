"""Couched cords, satin stitches and embroidery attached to an animated textile.
The design coordinates follow the original 1000 by 2000 pattern draft.
Only NumPy is needed for the geometric construction and the surface sampling.
"""
from math import sin,cos,tau,pi,sqrt
import numpy as np

def design(mask):
    rng=np.random.default_rng(625174)
    paths=[]
    def thread(uv,mat='Embroidery',thick=.59,lift=.66,arc=.28,n=5):
        a=np.asarray(uv,dtype='f')
        if a.shape[0]<2 or np.max(np.abs(a[0]-a[-1]))<.04 and len(a)<4:return
        t=np.linspace(0,pi,len(a),dtype='f')
        height=lift+arc*np.sin(t)
        paths.append((np.column_stack((a,height)),thick,mat,n))
    def satin(start,end,k=0,r=.58,mat=None):
        d=end-start
        if d@d<2.8:return
        if mat is None:mat=('Gilt','Embroidery','Embroidery','Gold','Embroidery')[k%5]
        q=.53*start+.47*end
        thread([start,q,end],mat,r,.41,.725,5)
    def ring(x,y,r,width=.58,mt='Embroidery',count=96):
        a=np.linspace(0,tau,count+1)
        thread(np.stack((x+r*np.cos(a),y+r*np.sin(a)),-1),mt,width,.81,.0,6)
    # Laid and bound edge cords. Each gold pair winds around a shared core.
    for x in (12,87,913,988):
        y=np.linspace(91,1240,708)
        for strand in range(2):
            angle=2*pi*y/13.7+pi*strand
            z=1.074+.384*np.sin(angle)
            uv=np.column_stack((x+.719*np.cos(angle),y,z))
            paths.append((uv,.65,'Embroidery' if strand else 'Gilt',5))
        for k,b in enumerate(np.arange(104.,1230.,17.65)):
            thread([(x-2.14,b-.47),(x,b+.11),(x+2.14,b+.21)],'Gold',.714,.907,.943)
    # A running stitch tucked into the wine-red seam.
    for x in (93.9,906.1):
        for k,b in enumerate(np.arange(86.,1205.,10.67)):
            thread([(x,b),(x+.137,b+3.67),(x,b+6.78)],'Wine',.822,.331,.311)
    # Long paired leaves. The diagonal ridges fan out from the central vein.
    for sign in (-1,1):
        def pos(a):return np.array([500+sign*sin(a)*302,635+cos(a)*349])
        thread([pos(t) for t in np.linspace(-.11,2.822,241)],'Gold',.97,.807,.063,6)
        for leaf in range(22):
            a=.036+leaf*.126
            p=pos(a);d=pos(a+.234)-p
            out=np.array([sign*sin(a),cos(a)])
            for j in (-1,1):
                blade=d*.8+out*j*54
                length=np.linalg.norm(blade)
                normal=np.array([-blade[1],blade[0]])/length
                thread([p+blade*u for u in np.linspace(.035,.792,8)],'Gilt',.448,.842,.07)
                for side in (-1,1):
                    for i,t in enumerate(np.linspace(.064,.805,15)):
                        u=t+.124-.037*t+rng.uniform(-.009,.009)
                        wid=10.36*(4*u*(1-u))*(.924 if side>0 else .767)
                        start=p+t*blade+side*normal*1.164
                        end=p+(u-.12*u*(1-u))*blade+side*normal*wid
                        satin(start,end,i+j+side+leaf,rng.uniform(.463,.736))
    # Sunburst medallion. The alternating tips have a line of laid gold on the ridge.
    for n in range(24):
        t=n*tau/24
        v=np.array([cos(t),sin(t)]);w=np.array([-v[1],v[0]])
        p=np.array([500,398])
        h=86*(.81 if n%2 else 1)
        thread([p+v*d for d in np.linspace(47,h-1,5)],'Gilt',.737,.621,.235)
        for i,k in enumerate(np.linspace(.094,.898,6)):
            c=p+v*(46+k*(h-46))
            satin(c-w*(1-k)*4.84,c+w*(1-k)*4.84,i)
    for r in (24.3,31.89,37.14):ring(500,398,r,.801,'Gilt')
    ring(500,981,15,.71,'Gold',52)
    ring(500,981,7.56,.74,'Gilt',32)
    # Sample our own inscription pattern at sewing intervals. Do not use any fonts.
    if mask is not None:
        h,w=mask.shape
        def ud(u):return round(u*w/1000)
        x0=ud(262)
        for i,b in enumerate(np.arange(553,731,2.84)):
            row=mask[round(b*h/2000),x0:ud(731)]>.57
            pairs=np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2)
            for x1,x2 in pairs:
                left=(x1+x0+.3)*1000/w;right=(x2+x0-.58)*1000/w
                if right-left<1.53:continue
                count=max(1,int(np.ceil((right-left)/14.)))
                for j in range(count):
                    start=left+(right-left)*j/count
                    end=left+(right-left)*(j+1)/count
                    shift=.053*min(end-start,12)
                    satin(np.array([start,b-shift]),np.array([end,b+shift]),i+j,.655)
    return paths

def cables(paths):
    # Group equal cross-sections into long contiguous arrays for low memory use.
    groups={}
    for path,r,m,n in paths:groups.setdefault((len(path),n,m),[]).append((path,r))
    points=[];faces=[];slots=[];count=0
    for (length,n,m),items in groups.items():
        p=np.array([k[0] for k in items],dtype='f')
        r=np.array([k[1] for k in items],dtype='f')[:,None,None]
        d=np.gradient(p[:,:,:2],axis=1)
        unit=d/np.maximum(np.linalg.norm(d,axis=2,keepdims=True),1.e-7)
        phase=np.arange(n,dtype='f')*tau/n
        edge=np.cos(phase)*r
        x=p[:,:,0,None]-unit[:,:,1,None]*edge
        y=p[:,:,1,None]+unit[:,:,0,None]*edge
        z=p[:,:,2,None]+np.sin(phase)*r*.843
        buf=np.stack((x,y,z),-1).reshape(-1,3)
        v=np.arange(len(buf),dtype=np.int32).reshape(-1,length,n)+count
        a=v[:,:-1];b=np.roll(a,-1,axis=-1)
        # Pattern v runs downward. Reverse winding for the outward displacement axis.
        quads=np.stack((a,a+n,b+n,b),-1).reshape(-1,4)
        points.append(buf);faces.append(quads);slots.extend([m]*len(quads))
        count+=len(buf)
    return np.vstack(points),np.vstack(faces),slots

def map_points(details,surface,diagonal,columns=84,rows=126):
    # Piecewise-linear interpolation on the same triangles that Blender uses.
    u=details[:,0]*(columns/1000)
    v=details[:,1]*(rows/2000)
    ix=np.clip(u.astype(np.int32),0,columns-1)
    iy=np.clip(v.astype(np.int32),0,rows-1)
    a=(u-ix).astype('f')[:,None];b=(v-iy).astype('f')[:,None]
    idx=ix+iy*(columns+1)
    A=surface[idx];U=surface[idx+1]-A;V=surface[idx+columns+1]-A
    D=surface[idx+columns+2]-A-U-V
    k=np.where(diagonal[ix+iy*columns,None],np.minimum(a,b),np.maximum(0.,a+b-1))
    q=A+a*U+b*V+k*D
    norm=np.cross(V+a*D,U+b*D)
    n=norm/np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-12)
    return np.ascontiguousarray(q+n*details[:,2,None]*(1.386/1000),dtype='f')
