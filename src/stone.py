"""Hand-built geometry vocabulary. Distances in Roman amphitheatre space are metres."""
import bpy, math, sys, os, random, time
from math import sin,cos,tan,pi,tau,atan2,sqrt,radians,exp
from mathutils import Vector as V, Euler, Matrix
from random import choice,uniform as U,random as R,randint as I
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=bpy.context.scene
materials={}
collections={}
def log(*a):print(time.strftime('%H:%M:%S'),*a,flush=True)
def layer(name):
    if name not in collections:
        c=bpy.data.collections.new(name)
        s.collection.children.link(c)
        collections[name]=c
    return collections[name]
def instance(mesh,name,cat,xyz=(0,0,0),yaw=0,scale=(1,1,1)):
    ob=bpy.data.objects.new(name,mesh)
    layer(cat).objects.link(ob)
    ob.location=xyz;ob.rotation_euler[2]=yaw;ob.scale=scale
    return ob
def bakeKeys(ob,prop,keys):
    for frame,value in keys:
        setattr(ob,prop,value)
        ob.keyframe_insert(data_path=prop,frame=frame)
def clamp(x,a=0,b=1):return max(a,min(b,x))
def mix(a,b,u):return a+(b-a)*u
def polar(a,r,z=0):return V((cos(a)*r,sin(a)*r,z))
def xy(a):return cos(a),sin(a)
def offset(a,z=0,r=0,A=94.4,B=78.1):return V(((A+r)*cos(a),(B+r)*sin(a),z))
def tangent(a,A=94.4,B=78.1):return atan2(B*cos(a),-A*sin(a))
def evenly(A,B,n=80):
    ang=np.linspace(0,tau,16001)
    l=np.hypot(np.diff(A*np.cos(ang)),np.diff(B*np.sin(ang)))
    u=np.r_[0,np.cumsum(l)]
    return np.interp(np.linspace(0,u[-1],n+1),u,ang).tolist()
Z=V((0,0,1)); X=V((1,0,0)); Y=V((0,1,0))

class G:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.smooth=[]
    def face(self,inds,m,sm=False):
        self.f.append(tuple(inds)); self.m.append(m);self.smooth.append(sm)
    def poly(self,pts,m,sm=False):
        i=len(self.v); self.v.extend(pts);self.face(range(i,len(self.v)),m,sm)
    def patch(self,rows,m,closed=False,caps=False,sm=False,inv=False):
        # Rows of successive rings or ruled surfaces
        j=len(self.v);w=len(rows[0]);h=len(rows)
        for row in rows:self.v.extend(row)
        for y in range(h-1):
            start=j+y*w
            for x in range(w if closed else w-1):
                i=start+x;k=start+(x+1)%w
                self.face((k,i,i+w,k+w) if inv else (i,k,k+w,i+w), m if not callable(m) else m(x,y),sm)
        if caps:
            mm=m if not callable(m) else m(0,0)
            self.face(range(j+w-1,j-1,-1),mm);self.face(range(j+(h-1)*w,j+h*w),mm)
    def box(self,x,y,z,w,d,h,m,b=0):
        x1=x-w*.5;x2=x+w*.5;y1=y-d*.5;y2=y+d*.5;z1=z-h*.5;z2=z+h*.5
        b=min(b,w*.4,h*.4,d*.4)
        if b<=0:
            i=len(self.v)
            self.v.extend([(x1,y1,z1),(x2,y1,z1),(x2,y2,z1),(x1,y2,z1),(x1,y1,z2),(x2,y1,z2),(x2,y2,z2),(x1,y2,z2)])
            for f in [(i+3,i+2,i+1,i),(i+4,i+5,i+6,i+7),(i,i+1,i+5,i+4),(i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7)]:self.face(f,m)
            return
        i=len(self.v)
        for a,k in [(z1,0),(z1+b,1),(z2-b,1),(z2,0)]:
            if k:self.v.extend([(x1+b,y1,a),(x2-b,y1,a),(x2,y1+b,a),(x2,y2-b,a),(x2-b,y2,a),(x1+b,y2,a),(x1,y2-b,a),(x1,y1+b,a)])
            else:self.v.extend([(x1+b,y1+b,a),(x2-b,y1+b,a),(x2-b,y2-b,a),(x1+b,y2-b,a)])
        self.face(range(i+3,i-1,-1),m);self.face(range(i+20,i+24),m)
        for a in range(8):
            k=i+4+a;j=i+4+(a+1)%8
            self.face((k,j,j+8,k+8),m)
            p=i+(a+1)//2%4;q=i+(a+2)//2%4
            if a%2==0:
                self.face((p,q,j,k),m);self.face((k+8,j+8,q+20,p+20),m)
            else:
                self.face((p,j,k),m);self.face((k+8,j+8,p+20),m)
    def prism(self,p,y1,y2,m):
        # p CCW in x,z, close front, back and sides
        self.patch([[(x,y,z) for x,z in p] for y in [y2,y1]],m,True,True)
    def lathe(self,x,y,z,profile,m,n=16,sm=True,caps=True):
        circ=[xy(i*tau/n) for i in range(n)]
        self.patch([[(x+r*c,y+r*s0,z+h) for c,s0 in circ] for h,r in profile],m,True,caps,sm)
    def cyl(self,x,y,z,r,h,m,n=12,r2=None,sm=True):
        self.lathe(x,y,z,[(0,r),(h,r if r2 is None else r2)],m,n,sm)
    def ball(self,x,y,z,w,d,h,m,n=12,l=7):
        a=[xy(i*tau/n) for i in range(n)]
        self.patch([[(x+w*c*cos(t),y+d*s0*cos(t),z+h*sin(t)) for c,s0 in a] for t in [(j/l-.5)*3.11 for j in range(l+1)]],m,True,True,True)
    def beam(self,a,b,r,m,n=7,r2=None,smooth=True,cap=True):
        a=V(a);b=V(b);v=(b-a).normalized()
        u=v.cross(Z if abs(v.z)<.92 else X).normalized();t=v.cross(u)
        dirs=[u*cos(tau*i/n)+t*sin(tau*i/n) for i in range(n)]
        self.patch([[tuple(p+d*rad) for d in dirs] for p,rad in [(a,r),(b,r if r2 is None else r2)]],m,True,cap,smooth)
    def wire(self,pts,r,m,n=6,cap=False):
        ps=[V(p) for p in pts];rows=[];u=None
        angles=[xy(i*tau/n) for i in range(n)]
        for j,p in enumerate(ps):
            v=(ps[min(j+1,len(ps)-1)]-ps[max(j-1,0)]).normalized()
            if u is None:u=v.cross(Z if abs(v.z)<.96 else X)
            u=(u-v*v.dot(u)).normalized();v=v.cross(u)
            rows.append([tuple(p+(u*a+v*b)*(r if not callable(r) else r(j))) for a,b in angles])
        self.patch(rows,m,True,cap,True)
    def rim(self,A,B,z,w,h,m,n=256,lo=0,hi=tau,delta=0):
        # elliptical solid, profile in radial distance and height
        self.rimprof(A,B,[(0,z),(w,z),(w+delta,z+h),(delta,z+h)],m,n,lo,hi)
    def rimprof(self,A,B,prof,m,n=256,lo=0,hi=tau):
        self.patch([[((A+r)*c,(B+r)*sn,z) for r,z in prof[::-1]] for c,sn in [xy(mix(lo,hi,i/n)) for i in range(n+1)]],m,True,hi-lo<tau-.0001)
    def transform(self,i,xyz=(0,0,0),yaw=0,sc=1):
        a,b,c=xyz;cc=cos(yaw);ss=sin(yaw)
        r,t,h=(sc,sc,sc) if isinstance(sc,(int,float)) else sc
        self.v[i:]=[(a+cc*x*r-ss*y*t,b+ss*x*r+cc*y*t,c+z*h) for x,y,z in self.v[i:]]
    def add(self,g,xyz=(0,0,0),yaw=0,sc=1):
        off=len(self.v); self.v.extend(g.v)
        if xyz!=(0,0,0) or yaw!=0 or sc!=1:self.transform(off,xyz,yaw,sc)
        self.f.extend([tuple(i+off for i in p) for p in g.f])
        self.m.extend(g.m);self.smooth.extend(g.smooth)
    def mesh(self,name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        keys=dict.fromkeys(self.m);idx={k:i for i,k in enumerate(keys)}
        for k in keys:mesh.materials.append(materials[k])
        mesh.polygons.foreach_set('material_index',np.fromiter((idx[m] for m in self.m),np.int32))
        mesh.polygons.foreach_set('use_smooth',np.asarray(self.smooth,dtype=bool))
        mesh.update()
        return mesh
    def obj(self,name,cat,xyz=(0,0,0),yaw=0,scale=(1,1,1)):
        return instance(self.mesh(name),name,cat,xyz,yaw,scale)

def roman(x):
    st=''
    for i,letters in [(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]:
        n,x=divmod(x,i);st+=n*letters
    return st
def script(g,txt,x,y,z,h,m,serif=True):
    # Latin lapidary capitals built from strokes and triangular feet, no font files
    alph={
    'I':(.23,[(.115,0,.115,1)]),'V':(.81,[(0,1,.4,0),(.4,0,.81,1)]),'X':(.74,[(0,1,.74,0),(0,0,.74,1)]),
    'L':(.55,[(0,1,0,0),(0,0,.55,0)]),'A':(.86,[(0,0,.43,1),(.43,1,.86,0),(.18,.37,.69,.37)]),
    'S':(.65,[(.64,.86,.46,1),(.46,1,.18,1),(.18,1,0,.85),(0,.85,.02,.68),(.02,.68,.63,.32),(.63,.32,.65,.15),(.65,.15,.47,0),(.47,0,.18,0),(.18,0,0,.14)]),
    'P':(.68,[(0,0,0,1),(0,1,.48,1),(.48,1,.66,.85),(.66,.85,.66,.64),(.66,.64,.48,.48),(.48,.48,0,.48)]),
    'R':(.75,[(0,0,0,1),(0,1,.48,1),(.48,1,.66,.85),(.66,.85,.66,.64),(.66,.64,.48,.48),(.48,.48,0,.48),(.32,.48,.75,0)]),
    'Q':(.87,[(.45,.2,.9,-.15)]), 'O':(.87,[]),'F':(.55,[(0,0,0,1),(0,1,.55,1),(0,.52,.45,.52)]),' ':(.37,[])}
    a=x-h*(sum(alph[c][0]+.22 for c in txt)-.22)*.5
    for ch in txt:
        w,lines=alph[ch]
        if ch in 'OQ':
            g.wire([(a+h*(.43+.42*cos(i*pi/14)),y,z+h*(.5+.5*sin(i*pi/14))) for i in range(29)],.049*h,m,6)
        for b,c,d,e in lines:
            g.beam((a+h*b,y,z+h*c),(a+h*d,y,z+h*e),h*(.049 if d-b<.1 or e<c else .035),m,6)
            if serif:
                for p,q in [(b,c),(d,e)]:
                    if q in (0,1):g.box(a+h*p,y,z+h*q,h*.21,.062*h,h*.042,m)
        a+=h*(w+.22)
def laurel(g,x,y,z,r,m,quality=1):
    for sign in (-1,1):
        path=[(x+sign*r*sin(a),y,z-r*cos(a)) for a in np.linspace(-.19,2.77,25)]
        g.wire(path,.026*r,m,5)
        for j in range(1,14):
            a=j*.195-.03
            d=V((sign*sin(a),0,-cos(a)));t=V((sign*cos(a),0,sin(a)))
            p=V((x,y,z))+d*r
            for h in (-1,1):
                l=(t*.21+d*h*.14)*r
                v=(d*.048-t*h*.028)*r
                q=p+l*.47
                g.poly([p,q+v,p+l,q-Y*.038*r],m)
                g.poly([p,q-Y*.038*r,p+l,q-v],m)
    if quality:
        for i in [-1,0,1]:g.ball(x+i*r*.087,y-.04*r,z-r,.055*r,.053*r,.06*r,m,7,4)
