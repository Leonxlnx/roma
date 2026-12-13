"""More detailed terracotta roofs, the Meta Sudans and the skyline of the valley."""
from stone import *

def roof_tiles(g,w,d,ridge,h,pitch,tile):
    # Four roof slopes. The pans run straight down the slope. Curved imbrices
    # cover the long seams. Each lip sits a little above the course below it.
    rng=random.Random(int(w*10071+d*583))
    x0=w+.429
    y0=d+.428
    z0=h+.176
    up=pitch-.176
    light=rng.choice(['Tile4','Tile5','Tile3'])
    shades=[tile]*15+['Tile1','Tile3',light]
    caps=[tile]*9+['Tile4','Tile5','Tile1','Tile3']
    arc=[(-cos(t),sin(t)) for t in (0,pi/4,pi/2,pi*.75,pi)]
    count=0
    for side in (-1,1):
        for on_y in (True,False):
            span=x0 if on_y else y0
            depth=y0 if on_y else x0-ridge
            n=max(1,round(math.hypot(depth,up)/.515))
            lanes=max(1,round(2*span/.382));step=2*span/lanes
            def half(v):
                return span+((ridge if on_y else 0)-span)*v
            def point(u,v,z):
                return (u,side*y0*(1-v),z0+up*v+z) if on_y else (side*(x0-(x0-ridge)*v),u,z0+up*v+z)
            rev=(side==1) if on_y else (side==-1)
            for k in range(n):
                va=k/n
                vb=(k+1)/n
                L1,L2=half(va),half(vb)
                for i in range(lanes):
                    u=-span+step*i
                    a=max(-L1,u); b=min(L1,u+step)
                    if b-a<.014:continue
                    c=clamp(b,-L2,L2);e=clamp(a,-L2,L2)
                    jitter=rng.uniform(-.0038,.0038)
                    lip=.048+jitter
                    v0=va+rng.uniform(-.019,-.003)/depth
                    pts=[point(a,v0,lip),point(b,v0,lip),point(c,vb,.014+jitter)]
                    if abs(c-e)>.006: pts.append(point(e,vb,.014+jitter))
                    mat=rng.choice(shades)
                    count+=1
                    g.poly(pts[::-1] if rev else pts,mat)
                    lipface=[point(a,v0,lip-.041),point(b,v0,lip-.041),pts[1],pts[0]]
                    g.poly(lipface[::-1] if rev else lipface,mat)
                    if u<=-L1+.085 or u>=L1-.085:continue
                    t=min(vb,(span-abs(u))/(span-(ridge if on_y else 0)))
                    if t-v0<.08/n:continue
                    cap=rng.choice(caps)
                    rows=[]
                    for v,r,z in ((v0-.064/depth,.0855,.044),(t,.0704,.017)):
                        row=[point(u+x*r,v,z+r*.889*y) for x,y in arc]
                        rows.append(row)
                    g.patch(rows,cap,False,False,True,rev)
                    if k==0:
                        g.poly(rows[0] if not rev else rows[0][::-1],'Tile2')
                        # A short raised semicircle at the end of the run.
                        for j in range(4):
                            x,y=arc[j];x2,y2=arc[j+1]
                            g.poly([rows[0][j],rows[0][j+1],point(u+x2*.066,v0-.065/depth,.041+y2*.059),point(u+x*.066,v0-.065/depth,.041+y*.059)],cap)
    # Rainwater reaches the street through a pot at each end of the eaves.
    for sign in (-1,1):
        y=sign*(y0-.027)
        g.beam((-x0,y,z0-.023),(x0,y,z0-.023),.097,'Tile2',8)
        for end in (-1,1):
            x=end*(x0-.221)
            g.beam((x,y,z0-.04),(x,y+.368*sign,z0-.11),.116,'Tile4',10,.128)
            g.beam((x,y+.367*sign,z0-.11),(x,y+.381*sign,z0-.113),.092,'Aperture',10)
            g.beam((x,y+.306*sign,z0-.10),(x,y+.362*sign,z0-.11),.144,'Tile3',10)
    return count

def ridges(g):
    from silva import contours
    contours(g)

def meta_sudans():
    from latium import BATHS
    from arcades import ring
    from romans import crowd_keys
    center=(-119,-31,-.725)
    f=G()
    # Broad travertine lip around the pool, with alternating wet and dry bands.
    for h,r,t,m in [(-.09,8.084,.296,'Plinth'),(.194,7.898,.316,'Lime3'),(.508,7.759,.119,'Green marble'),(.62,7.731,.218,'Marble')]:
        f.cyl(0,0,h,r,t,m,96)
    f.rimprof(7.245,7.245,[(0,.837),(.546,.837),(.546,.943),(.413,1.013),(.08,1.013),(0,.961)],'Marble',128)
    for i in range(72):
        t=tau*i/72
        f.beam(polar(t,7.29,1.012),polar(t,7.663,1.012),.009,'Siena',5)
    # The cylindrical socle and its shallow framed recesses.
    f.lathe(0,0,.002,[(.58,4.729),(1.04,4.709),(1.11,4.332),(1.299,4.272),(1.402,4.15),(1.53,4.08),(3.935,4.079),(4.017,4.24),(4.167,4.411),(4.365,4.451),(4.528,4.349),(4.691,3.722),(4.82,3.536)],'Marble',80)
    for h,r,thick,m in [(1.229,4.317,.081,'Siena'),(1.472,4.143,.106,'Cornice'),(3.92,4.119,.061,'Gold'),(4.219,4.459,.056,'Bronze'),(4.394,4.426,.073,'Cornice')]:
        f.wire([tuple(polar(t,r,h)) for t in np.linspace(0,tau,97)],thick,m,7)
    for i in range(12):
        start=len(f.v)
        f.box(0,-4.062,2.211,1.324,.08,1.493,'Green marble')
        p=len(f.v)
        f.cyl(0,0,0,.666,.085,'Green marble',24)
        f.v[p:]=[(x,-4.039-z,2.957+y) for x,y,z in f.v[p:]]
        ring(f,0,-4.168,2.967,.69,.147,.245,'Siena',18)
        for sign in (-1,1):
            f.cyl(sign*.749,-4.048,1.494,.09,1.417,'Lime1',10)
            f.box(sign*.749,-4.104,2.92,.291,.312,.149,'Cornice')
        f.ball(0,-4.103,2.866,.337,.157,.346,'Bronze',16,7)
        f.ball(0,-4.229,2.792,.215,.126,.209,'Gilt',14,7)
        f.beam((0,-4.176,2.72),(0,-4.51,2.657),.114,'Bronze',10,.073)
        f.transform(start,yaw=i*tau/12)
    # A flower and spherical finial. Narrow veins trickle down the sloping stone.
    f.lathe(0,0,0,[(4.738,3.507),(5.037,3.481),(5.217,3.316),(14.823,.893),(15.001,.993),(15.214,1.071),(15.427,.891),(15.538,.423),(16.139,.338)],'Plinth',88)
    for j in range(12):
        a=tau*j/12
        v=polar(a,1)
        p=polar(a,.231,15.683)
        b=polar(a,1.005,16.428)
        c=p.lerp(b,.55)+v*.234
        w=polar(a+pi/2,.247)
        f.poly([p,c-w,b,c+Z*.141],'Gilt')
        f.poly([p,c+Z*.141,b,c+w],'Gold')
    f.ball(0,0,16.568,.722,.722,.722,'Bronze',20,11)
    f.wire([tuple(polar(t,.717,16.565)) for t in np.linspace(0,tau,56)],.032,'Gilt',7)
    f.obj('Meta Sudans • carved drum and gilded finial',BATHS,center)
    water='Fons • reflected sky'
    g=G()
    rng=random.Random(827)
    rings=[]
    for r in np.linspace(4.599,7.331,35):
        rings.append([tuple(polar(t,r,.901+.0161*sin(17*r+2.464*sin(t*12)))) for t in np.linspace(0,tau,145)[:-1]])
    g.patch(rings,water,True,False,True,True)
    for i in range(12):
        a=tau*i/12-pi/2
        g.wire([tuple(polar(a,4.492+1.156*u,2.656-1.812*u*u)) for u in np.linspace(0,1,16)],lambda i:.069-.039*i/15,water,8)
        p=polar(a,5.624,.929)
        for r in (.19,.29,.546):
            g.wire([tuple(p+polar(t,r,.014*cos(4*t))) for t in np.linspace(0,tau,23)],.018,water,5)
        for j in range(12):
            q=p+polar(2.4*j,rng.uniform(.033,.26),rng.uniform(.016,.145))
            g.ball(*q,.021,.022,.028,water,6,3)
    for j in range(124):
        a=tau*(j+rng.random())/124
        z1=rng.uniform(.04,.82)
        if j%4==0:z1=.995
        g.wire([tuple(polar(a+.006*sin(23*v+a*12),mix(.899,3.328,v),mix(14.821,5.217,v))) for v in np.linspace(.002,z1,16)],rng.uniform(.013,.029),water,5)
    v=g.obj('Meta Sudans • twelve streams',BATHS,center)
    q=np.asarray(g.v,dtype='f')
    waves=[]
    for shift in (0,pi/2):
        dz=np.zeros_like(q)
        dz[:35*144,2]=.024*np.sin(29*np.linalg.norm(q[:35*144,:2],axis=1)+shift)
        waves.append(dz)
    crowd_keys(v,waves,33,.625,'Ripples')
