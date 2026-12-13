"""Selvedges, repair pieces and transverse joins on stretched linen.
Sample all attachment points on the same ruled grid as the animated cloth."""
from romans import *

class Needles:
    def __init__(self):
        self.g=G()
        self.sine=[];self.cosine=[]
        self.repairs=0;self.ties=0;self.length=0.

    def tie(self,p,f,q):
        self.sine.extend([tuple(f)]*p)
        self.cosine.extend([tuple(q)]*p)

    def wire(self,items,r,mat,n=4):
        pts=[p[0] for p in items]
        self.g.wire(pts,r,mat,n,False)
        for _,f,q in items:self.tie(n,f,q)
        self.length+=sum((a-b).length for a,b in zip(pts,pts[1:]))

    def sew(self,sector,rows,sine,cosine,span):
        rng=random.Random(92173+sector*619)
        h=len(rows);w=len(rows[0]);g=self.g
        def at(x,y,lift=.016):
            i,j=min(w-2,int(x)),min(h-2,int(y))
            u=x-i;v=y-j
            off=j*w+i
            def value(a,b,c,d):
                return V(a).lerp(V(b),u).lerp(V(c).lerp(V(d),u),v)
            p=value(rows[j][i],rows[j][i+1],rows[j+1][i],rows[j+1][i+1])
            f=value(sine[off],sine[off+1],sine[off+w],sine[off+w+1])
            q=value(cosine[off],cosine[off+1],cosine[off+w],cosine[off+w+1])
            return p+Z*lift,f,q
        # The fabric was assembled in strips of unequal length. Long welts
        # follow the radial edge of a strip and cross seams end at the welt.
        cols=[3,9,15,21,24,30,36,w-4]
        for x in cols:
            shade=rng.choice(['Sail2','Sail3','Sail3','Selvedge'])
            self.wire([at(x,j,.009) for j in range(h)],.018 if x in (3,w-4) else .012,shade)
        for j,(lo,hi) in enumerate(zip(cols,cols[1:])):
            start=rng.randrange(6,15)
            spacing=max(10,round(rng.uniform(9.8,15.78)/span))
            for y in range(start,h-4,spacing):
                self.wire([at(k,y,.011) for k in range(lo,hi+1)],.014,rng.choice(['Sail3','Sail3','Selvedge']))
                self.ties+=1
                for x in (lo,hi):
                    self.wire([at(x-.235,y+.054,.025),at(x,y,.031),at(x+.235,y-.054,.019)],.013,'Selvedge',4)
        # A few entire strips have a different dye lot. Other panels carry
        # a smaller sewn patch whose surface follows the billowing fabric.
        number=rng.choice((0,0,1,1,1,2))
        if sector in (34,35,36,37,38):number=2
        for j in range(number):
            x=rng.choice((7,11,17,26,32,37))
            y=rng.randrange(4,17) if j==0 else rng.randrange(20,34)
            b=min(3,rng.choice((1,2,2,3)))
            d=1 if span>.52 else 2
            pt=[[at(x+i,y+t,.023) for i in range(b+1)] for t in range(d+1)]
            mat=rng.choice(['Sail0','Sail1','Sail3','Sail3'])
            g.patch([[a[0] for a in row] for row in pt],mat,sm=True)
            for row in pt:
                for _,f,q in row:self.tie(1,f,q)
            for y1 in (y,y+d):
                self.wire([at(x+i,y1,.028) for i in range(b+1)],.012,'Selvedge')
                for i in range(b*3):
                    a=x+(i+.5)/3
                    self.wire([at(a-.032,y1-.031,.021),at(a+.046,y1+.048,.034)],.008,'Rope',3)
            for x1 in (x,x+b):
                self.wire([at(x1,y+i,.029) for i in range(d+1)],.012,'Selvedge')
                for i in range(8):
                    a=y+(i+.5)*d/8
                    self.wire([at(x1-.081,a-.012,.019),at(x1+.073,a+.028,.035)],.008,'Rope',3)
            self.repairs+=1
    def finish(self,layer):
        assert len(self.g.v)==len(self.sine)==len(self.cosine)
        ob=self.g.obj('Velarium • stitched seams and sewn repairs',layer)
        crowd_keys(ob,[self.sine,self.cosine],116,0,'Sirocco')
        s['Canopy repairs']=self.repairs
        s['Cross seams']=self.ties
        s['Stitched metres']=round(self.length,2)
        log(self.repairs,'hand-sewn repairs and',self.ties,'cross seams in the awning')
