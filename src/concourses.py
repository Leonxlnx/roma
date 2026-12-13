"""Small occupied balconies, shaded entry halls and the four ceremonial gates."""
from romans import bank,scatter,STREET
from arcades import *
def fold(g,lo,hi,z,y,drop,m):
    rows=[]
    for j in range(31):
        v=j/30
        row=[]
        for i in range(59):
            t=i/58
            sag=sin(pi*t)**.691
            h=drop*(.31+.202*sag+.448*v+.049*sin(v*4+t))
            r=.056*sin(37*v-7.7*sag)+.018*cos(56*v-10*sag+4*t)
            row.append((mix(lo,hi,t),y-.141*sin(t*pi)+r*.925-.087*v,z-h+.048*cos(4*pi*t)))
        rows.append(row)
    g.patch(rows,lambda i,j:'Saffron' if j in (0,26) else 'Embroidery' if j==27 else m,sm=True,inv=True)
    for k in (0,-1):g.wire(rows[k],.019,'Embroidery',7)
def gates(g):
    g.beam((-2.529,-.534,5.373),(2.529,-.534,5.373),.058,'Bronze',10)
    for sg in (-1,1):
        p=sg*2.151
        g.beam((p,.45,5.411),(p,-.718,5.328),.077,'Copper',9)
        g.ball(2.537*sg,-.534,5.373,.1,.102,.102,'Gold',12,6)
        g.ball(p,-.694,5.249,.134,.093,.122,'Gilt',11,6)
    fold(g,-2.217,2.217,5.617,-.573,1.115,'Crimson')
    for sg in (-1,1):
        rows=[]
        for j in range(42):
            v=j/41
            row=[]
            for i in range(23):
                f=i/22
                rr=.12*cos(f*21+v*1.637)+.028*sin(f*38+v*3.1)
                pinch=.59*exp(-((v-.641)/.127)**2)
                x=sg*(1.986+(f-.5)*(1-pinch)*.653-.091*cos(pi*v))
                y=-.615+rr*(1-pinch)-.034*sin(v*6.28)
                z=5.268-4.994*v+.052*sin(16*f+v*3.12)
                row.append((x,y,z))
            rows.append(row)
        g.patch(rows,lambda i,j:'Embroidery' if (i in [0,2,20,21] or j in [28,38]) else 'Crimson',sm=True,inv=sg==1)
        g.wire([rows[27][i] for i in range(23)],.029,'Gold',6)
        x=sg*2.025
        g.wire([(x,-.699,1.988),(x-.075,-.734,1.696),(x+.043,-.748,1.527)],.017,'Embroidery',7)
        g.lathe(x+.043,-.745,1.295,[(0,.084),(.136,.04),(.159,.066),(.196,.054),(.236,.027)],'Gold',9,True)
    # A bronze sun suspended in the half-round above the gate.
    g.beam((0,-.224,7.126),(0,-.265,5.218),.038,'Bronze',7)
    medallion(g,0,-.311,6.138,.631)
    for side in (-1,1):
        g.wire([(side*(.583+1.481*f),-.276,6.15-.793*f-.308*sin(pi*f)) for f in np.linspace(0,1,29)],.016,'Gold',7)
    for i in range(9):
        x=(i-4)*.502
        for sign in (-1,1):
            k=.013*(i+4)
            g.beam((x,sign*.066-.283,5.44),(x*.976,sign*.066-.281,5.012+sqrt(max(0,2.08**2-x*x))),.019,'Bronze',6)
def assemble():
    state=random.getstate()
    random.seed(435)
    figures=bank('Actors • arcades',[0,13,0,27])
    random.setstate(state)
    rng=random.Random(92173)
    pts=[]
    def visitor(q,rot,rate=1.):
        v=rng.uniform(.889,1.057)*rate
        pts.append((q,(0,0,rot),(v*.956,v*.956,v),rng.randrange(40)))
    g=G();gates(g)
    canopy=g.mesh('An embroidered entrance with tassels')
    upper=G()
    for j in range(80):
        p,angle,sc=baypose(j)
        def local(x,y,z):
            return p+V((x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle),z))
        if not j%20:
            instance(canopy,'Processional entrance',OUT,p,angle,sc)
        for k,floor in enumerate((13.49,24.69)):
            if (j in (2,11,22,31,42,51,62,71) and k==1) or (j in (8,17,28,37,48,57,68,77) and k==0):continue
            for sign in (-1,1):
                if rng.random()<.552:
                    visitor(local(sign*1.743,.985,floor+.015),angle+rng.uniform(-.35,.35),.951)
                    if rng.random()<.416:
                        visitor(local(sign*1.714,1.842,floor+.016),angle+rng.uniform(-.357,.467),.969)
                if rng.random()<.184:
                    idx=len(upper.v)
                    side=sign*1.514
                    shift=rng.uniform(.009,.051)
                    mat=rng.choice(['Sail2','Sail3','Sail0','Saffron','Wine','Oxblood','Crimson'])
                    fold(upper,side-.46,side+.46,floor+1.083,.409-shift,.944,mat)
                    upper.transform(idx,p,angle,sc)
        for x in (-1.382,-.49,.451,1.338):
            if rng.random()<.44:
                visitor(local(x+rng.uniform(-.138,.138),rng.uniform(-1.04,-.297),.021),angle+pi+rng.uniform(-.29,.29))
            if rng.random()<.652:
                visitor(local(x+rng.uniform(-.116,.116),rng.uniform(.126,1.21),.012),angle+(pi if x<0 else 0)+rng.uniform(-.166,.484))
            if rng.random()<.76:
                visitor(local(x+rng.uniform(-.132,.132),rng.uniform(1.861,3.54),.012),angle+rng.uniform(-.582,.706))
    upper.obj('Drapes over the balcony rails',OUT)
    scatter('Spectators at the outer arches',STREET,figures,pts)
    s['Visitors at the arcades']=len(pts)
    log('Ceremonial entrances and',len(pts),'visitors under the arcades')
