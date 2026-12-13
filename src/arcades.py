from pigments import *
from sculpture import *
import lapidary as lap
OUT='01   Travertine arcades'
CIR='02   Ambulatories'
STAT='03   Gilding and statuary'
PAV='04   Platea'
A,B=94.4,78.1
bays=evenly(A,B)
W=sum((offset(bays[i])-offset(bays[i+1])).length for i in range(80))/80
def baypose(j,d=0):
    a=bays[j];b=bays[(j+1)%80] if j!=79 else tau
    p=offset(a,0,-d);q=offset(b,0,-d)
    return (p+q)*.5,atan2((q-p).y,(q-p).x),((q-p).length/W,1,1)
def interval(g,x,y,h0,h1,w,d,m,b=0):g.box(x,y,(h0+h1)/2,w,d,h1-h0,m,b)
def mould(g,width,z,profile,m='Cornice',back=.63,x=0,y=0):
    for h,front in profile:
        g.box(x,y+(back-front)*.5,z+h*.5,width,back+front,h,m,min(.011,.09*h))
        z+=h
def ring(g,x,y,z,r,w,d,m,count=28,ry=None,lo=0,hi=pi):
    if ry is None:ry=r
    g.patch([[(x+a*cos(t),b+y,z+(a-r+ry)*sin(t)) for a,b in [(r+w,0),(r,0),(r,d),(r+w,d)]] for t in np.linspace(lo,hi,count+1)],m,True,True)
def masonry(g,x,y,z,w,d,h,n,ma=lime,b=.013):
    for i in range(n):
        k=z+(i+.5)*(h/n)
        lap.face(g,x,y+d*.5,k,w,d,h/n,ma() if callable(ma) else ma,b*1.467)
def arch(g,width,z,spring,r,thick,crown,depth=2.21,y=0,ma=lime,ornate=True):
    # A true semicircular vault with individually cut voussoirs and a backed spandrel
    w=width*.5
    R1=r+thick
    ma1=ma if callable(ma) else lambda:ma
    n=21 if ornate else 13
    for side in (-1,1):
        wt=w-r
        if ornate:
            masonry(g,side*(r+wt*.5),y,z,wt+.009,depth,spring-z,round((spring-z)/.64),ma)
            mould(g,wt+.18,spring-.301,[(.052,.098),(.083,.074),(.072,.129),(.098,.154)],'Cornice',depth+.073,side*(r+wt*.5),y)
        else:g.box(side*(r+wt*.5),y+depth/2,(z+spring)*.5,wt+.012,depth,spring-z,ma1())
        # triangular web between radiating arch blocks and horizontal courses
        for j in range(5 if ornate else 2):
            steps=5 if ornate else 2
            def span(h):return min(w-.001,sqrt(max(.0,R1*R1-h*h)))
            h0=R1*j/steps;h1=R1*(j+1)/steps
            p=[(w,h0),(w,h1)]+[(span(h),h) for h in np.linspace(h1,h0,7)]
            points=[(side*x,spring+h) for x,h in (p if side>0 else p[::-1])]
            if ornate:lap.cut(g,points,y+.003,y+depth-.008,ma1(),.019,False)
            else:g.prism(points,y+.003,y+depth-.008,ma1())
    h0=spring+R1-.018
    if not ornate:
        for j in range(n):
            a,b=j*pi/n,(j+1)*pi/n
            poly=[(r*cos(a),spring+r*sin(a)),(R1*cos(a),spring+R1*sin(a)),(R1*cos(b),spring+R1*sin(b)),(r*cos(b),spring+r*sin(b))]
            g.prism(poly,y,y+depth,ma1())
        g.box(0,y+.5*depth,(crown+h0)*.5,width+.013,depth,crown-h0,ma1())
    else:
        lap.archrim(g,y,spring,r,R1,depth,n)
        lap.courses(g,width+.013,y,y+depth,h0,crown,4,rows=(2 if crown-h0>.985 else 1))
        ring(g,0,y+depth-.08,spring,r-.028,.166,.164,'Cornice',n)
def entablature(g,z,H,level):
    def band(lo,hi,d,m='Cornice',b=.008):
        lap.courses(g,W+.019,-d,2.21,z+lo*H,z+hi*H,3 if hi-lo<.194 else 4,m if m=='Cornice' else None,b*1.514,hi-lo>.094)
    band(0,.098,.098);band(.098,.176,.175);band(.176,.259,.218)
    band(.259,.298,.29);band(.298,.333,.352);band(.333,.637,.186,'Lime1')
    band(.637,.683,.265);band(.683,.733,.342);band(.733,.82,.238)
    d=.65 if level>=2 else .5
    if level>=1:
        lap.dentils(g,W,-.281,z+.771*H,.092*H,.379)
    band(.82,.861,.476);band(.861,.903,d);band(.903,.96,d-.107)
    band(.96,1,d+.062)
def arcade_block(seed=0):
    lap.start(seed)
    g=G()
    for j,(z,z1) in enumerate([(0,11.9),(11.9,23.1),(23.1,34.3)]):
        floor=z+(0 if not j else 1.59)
        h=2.05 if j else 2.26
        ceiling=z1-h
        if j:
            lap.courses(g,W+.02,-.032,2.198,z,floor,4,b=.018,rows=2)
            lap.rail(g,floor)
            if (seed+j)%3==1:lap.weep(g,(-1)**(seed+j)*2.113,z+.59,.349)
            mould(g,W+.02,z,[(.121,.387),(.183,.245),(.108,.158)],back=1)
            mould(g,W+.02,floor-.218,[(.132,.14),(.086,.232)])
            interval(g,-W/2,-.214,z+.17,floor,1.552,.965,'Cornice',.022)
            g.box(-W*.5,-.294,floor-.079,1.68,1.062,.17,'Cornice',.014)
        spring=floor+(5.034 if j==0 else 4.113 if j==1 else 4.043)
        arch(g,W,floor,spring,2.12 if j==0 else 2.105,.75,ceiling)
        column(g,-W*.5,-.085,floor,ceiling-floor,j,.537 if j==0 else .498,'Cornice',True,lime())
        entablature(g,ceiling,h,j)
        if j:
            g.box(0,.83,floor+.21,1.695,1.518,.425,'Marble',.032)
            g.box(0,.83,floor+.48,1.81,1.633,.131,'Cornice',.021)
            g.box(0,.83,floor+.575,1.48,1.431,.079,'Plinth',.019)
        else:
            g.box(0,-.031,8.489,2.76,.141,.825,'Cornice',.025)
    return g
def attic(with_window,seed=0):
    lap.start(711+seed)
    g=G()
    z=34.3
    x=-W/2
    lap.courses(g,W+.026,-.125,2.485,z,z+1.84,4,b=.021,rows=2)
    mould(g,W+.017,z,[(.19,.402),(.09,.33),(.21,.247)],back=.46)
    mould(g,W+.017,35.86,[(.075,.278),(.14,.211),(.081,.35)])
    g.box(x,-.25,35.21,1.56,1,1.792,'Cornice',.029)
    g.box(x,-.251,36.065,1.72,1.17,.169,'Cornice',.024)
    r=1.023
    for j in range(13):
        zl=36.15+j*.73
        for side in (-1,1):
            t=j in [2,3,4,5] and with_window
            lo=r if t else (j%2-.5)*.81*side
            w=W*.5-lo
            first=w*lap.RNG.uniform(.321,.625)
            for x1,t1 in ((lo,first),(lo+first,w-first)):
                lap.face(g,side*(x1+t1*.5),1.136,zl+.365,t1+.009,2.273,.73,None,.018)
    # Pilasters and the mast bearing corbels
    for j in range(11):
        lap.face(g,x,-.124,36.213+(j+.5)*8.856/11,1.061,.554,8.856/11,'Cornice',.011)
    for h,w,d in [(36.246,1.471,.826),(36.382,1.31,.731),(36.501,1.158,.623),(44.77,1.147,.618),(45.31,1.445,.781)]:
        g.box(x,-.158,h,w,d,.149,'Cornice',.014)
    capital(g,x,-.083,44.481,2,.536,'Cornice',True)
    if with_window:
        for side in (-1,1):
            g.box(side*1.099,-.064,39.064,.202,.242,3.015,'Cornice',.018)
        for h in [37.561,40.575]:
            g.box(0,-.096,h,2.536,.392,.232,'Cornice',.012)
        for u in range(-4,5):g.box(.219*u,.28,39.071,.034,.08,2.98,'Bronze')
        g.box(0,.286,39.071,2.21,.06,.05,'Copper')
        lap.shutters(g,r,seed%4)
        for side in (-1,1):
            g.box(side*1.11,-.121,37.46,.253,.352,.173,'Lime4',.015)
    for x0 in [-W/3,0,W/3]:
        g.box(x0,-.217,42.391,.422,.547,.608,'Cornice',.026)
        g.box(x0,-.452,42.788,.577,1.028,.393,'Cornice',.022)
        g.box(x0,-.49,43.04,.667,1.207,.189,'Cornice',.017)
        g.beam((x0,-.13,42.037),(x0,-.794,42.759),.265,'Lime1',6)
        g.cyl(x0,-.782,43.124,.142,11.17,'Oak',10,.101)
        for h in [43.139,45.94,48.356,53.647,54.202]:
            g.cyl(x0,-.782,h,.158,.125,'Copper',10)
        g.cyl(x0,-.782,54.276,.152,.162,'Bronze',10,.107)
        g.ball(x0,-.782,54.502,.127,.127,.146,'Gold',8,5)
        for k in range(5):
            turn=43.49+.059*k
            g.wire([(x0+.153*cos(a),-.782+.153*sin(a),turn+.059*a/tau) for a in np.linspace(0,tau,13)],.028,'Rope',6)
        g.wire([(x0-.158,-.812,43.56),(x0-.193,-.948,43.39),(x0-.152,-1.02,43.157),(x0-.049,-1.039,43.056),(x0+.111,-.954,43.203),(x0+.089,-.827,43.544)],.034,'Rigging',7)
    entablature(g,45.594,2.037,3)
    interval(g,0,.625,47.631,48.326,W+.009,1.649,'Lime2',.017)
    g.box(0,.618,48.414,W+.018,1.91,.198,'Cornice',.019)
    return g

def corridors():
    g=G()
    for j,(z,z1) in enumerate([(0,11.9),(11.9,23.1),(23.1,34.3)]):
        wid=W*.932
        # inner ring of piers
        arch(g,wid,z,5.02+z,2.07,.614,z1,1.541,7.61,'Tufa',False)
        g.box(0,4.889,z-.097,W,5.723,.201,'Plinth')
        g.box(0,4.879,z1-.91,W+.02,5.84,1.805,'Tufa')
        g.box(0,11.25,z-.15,W,5.62,.29,'Plinth')
        g.box(0,13.07,z+5.33,W,2.31,10.671,'Tufa')
        # tangential vault and ribs
        floor=z+5.243
        for i in range(20):
            a=pi*i/20; b=a+pi/20
            def pt(x,t,r=2.754):return (x,4.904+r*cos(t),floor+r*sin(t))
            g.poly([pt(-W*.5-.096,a),pt(-W*.5-.096,b),pt(W*.5+.096,b),pt(W*.5+.096,a)],'Plinth')
            p=[pt(-wid/2,a,2.58),pt(-wid/2,b,2.58),pt(-wid/2+.24,b,2.58),pt(-wid/2+.24,a,2.58)]
            g.poly(p,'Cornice')
            g.poly([pt(-wid/2,a),pt(-wid/2,b),p[1],p[0]],'Cornice')
        # close the roof above plan
        for y in [2.28,7.56]:
            g.box(0,y,floor-.131,W,.37,.295,'Cornice',.018)
        for x in [-W*.435,W*.435]:g.box(x,4.9,z+8.743,.53,5.75,2.651,'Tufa')
    g.box(0,4.56,35.11,W,5.185,1.981,'Plinth')
    g.box(0,5.08,41.636,W,1.4,13.16,'Tufa')
    return g
def exterior():
    log('Arcades')
    random.seed(301)
    blocks=[arcade_block(i).mesh('Order I II III • bay '+str(i)) for i in range(12)]
    roofs=[attic(bool(i%2),i//2).mesh('Attic • '+str(i)) for i in range(10)]
    halls=corridors().mesh('Outer ambulatory')
    from portico import figure,FIGURES
    names=('Scroll','Sphere','Lyre','Laurel')+FIGURES
    figures=[figure(i).mesh('Robed marble '+str(i)) for i in range(len(names))]
    for i,me in enumerate(figures):me['Subject']=names[i]
    s['Sculpture types']=len(names)
    from garlands import cartouche,placement
    medals=[cartouche(i).mesh('Attic roundel '+str(i)) for i in range(4)]
    poses=placement()
    numerals=G();gate_count=0;portals=0
    random.seed(1207)
    for j in range(80):
        p,ang,sc=baypose(j)
        instance(blocks[(j*5+j//11)%12],'Arcade  '+roman(j+1),OUT,p,ang,sc)
        instance(roofs[(j+2*(j//9))%10],'Attic  '+roman(j+1),OUT,p,ang,sc)
        instance(halls,'Barrel vault  '+roman(j+1),CIR,p,ang,sc)
        def local(a,b,c):return p+V((a*cos(ang)-b*sin(ang),a*sin(ang)+b*cos(ang),c))
        if not j%2:instance(medals[(j//2+j//10)%4],'Gilded roundel',STAT,local(0,-.112,39.411),ang)
        for k,z in enumerate([14.102,25.302]):
            size=1.602 if k else 1.647
            instance(figures[poses[k][j]],'Marble figure  '+roman(j+1),STAT,local(0,.703,z),ang+U(-.2,.2),(size,)*3)
        # The four axial entrances were unnumbered. Count the nineteen
        # public entrances in each quadrant from the southern portal.
        section=(j-60)%80
        if not section%20:
            portals+=1
            continue
        gate=section-section//20
        gate_count+=1
        lettering=G();script(lettering,roman(gate),0,0,0,.535,'Cinnabar')
        # Long inscriptions are drawn more narrowly to fit the cartouche.
        extent=max(abs(v[0]) for v in lettering.v)
        scale=min(1.,1.243/max(.011,extent))
        idx=len(numerals.v)
        numerals.add(lettering,(0,-.101,8.224),0,(scale,.615,1.))
        numerals.transform(idx,p,ang,sc)
    assert (gate_count,portals)==(76,4)
    numbers=numerals.obj('Numbered gates  I to LXXVI',OUT)
    numbers['Numbered entrances']=gate_count
    numbers['Unnumbered axial entrances']=portals
    g=G()
    for i in range(4):
        g.rim(A-4,B-4,-.17*(i+1),5.18+.41*i,.177,'Cornice' if i==0 else 'Lime1',320)
    g.rim(A-2,B-2,-.81,4.91,.135,'Plinth',320)
    g.obj('Staged travertine podium',OUT)
    log('Arcades complete')
