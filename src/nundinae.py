"""Vendors in the outer ring. Turned vessels, baskets, handcarts and linen."""
from romans import *
from siting import Plot,GARDENS

def wheel(g,x,y,radius,phase,wood):
    # The tyre and rim have separate profiles. The spokes enter a pinned nave.
    sign=1 if y>0 else -1
    def p(i,r,d=0):
        a=tau*i/32+phase
        return (x+cos(a)*r,y+d,radius+sin(a)*r)
    for i in range(32):
        col='Umber' if i%7==3 else wood
        for a,b,w,m in ((radius-.069,radius-.015,.046,col),(radius-.015,radius,.047,'Basalt')):
            g.patch([[p(j,a,-w),p(j,a,w),p(j,b,w),p(j,b,-w)] for j in (i,i+1)],m,True)
    for i in range(10):
        j=32*i/10
        g.beam(p(j,.087),p(j,radius-.051),.0371,wood,6,.026)
        g.beam(p(j,radius-.048,sign*.044),p(j,radius-.048,sign*.058),.016,'Bronze',5)
    for a,b,r,m in ((-.13,.125,.108,wood),(.095,.12,.114,'Copper'),(.12,.144,.082,'Umber'),(.129,.163,.047,'Bronze')):
        g.beam((x,y+sign*a,radius),(x,y+sign*b,radius),r,m,11)

def amphora(g,p,scale,dye,angle):
    i=len(g.v)
    g.lathe(0,0,0,[(0,.044),(.057,.088),(.308,.196),(.464,.206),(.567,.177),
                        (.644,.089),(.772,.073),(.863,.075),(.881,.103),(.918,.102),(.931,.071),(.788,.061)],dye,12,True,False)
    g.cyl(0,0,.787,.061,.007,'Aperture',10)
    for sign in (-1,1):
        g.wire([(sign*x,0,z) for x,z in ((.073,.854),(.129,.86),(.154,.815),(.166,.694),(.182,.628),(.168,.566))],.022,dye,5)
    g.cyl(0,0,.482,.207,.032,'Wine' if dye=='Siena' else 'Tile2',12,.196)
    g.transform(i,p,angle,scale)

def basket(g,p,scale,rng,fruit):
    start=len(g.v)
    g.lathe(0,0,0,[(0,.186),(.206,.246),(.328,.264),(.339,.236),(.181,.184)],'Rope',10)
    for r,z in [(.197,.035),(.224,.125),(.244,.205),(.259,.291),(.268,.328)]:
        g.wire([polar(a,r,z) for a in np.linspace(0,tau,13)],.014,'Oak' if z!=.328 else 'Umber',4)
    for j in range(13):
        g.beam(polar(tau*j/13,.177,.008),polar(tau*j/13,.259,.318),.012,'Rope',4)
    for j in range(18):
        t=tau*j*.381;r=.193*sqrt(j/18)
        center=polar(t,r,.426-(r/.195)**2*.074)
        g.ball(*center,.058,.054,.047,fruit if rng.random()<.835 else 'Ochre',5,3)
    g.transform(start,p,rng.random()*tau,scale)

def crate(g,point,rate,ang,dye):
    first=len(g.v)
    g.box(0,0,.202,.657,.496,.398,dye)
    for j in range(5):g.box(0,(j-2)*.108,.446,.769,.103,.057,dye if j!=2 else 'Oak')
    for sgn in (-1,1):
        for j in range(3):
            g.box(0,sgn*.272,.086+j*.135,.716,.044,.116,'Umber' if j==0 else dye)
            g.box(sgn*.352,0,.086+j*.135,.049,.551,.123,dye)
        for side in (-1,1):
            g.box(side*.344,sgn*.257,.218,.079,.086,.454,'Umber')
        for k in (-1,1):g.box(k*.227,0,.477,.026,.562,.018,'Rope')
    g.transform(first,point,ang,rate)

def wagon(rng,index):
    g=G();u=rng.uniform
    wood=rng.choice(['Oak','Oak','Umber'])
    g.beam((0,-.952,.538),(0,.952,.538),.064,'Umber',8)
    for side in (-1,1):
        wheel(g,0,.847*side,.537,rng.uniform(0,tau),wood)
        g.beam((-.938,.447*side,.614),(2.09,.399*side,.93),.068,wood,6,.056)
        g.beam((1.772,.415*side,.878),(2.094,.396*side,.93),.069,'Rope',7)
        g.beam((.634,.433*side,.643),(.822,.445*side,.023),.055,wood,6)
    for i in range(10):
        g.box((i-4.5)*.198,0,.749,.193,1.34,.097,'Umber' if i%3==2 else wood)
    for sign in (-1,1):
        for i in range(4):
            g.box((i-1.5)*.635,sign*.646,1.098,.068,.075,.766,'Oak')
            g.box((i-1.5)*.635,sign*.647,1.476,.086,.089,.059,'Copper')
        for j in range(3):
            g.box(0,sign*.668,.895+j*.197,2.029,.073,.151,wood)
            g.box(sign*.959,0,.895+j*.197,.079,1.338,.151,wood)
        g.beam((-.882,.695*sign,.817),(.812,.695*sign,1.365),.025,'Rope',5)
    if index%3==0:
        for i in range(3):
            for side in (-1,1):
                amphora(g,((i-1)*.605,.317*side,.797),u(1.09,1.354),rng.choice(['Siena','Tile3','Tile4','Tile1']),u(0,pi))
        # Folded cloth over the end rail
        g.patch([[(-1.019+u(-.011,.012)+dx,j*.11,z+.011*sin(2*j)) for dx,z in [(.14,1.28),(.068,1.413),(0.,1.374),(-.029,.965)]] for j in range(-4,5)],'Saffron',sm=True)
    elif index%3==1:
        for side in [-1,1]:
            for i in (-1,1):
                crate(g,(side*.42,i*.282,.801),1.04,u(-.04,.04),wood)
        crate(g,(-.317,.138,1.308),1.1,u(-.18,.18),wood)
        basket(g,(.463,-.174,1.309),1.28,rng,'Crimson')
        basket(g,(.461,.396,1.309),.935,rng,'Pine7')
    else:
        for h in range(3):
            for j in range(3-h):
                y=(j-(2-h)*.5)*.392
                for a in [-1,1]:
                    g.beam((a*(.948+u(-.042,.024)),y,1.01+h*.335),(a*.023,y,1.01+h*.335),.176,rng.choice(['Sail0','Sail2','Sail3','Wine','Oxblood','Saffron','Crimson']),10,.181)
                    for x in [.193,.807]:g.beam((a*x,y,1.01+h*.335),(a*(x+.035),y,1.01+h*.335),.182,'Rigging',10)
    basket(g,(-1.414,-.368,.008),1.34,rng,'Ochre')
    amphora(g,(-1.339,.342,.006),1.245,'Tile4',1.045)
    actor,_,_=person(True,True,False)
    g.add(actor,(1.421,-.025,.008),-1.65+u(-.33,.33))
    return g

def market_ring():
    from latium import PLAZA,TREES
    rng=random.Random(74102)
    static=random.getstate()
    random.seed(24243)
    carts=[wagon(rng,k).mesh('Handcart and wares %02d'%k) for k in range(6)]
    random.setstate(static)
    bounds=[Plot(*p) for p in GARDENS]
    for o in layer(PLAZA).objects:
        if o.name.startswith('Merchants'):
            bounds.append(Plot(*o.location.xy,2.913,1.478,o.rotation_euler.z))
    for ob in layer(TREES).objects:
        if ob.location.length<147:bounds.append(Plot(*ob.location.xy,.898,.898))
    n=0
    for i,a in enumerate(evenly(A+30,B+30,128)[:-1]):
        if abs(sin(a*2))<.227 or (cos(a)<-.45 and abs(sin(a))<.604):continue
        if sin(a)>.927 or rng.random()>.541:continue
        yaw=tangent(a)+rng.uniform(-.255,.255)+pi*(i%2)
        p=offset(a,-.769,rng.uniform(28.1,29.3))
        plot=Plot(*p.xy,2.43,1.24,yaw)
        if any(plot.overlaps(q) for q in bounds):continue
        bounds.append(plot)
        instance(carts[n%6],'Handcart',PLAZA,p,yaw)
        n+=1
    s['Handcarts']=n
    log(n,'handcarts at the edge of the market')
