"""Lay out the insulae clear of temples, neighboring roofs, fountains and stairs."""
from math import floor,hypot,sin,cos,tau
import bpy,random
GARDENS=[]
class Plot:
    __slots__='x','y','u','v','a','b','r','bx','by'
    def __init__(self,x,y,a,b,angle=0.):
        self.x=x;self.y=y;self.u=cos(angle);self.v=sin(angle);self.a=a;self.b=b
        self.r=hypot(a,b)
        self.bx=abs(a*self.u)+abs(b*self.v)
        self.by=abs(a*self.v)+abs(b*self.u)
    def overlaps(p,q):
        # Separating axes of the two rectangles.
        x=p.x-q.x;y=p.y-q.y
        if abs(x)>=p.bx+q.bx or abs(y)>=p.by+q.by:return False
        c=abs(p.u*q.u+p.v*q.v)
        s=abs(p.v*q.u-p.u*q.v)
        return (abs(x*p.u+y*p.v)<p.a+c*q.a+s*q.b
            and abs(y*p.u-x*p.v)<p.b+s*q.a+c*q.b
            and abs(x*q.u+y*q.v)<q.a+c*p.a+s*p.b
            and abs(y*q.u-x*q.v)<q.b+s*p.a+c*p.b)
    def cells(self):
        for i in range(floor((self.x-self.bx)/24),1+floor((self.x+self.bx)/24)):
            for j in range(floor((self.y-self.by)/24),1+floor((self.y+self.by)/24)):
                yield i,j

class Atlas:
    def __init__(self):
        self.map={}
        from capitol import SITE,AZ
        self.place(Plot(SITE[0],SITE[1],38.6,44.3,AZ))
        for p in [(-221,0,77.833,45.847),(-126,32,8.739,8.739),(-119,-31,9.662,9.662),
                  (0,231,99.32,54.1),(17,124.283,31.377,11.914),(0,154,10.06,29.03),
                  (0,0,6.14,409),(0,0,413.58,6.14),(0,-248,543,5.542)]+GARDENS:
            self.place(Plot(*p))
        for o in bpy.data.objects:
            if o.name.startswith('Peripteral temple'):
                self.place(Plot(o.location.x,o.location.y,21.661*o.scale.x,43.663*o.scale.y,o.rotation_euler.z))
    def place(self,p):
        for cell in p.cells():self.map.setdefault(cell,[]).append(p)
    def blocked(self,p,tree=False):
        if not tree:
            vx=max(0,abs(p.x)-p.bx);vy=max(0,abs(p.y)-p.by)
            if (vx/127.97)**2+(vy/111.47)**2<1:return True
        if tree and (p.x/124.446)**2+(p.y/108.146)**2<1:return True
        for cell in p.cells():
            if any(p.overlaps(other) for other in self.map.get(cell,())):return True
        return False

def roofbox(o):
    a,b=o.data['Roof footprint']
    return Plot(o.location.x,o.location.y,a,b,o.rotation_euler.z)
def buildings():
    return [o for o in bpy.data.objects if o.type=='MESH' and o.data.name.startswith('Insula ')]
def plan():
    from latium import terra,TREES
    from stone import log,s
    rng=random.Random(4792)
    board=Atlas()
    move=[]
    for o in buildings():
        p=roofbox(o)
        if board.blocked(p):move.append(o)
        else:board.place(p)
    # First try sliding the house along the existing street frontage. Seek
    # a lot on the next side street when there is too little space.
    def place(o):
        x,y=o.location.xy
        a,b=o.data['Roof footprint']
        yaw=o.rotation_euler.z
        baseangle=rng.random()*tau
        def add(u,v,angle):
            p=Plot(u,v,a,b,angle)
            if board.blocked(p):return False
            o.location=(u,v,terra(u,v))
            o.rotation_euler.z=angle
            board.place(p)
            return True
        for d in (.55,1.31,2.1,3.52,5.1,7.23,9.78,13.4,16.9,19.5,23,29.9,38,47,63,78,108,140,183):
            steps=min(72,int(11+d*1.27))
            for j in range(steps):
                t=baseangle+j*tau/steps
                if add(x+d*cos(t),y+d*sin(t),yaw if d<=16 else yaw*.51):return
        for j in range(5000):
            t=rng.random()*tau;d=rng.uniform(442,661)
            if add(d*cos(t),d*sin(t),yaw):return
        raise RuntimeError('No free lot')
    for o in move:place(o)
    # Keep the trunks out of the tiled roofs. Planters attached to the terrace
    # follow the terrace geometry and already have reserved lots.
    moved=0;total=0
    for o in bpy.data.collections[TREES].objects:
        if not o.name.startswith(('Pinus','Cupressus')):continue
        total+=1
        radius=1.782 if o.name.startswith('Pinus') else .822
        x,y=o.location.xy
        if not board.blocked(Plot(x,y,radius,radius),True):continue
        az=rng.random()*tau
        for j in range(1,600):
            a=az+j*2.39996323
            r=j**.637*.612
            u=x+cos(a)*r;v=y+sin(a)*r
            if board.blocked(Plot(u,v,radius,radius),True):continue
            o.location=(u,v,terra(u,v)-.25)
            moved+=1
            break
    s['Reserved gardens']=[v for plot in GARDENS for v in plot]
    s['Layout']='Individual lots checked with the two axes of each rotated roof.'
    log('Checked the housing plan. Adjusted',len(move),'houses and',moved,'of',total,'trees')
    verify()

def verify():
    from stone import log,s
    if not GARDENS:
        g=list(s['Reserved gardens'])
        GARDENS.extend(tuple(g[i:i+5]) for i in range(0,len(g),5))
    board=Atlas()
    lots=buildings()
    problems=[]
    for o in lots:
        p=roofbox(o)
        if board.blocked(p):problems.append(o.name)
        board.place(p)
    assert not problems,problems[:12]
    tiles=sum(o.data['Roof tiles'] for o in lots)
    detail=sum(int(o.data['Roof tiles']>0) for o in lots)
    log('Clear lots',len(lots),'nearby pitched roofs',detail,'clay pans',tiles)
    return dict(roofs=detail,tiles=tiles,lots=len(lots))
