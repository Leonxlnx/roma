"""Running rigging for the awning. Every traveller is pinned to the moving hem."""
from romans import *

def block():
    # Oak cheeks and a recessed sheave turn on a bronze pin.
    g=G()
    for side in (-1,1):
        g.box(side*.103,0,.074,.058,.256,.396,'Oak',.022)
        g.beam((side*.081,0,.029),(side*.139,0,.029),.139,'Umber',18)
        g.beam((side*.118,0,.029),(side*.151,0,.029),.075,'Copper',14)
        g.beam((side*.137,0,.029),(side*.171,0,.029),.039,'Gilt',9)
        g.box(side*.105,0,.174,.062,.27,.043,'Bronze',.007)
    for u,v,r in [(-.089,-.046,.164),(-.046,.046,.128),(.046,.089,.164)]:
        g.beam((u,0,.029),(v,0,.029),r,'Bronze',18)
    g.beam((-.124,0,.214),(.124,0,.214),.062,'Copper',10)
    g.wire([(0,.098*cos(a),.258+.123*sin(a)) for a in np.linspace(0,tau,13)],.023,'Rope',6)
    return g.mesh('Oak and bronze • pulley block')

def anchor(g,p,long=False):
    for h in ((-.267,.16) if long else (-.395,.16)):
        g.cyl(p.x,p.y,p.z+h,.173,.084,'Bronze',12)
        g.cyl(p.x,p.y,p.z+h+.076,.176,.014,'Gilt',12)
    g.wire([(p.x+.179*cos(t),p.y+.179*sin(t),p.z-.168+t*.00981) for t in np.linspace(0,9*pi,54)],.032,'Rope',6,True)
    g.wire([(p.x+.206*cos(t),p.y+.191*sin(t),p.z-.204-.182*sin(t)) for t in np.linspace(.27,5.08,14)],.031,'Rigging',6,True)

class Lacing:
    def __init__(self):
        self.pulleys=block()
        self.still=G()
        self.moving=G()
        self.sine=[]
        self.cosine=[]
        self.count=0
        self.lines=[]
    def rest(self,v1,v2):
        N=len(self.moving.v)-len(self.sine)
        self.sine.extend([tuple(v1)]*N)
        self.cosine.extend([tuple(v2)]*N)
    def wire(self,pts,r,m,shapes):
        start=len(self.moving.v)
        self.moving.wire(pts,r,m,6)
        assert len(self.moving.v)-start==len(shapes)*6
        for a,b in shapes:
            self.sine.extend([tuple(a)]*6)
            self.cosine.extend([tuple(b)]*6)
    def join(self,sector,category,us,rim,wind1,wind2,p0,p1,q0,q1,length):
        anchor(self.still,p0,True);anchor(self.still,q0)
        # Bind the stout braid to exactly the sampled contour of the flapping edge.
        self.wire([V(x)-Z*.026 for x in rim],.039,'Rope',list(zip(wind1,wind2)))
        def interp(places,idx,j):
            return V(places[idx]).lerp(V(places[idx+1]),j)
        for i,u in enumerate((.15,.35,.65,.85)):
            idx=int(np.searchsorted(us,u))-1
            j=(u-us[idx])/(us[idx+1]-us[idx])
            p=interp(rim,idx,j);a=interp(wind1,idx,j);b=interp(wind2,idx,j)
            target=q0.lerp(q1,u)
            tangent=(q1-q0).normalized()
            radial=(q0.lerp(q1,u)-p0.lerp(p1,u)).normalized()
            clamp_point=p-Z*.016
            # A double brass eye and sleeve at the edge of the cloth
            self.moving.beam(clamp_point-tangent*.137,clamp_point+tangent*.137,.067,'Bronze',12)
            for k in (-1,1):
                q=clamp_point+tangent*(k*.081)
                self.moving.wire([q+radial*(.083*cos(t))+Z*(.119*sin(t)) for t in np.linspace(0,tau,11)],.021,'Gilt',5)
            self.rest(a,b)
            target_yaw=atan2(tangent.y,tangent.x)
            if length<.98:
                end=target-Z*.322
                instance(self.pulleys,'Traveller %02d.%d'%(sector+1,i+1),category,target-Z*.317,target_yaw)
                self.count+=1
                # Lower cord returns under the sheave to a second brass eye.
                for side in (-1,1):
                    begin=clamp_point+tangent*(.068*side)
                    stop=end+Z*(.124*side)
                    pts=[];shapes=[]
                    for t in np.linspace(0,1,14):
                        f=float(t);sag=4*f*(1-f)
                        c=begin.lerp(stop,f)-Z*((.354-.139*side)*sag)
                        pts.append(c);shapes.append((a*(1-f),b*(1-f)))
                    self.lines.append((len(self.moving.v),len(pts),tuple(a),tuple(b)))
                    self.wire(pts,.026 if side==1 else .018,'Rope' if side==1 else 'Rigging',shapes)
            else:
                # The full panels are reeved around the central tension ring.
                for side in (-1,1):
                    begin=clamp_point+tangent*.077*side
                    end=target+tangent*.067*side+radial*.036
                    self.wire([begin,begin.lerp(end,.48)+radial*.057*side,end+Z*.057],.023,'Rope',[(a,b),(a*.52,b*.52),(a*0,b*0)])
        if sector%2==0:
            p=p0.lerp(p1,.5)
            self.still.beam(p-Z*.163,p+Z*.199,.126,'Bronze',10)
    def finish(self,category):
        assert self.count==80
        assert len(self.moving.v)==len(self.sine)==len(self.cosine)
        for start,count,a,b in self.lines:
            assert self.sine[start]==a and self.cosine[start]==b
            assert np.linalg.norm(self.sine[start+(count-1)*6])<1e-6
            assert np.linalg.norm(self.cosine[start+(count-1)*6])<1e-6
        self.still.obj('Linen • mast lashings and collars',category)
        obj=self.moving.obj('Velarium • double purchase lines and eyes',category)
        crowd_keys(obj,[self.sine,self.cosine],116,0,'Sirocco')
        obj['Pulley blocks']=self.count;obj['Hem fittings']=160
        s['Pulleys']=self.count
        log('Fitted',self.count,'pulleys and',len(self.lines),'lines to the animated awning')
