"""Masons' work on the arcade. Worn faces and stepped joints are geometry."""
from stone import *
RNG=random.Random(96817)
def start(n):
    RNG.seed(628113+n*1171)
def stone_color():
    return 'Lime'+str(RNG.choice([0,1,1,2,2,2,3,3,4,5]))
def brownian(a,b,scale,parts=7):
    n=(b-a).normalized().cross(Y)
    local=[]
    for i in range(parts+1):
        u=i/parts
        local.append(a.lerp(b,u)+n*(scale*RNG.uniform(-1,1)*sin(u*pi)**.613))
    return local
def cut(g,corners,front,rear,material,b=.022,age=True):
    # A stone laid on its bed. Each exposed corner has its own small chip.
    roll=RNG.uniform
    n=len(corners)
    points=[V((x,0,z)) for x,z in corners]
    fac=[];back=[];outer=[]
    lead=front+roll(-.009,.007)
    for i,c in enumerate(points):
        left,right=points[i-1]-c,points[(i+1)%n]-c
        w=left.length;h=right.length
        u=left.normalized();v=right.normalized()
        fine=min(b*roll(.523,1.31),.106*min(w,h))
        s=(roll(2.2,4.91) if age and RNG.random()<.193 else roll(.86,1.88))
        cutL=min(w*.24,fine*roll(1.09,1.77)*s)
        cutR=min(h*.24,fine*roll(1.09,1.77)*s)
        for t,r in [(u*cutL,v),(v*cutR,u)]:
            exposed=c+t+r*fine
            fac.append(exposed+Y*lead)
            q=c+t*.722+r*.0011
            outer.append(q+Y*(lead+fine*roll(.57,1.44)))
            back.append(q+Y*rear)
    g.patch([back,outer,fac],material,True,True)
    # Hairline mineral fissures, tapering to a speck or splitting at a joint.
    if not age or RNG.random()>.151 or len(points)!=4:return
    top=points[3].lerp(points[2],roll(.19,.807))+Y*(lead-.0017)
    bottom=points[0].lerp(points[1],roll(.15,.826))+Y*(lead-.0017)
    end=top.lerp(bottom,roll(.36,1.0))
    if (top-end).length<.138:return
    strokes=brownian(top,end,.032,11)
    candidates=[strokes]
    if RNG.random()<.739:
        span=RNG.choice(strokes[3:7])
        candidates.append(brownian(span,span.lerp(points[3].lerp(points[0],roll(.66,.93))+Y*(lead-.0022),.462),.018,6))
    for j,path in enumerate(candidates):
        width=roll(.0036,.0127)/(1+j)
        across=[]
        for i,p in enumerate(path):
            q=path[min(len(path)-1,i+1)]-path[max(0,i-1)]
            l=q.normalized().cross(Y)*width*((1-i/len(path))**.578)*roll(.611,1.167)
            across.append([p+l,p-l])
        g.patch(across,'Tufa' if RNG.random()<.615 else 'Mortar')
def face(g,x,y,z,w,d,h,mat=None,b=.022,age=True):
    if min(w,h)<.074:
        g.box(x,y,z,w,d,h,mat or stone_color(),min(.013,b))
        return
    a=x-w*.5;c=z-h*.5
    cut(g,[(a,c),(a+w,c),(a+w,c+h),(a,c+h)],y-d*.5,y+d*.5,mat or stone_color(),b,age)
def courses(g,span,y1,y2,bottom,top,n,mat=None,b=.022,age=True,rows=1):
    for j in range(rows):
        z=bottom+(top-bottom)*j/rows
        h=(top-bottom)/rows
        sections=[-span*.5]+[(k+RNG.uniform(-.292,.292)-n*.5)*span/n for k in range(1,n)]+[span*.5]
        for lo,hi in zip(sections,sections[1:]):
            offset=RNG.uniform(-.013,.014)
            face(g,(hi+lo)*.5,(y1+y2+offset)*.5,z+h*.5,hi-lo+.002,y2-y1-offset,h,mat,b,age)
def archrim(g,y,spring,r,R1,depth,n):
    # Radiating wedges, chamfered archivolt and a heavier central keystone.
    def pt(t,rad):return (rad*cos(t),spring+rad*sin(t))
    for j in range(n):
        a,b=j*pi/n,(j+1)*pi/n
        key=j==n//2
        q=r-(.044 if key else 0)
        points=[pt(a,q),pt(a,R1),pt(b,R1),pt(b,q)]
        mat=stone_color()
        cut(g,points,y-(.076 if key else RNG.uniform(.019,.051)),y+depth,mat,.017,True)
        gap=RNG.uniform(.00131,.00373)
        dz=RNG.uniform(-.014,.008)
        # One carved profile across the width of each wedge. Small dark seams
        # at the sides break the mechanically perfect line of the archivolt.
        profile=[(-.026,.018),(-.026,-.074),(-.012,-.11),(.035,-.112),(.046,-.093),(.052,-.068),(.184,-.068),(.191,-.119),(.225,-.14),(.247,-.14),(.259,-.166),(.287,-.181),(.307,-.167),(.312,.029)]
        rings=[]
        for f in (0,.5,1.):
            t=mix(a+gap,b-gap,f)
            rings.append([(x,y+offset+dz,z) for dr,offset in profile for x,z in [pt(t,q+dr)]])
        g.patch(rings,mat if RNG.random()<.313 else 'Cornice',True,True,False,True)
        if key:
            x=0
            g.box(0,y-.113,spring+r+.499,.314,.161,.362,'Cornice',.032)
            for k in range(3):
                g.box((k-1)*.083,y-.192,spring+r+.486,.034,.032,.243,'Lime4',.009)
def weep(g,x,z,width,base_y=-.225):
    # A short bronze discharge pipe and travertine backing.
    g.box(x,base_y,z,.209,.179,.176,'Cornice',.022)
    a=V((x,base_y,z))
    b=a+V((RNG.uniform(-.024,.024),-width,-.071))
    u=(b-a).normalized()
    g.beam(a,b,.072,'Bronze',12,.064)
    g.beam(b-u*.035,b,.077,'Verdigris',12)
    g.beam(b,b+u*.002,.048,'Aperture',10)
def dentils(g,w,y,z,h,depth):
    for i in range(27):
        width=RNG.uniform(.137,.151)
        worn=RNG.random()<.081
        face(g,(i-13)*w/27,y+(.043 if worn else 0),z+RNG.uniform(-.008,.007),width,depth-(.069 if worn else .016),h-(RNG.uniform(.013,.072) if worn else 0),'Cornice',.009,False)
def rail(g,z):
    # A low open parapet set well behind the sculpture.
    for sign in (-1,1):
        for i in range(4):
            x=sign*(.96+i*.332)
            g.beam((x,.496,z+.08),(x,.496,z+1.013),.036,'Bronze',8)
            g.cyl(x,.496,z+.913,.057,.127,'Gold',8)
            g.box(x,.497,z+.095,.123,.127,.154,'Cornice',.016)
        g.beam((sign*.939,.496,z+1.001),(sign*2.091,.496,z+1.001),.051,'Bronze',8)
        g.beam((sign*.943,.496,z+.255),(sign*2.112,.496,z+.255),.023,'Bronze',7)
def shutters(g,r,variation):
    if not variation:return
    rng=RNG
    for side in (-1,1):
        if (side==1 and variation==1) or (side==-1 and variation==2):continue
        fraction=rng.uniform(.39,1)
        if variation==3:fraction=1
        width=r*.96*fraction
        x=side*(r-width*.5)
        for k in range(4):
            g.box(x+(k-1.5)*width/4,.46,39.07,width*.247,rng.uniform(.068,.095),2.875,'Umber' if rng.random()<.6 else 'Oak',.006)
        for h in (37.942,39.941):
            g.box(x,.381,h,width*.962,.063,.084,'Oak')
            for k in (-1,1):g.ball(x+k*.329*width,.346,h,.027,.014,.026,'Copper',6,4)
        g.beam((x-width*.471,.387,37.982),(x+width*.47,.387,39.919),.044,'Umber',4)
