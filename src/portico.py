"""Eight additional clothed allegories for the arcades. All sculpted in local metres."""
from togati import *
from garlands import attributes
FIGURES=('Orator','Sheaves','Reader','Water carrier','Comedy','Architect','Peace','Fruit')
# Mantle side, arrangement, head type and angles, then two arms in shoulder space.
POSES=(
    (-1,3,1,(7,4,-21),((-.654,-.145,2.038),(-.727,-.274,2.403),'salute'),((.529,-.165,1.533),(.264,-.47,1.715),'fold')),
    (1,0,2,(11,-3,19),((-.426,-.21,1.534),(-.187,-.517,1.473),'cup'),((.57,-.154,1.504),(.327,-.489,1.479),'stem')),
    (-1,1,1,(28,-3,-4),((-.511,-.179,1.524),(-.296,-.554,1.628),'cup'),((.501,-.188,1.536),(.281,-.566,1.627),'cup')),
    (-1,2,3,(17,5,-11),((-.627,-.157,1.574),(-.653,-.536,1.78),'cup'),((.536,-.082,1.492),(.253,-.425,1.432),'fold')),
    (1,3,0,(10,6,24),((-.557,-.124,1.552),(-.796,-.472,1.632),'open'),((.644,-.149,1.641),(.612,-.524,1.847),'cup')),
    (1,1,0,(23,-6,-12),((-.493,-.151,1.493),(-.215,-.512,1.471),'cup'),((.487,-.139,1.503),(.219,-.524,1.486),'cup')),
    (1,3,3,(5,2,-25),((-.471,-.148,1.486),(-.227,-.46,1.664),'fold'),((.66,-.207,1.706),(.677,-.443,2.082),'stem')),
    (-1,0,2,(13,5,21),((-.531,-.159,1.516),(-.357,-.505,1.369),'cup'),((.476,-.145,1.519),(.347,-.498,1.373),'cup')))

def fingers(g,p,sg,mode):
    if mode=='stem':
        for j in range(4):
            q=p+Z*.032*(j-1.5)
            g.wire([q+V((.075*cos(t)*sg,-.067*sin(t)-.02,.009*sin(t))) for t in np.linspace(-.493,2.44,11)],
                   lambda i:.0184-i*.00047,M,7,True)
        g.wire([p+Z*.052,p+Z*.072-Y*.05,p+Z*.044-X*.038*sg-Y*.081],.022,M,8,True)
        return
    if mode=='salute':
        u=V((sg*.221,-.231,1)).normalized();v=X*sg
    elif mode=='open':
        u=V((sg*.72,-.671,.22)).normalized();v=V((-.318,-.117,.835)).normalized()
    elif mode=='cup':
        u=-Y;v=X*sg
    else:
        u=V((-.789*sg,-.45,.31)).normalized();v=Z
    normal=u.cross(v).normalized()
    if mode=='cup' and normal.z<0:normal=-normal
    if mode=='salute' and normal.y>0:normal=-normal
    if mode=='open' and normal.z<0:normal=-normal
    for j in range(4):
        off=(j-1.5)
        q=p+v*.032*off+u*.026
        length=.148-.019*abs(j-1.232)
        if mode in ('salute','open'):length*=1.178
        line=[]
        for t in (0.,.162,.446,.719,.83,1.):
            lateral=.026*t*off if mode in ('salute','open') else .004*t*off
            curl=normal*(.077*t**2 if mode=='cup' else .026*t**2 if mode=='salute' else .053*t*t)
            line.append(q+u*(length*t)+v*lateral+curl)
        g.wire(line,lambda i:.0178-.00123*i,M,8,True)
    g.wire([p-v*.041,p-v*.077+u*.032+normal*.029,p-v*.101+u*.066+normal*.032,p-v*.106+u*.109+normal*.049],.0213,M,8,True)

def arm(g,h,record,variant):
    e,p,mode=record;p=V(p);e=V(e)
    a=V((.364*h,-.008,1.851))
    g.ball(*a,.152,.151,.142,M,20,12)
    tube(g,a,e,[(-.086,.143,.152),(.075,.165,.161),(.436,.162,.148),(.742,.151,.149),(.833,.161,.156),(.871,.143,.15)],True)
    tube(g,a,e,[(.487,.121,.113),(.756,.114,.105),(.941,.087,.09),(1.,.092,.093)])
    g.ball(*e,.096,.092,.092,M,18,11)
    tube(g,e,p,[(-.027,.073,.085),(.152,.1,.093),(.262,.096,.092),(.574,.075,.078),(.816,.056,.06),(.943,.063,.071),(.996,.07,.07)])
    g.ball(*p,.077,.075,.069,M,18,10)
    if variant in (1,3,6,7):
        tube(g,e,p,[(.779,.063,.068),(.79,.069,.073),(.837,.068,.071),(.841,.064,.067)],False,'Gilt')
    fingers(g,p,h,mode)
    return p

def blossoms(g,centre,scale,leaf='Gold'):
    # Punched bronze calyx and folded petals.
    g.ball(*centre,scale*.33,scale*.21,scale*.31,'Bronze',8,5)
    for k in range(6):
        a=k*tau/6
        u=V((cos(a),0,sin(a)))*scale;v=V((-sin(a),0,cos(a)))*scale
        q=centre+u*.62-Y*scale*.113
        tip=centre+u
        g.poly([centre,q-v*.249,tip,q-Y*.011],leaf)
        g.poly([centre,q-Y*.011,tip,q+v*.249],leaf)

def headdress(g,index):
    # Foliage, simple bands, or a draped edge over the hair. Local to the head.
    if index in (1,6,7):
        p=[V((.171*sin(t),.012-.194*cos(t),.103+.028*cos(t))) for t in np.linspace(-pi,pi,57)]
        g.wire(p,.0132,'Gold',7)
        for k in range(12,46,3):
            o=p[k]
            if index!=6:blossoms(g,o,.039,'Gilt' if k%2 else M)
            else:
                q=o.lerp(p[k+2],.569)+Z*.057
                g.poly([o,q-.017*Y,p[k+3]+Z*.039,q+.011*Y],'Gold')
                g.beam(o,p[k+2]+Z*.062,.009,'Gilt',5,.003)
    if index in (0,3,7):
        # A soft palla covering the back of the head, open at the temples.
        rows=[]
        for j in range(57):
            t=(j+.098)/56.098
            angle=min(pi*.5,4.35*t)
            z=.055+.194*cos(angle)-.833*max(0.,t-pi/8.7)
            r=sin(angle)
            row=[]
            for i in range(59):
                v=i/58;a=.862+.172*r-1.027*max(0,t-.411)
                ang=mix(a,tau-a,v)
                fold=.029*sin(39.1*v+.74*t)+.014*cos(21.3*v+4*t)
                width=(.198+.351*max(0,t-.431)+fold*.67)*r
                reach=(.207+fold+.092*t)*r
                row.append((width*sin(ang),-.079+.081*r-reach*cos(ang),z+.014*r*sin(4*ang+t)))
            rows.append(row)
        g.patch(rows,M,sm=True,inv=True)
        for edge in (0,-1):
            g.wire([p[edge] for p in rows],.016,M,7)
            g.wire([p[1 if not edge else -2] for p in rows],.007,'Gilt',6)
    if index in (2,4,5):
        for z,r in [(.067,.017),(.105,.015)]:
            g.wire([(.17*sin(a),.017-.186*cos(a),z+.044*cos(a)) for a in np.linspace(0,tau,43)],r,'Gilt' if index==4 else M,8)

def rush(g,p,q,w,mat):
    shaft=q-p;v=shaft.cross(Y).normalized()*w
    mid=p.lerp(q,.544)
    g.poly([p,mid-v,q,mid-Y*w*.68],mat)
    g.poly([p,mid-Y*w*.68,q,mid+v],mat)
    g.beam(p,q,.005,'Bronze',5,.0029)

def harvest(g,p):
    rng=random.Random(9217)
    for i in range(13):
        k=(i-6)/6
        top=V((.53+.291*k,-.537+rng.uniform(-.157,.054),2.314-.233*k*k+rng.uniform(-.091,.074)))
        mid=p.lerp(top,.476)-Y*.046
        low=p+(p-mid)*.81
        g.wire([low,p,mid,top],.011,'Gilt',6,True)
        if i%3==2:
            blossoms(g,top,.061,M)
            continue
        tip=top+V((.052*k,-.019,.14))
        g.beam(top,tip,.01,'Bronze',6,.003)
        for j in range(6):
            o=top.lerp(tip,j/6)
            rush(g,o,o+V((.037*(1 if j%2 else -1),-.012,.067)),.017,'Gold')
        rush(g,mid,top.lerp(mid,.41)+X*.101,.034,M)

def tablets(g,p):
    corner=len(g.v)
    for sg in (-1,1):
        start=len(g.v)
        g.box(.156*sg,0,.185,.307,.041,.378,'Bronze',.009)
        g.box(.156*sg,-.018,.185,.269,.024,.337,M,.006)
        for h in range(10):
            g.box(.156*sg,-.031,.312-h*.027,.225-.017*(h%3),.007,.0065,'Plinth')
        g.transform(start,p,-sg*.37)
    for h in (.057,.293):
        g.wire([tuple(p+V((cos(a)*.033,sin(a)*.04,h))) for a in np.linspace(0,tau,19)],.0078,'Gold',6)
    tilt=Matrix.Rotation(radians(23.62),3,'X')
    g.v[corner:]=[tuple(p+tilt@(V(q)-p)) for q in g.v[corner:]]

def hydria(g,p):
    first=len(g.v)
    g.lathe(0,0,0,[(0,.079),(.015,.081),(.046,.06),(.118,.131),(.197,.153),(.31,.142),(.374,.075),(.427,.055),(.504,.059),(.521,.083),(.536,.083),(.541,.052),(.461,.046)],M,24)
    for z,r in [(.02,.079),(.21,.156),(.232,.156),(.514,.083),(.533,.084)]:g.cyl(0,0,z,r,.012,'Gilt',24)
    for side in (-1,1):
        g.wire([(side*x,0,z) for x,z in [(.135,.227),(.176,.269),(.192,.34),(.187,.414),(.169,.456),(.101,.467),(.064,.446)]],.018,'Gold',9,True)
    for j in range(20):
        a=j*tau/20
        g.wire([polar(a,r,z) for z,r in [(.044,.064),(.11,.132),(.18,.154)]],.006,'Gilt',5)
    g.transform(first,p,.24,1.135)

def comedy(g,p):
    begin=len(g.v)
    g.lathe(0,0,0,[(0,.069),(.068,.137),(.259,.186),(.332,.187),(.404,.134),(.446,.063)],M,34)
    for h in (-1,1):
        g.ball(.077*h,-.17,.264,.05,.024,.034,'Umber',18,12)
        g.wire([(.021*h,-.184,.317),(.056*h,-.192,.348),(.105*h,-.166,.35),(.151*h,-.109,.302)],.014,'Gilt',7)
        g.ball(.104*h,-.135,.19,.053,.041,.069,M,13,9)
        for j in range(4):
            g.wire([(.143*h+.039*h*cos(a),-.021-.022*j,.266-j*.089+.064*sin(a)) for a in np.linspace(.37,tau,16)],.016,'Gilt',7)
    g.ball(0,-.191,.226,.041,.05,.081,M,14,9)
    g.ball(0,-.148,.109,.089,.036,.055,'Umber',22,11)
    g.wire([(.098*sin(a),-.174+.029*abs(sin(a)),.111+.069*cos(a)+.019*sin(a)**2) for a in np.linspace(0,tau,23)],.014,M,8)
    for j in range(13):
        a=(j-6)*.213
        g.ball(.193*sin(a),-.056,.307+.134*cos(a),.048,.081,.063,'Gold' if j%2==0 else M,11,7)
    g.transform(begin,p,.247)

def portico(g,p):
    first=len(g.v)
    for z,w,d in ((0,.598,.329),(.032,.56,.309),(.291,.579,.343),(.321,.604,.365)):
        g.box(0,0,z,w,d,.039,M if z!=.291 else 'Gold',.006)
    for j in range(5):
        for sy in (-1,1):
            x=(j-2)*.116;y=sy*.113
            g.lathe(x,y,.043,[(0,.034),(.019,.034),(.028,.026),(.203,.021),(.218,.032),(.231,.036)],M,11)
    g.box(0,0,.171,.389,.132,.247,'Bronze')
    g.prism([(-.301,.336),(.301,.336),(0,.445)],-.176,.176,'Gilt')
    for sgn in (-1,1):
        g.beam((sgn*.304,-.18,.337),(0,-.18,.449),.014,M,7)
    blossoms(g,V((0,-.188,.38)),.046)
    g.transform(first,p,.028)

def olive(g,p):
    axis=V((-.159,.025,.59))
    def point(v):return p+axis*v-X*.117*sin(pi*v)+Y*.022*sin(7*v)
    path=[point(v) for v in np.linspace(-.431,1.,37)]
    g.wire(path,.016,'Gilt',8)
    for i in range(16):
        t=i/17
        r=point(t);shift=V(((.166+.027*sin(i*3))*(1 if i%2 else -1),-.017,.09))
        q=r+shift
        g.beam(r,q,.0076,'Gold',6,.0031)
        rush(g,r.lerp(q,.48),q+Z*.058,.031,'Gilt')
        rush(g,q,q+.612*shift,.027,'Gold')
        g.ball(*(q-.034*Z),.026,.025,.045,M,9,6)

def fresh(g,p):
    begin=len(g.v)
    g.lathe(0,0,0,[(0,.202),(.033,.247),(.161,.329),(.189,.34),(.201,.311),(.16,.29)],M,30)
    for z,r in [(.014,.232),(.076,.281),(.168,.339),(.198,.345)]:
        g.wire([polar(t,r,z+.008*sin(t*24)) for t in np.linspace(0,tau,97)],.011,'Gilt',7)
    for j in range(22):
        a=j*tau/22
        g.beam(polar(a,.238,.023),polar(a+.05,.334,.171),.007,'Bronze',5,.011)
    for i in range(21):
        a=tau*i*.381966;r=.256*sqrt(i/21)
        n=polar(a,r,.331-.12*(r/.256)**2)
        g.ball(*n,.068,.067,.073,'Gold' if i%5==1 else M,10,7)
        rush(g,n+Z*.066,n+Z*.102+polar(a,.068),.021,'Verdigris')
    g.transform(begin,p,.038,(1,.652,1))

def figure(number):
    if number<4:return togatus(number)
    index=number-4
    sg,dr,head,angles,left,right=POSES[index]
    g=G()
    for side in (-1,1):foot(g,side,sg)
    fabric(g,sg,dr)
    # Adjust the silhouette of the mantle around each different gesture.
    for j,(x,y,z) in enumerate(g.v):
        if z<.18:continue
        row=sin(min(z,2.025)*pi/2.025)
        width=.09*sin(index*3.93+2.14*z)*row
        g.v[j]=(x*(1+width),y*(1-width*.324),z)
    g.lathe(-.044*sg,-.011,1.952,[(0,.149),(.07,.127),(.13,.111),(.182,.106),(.231,.109)],M,25)
    p=arm(g,-1,left,index)
    q=arm(g,1,right,index)
    moulded_head(g,head,sg,angles,index)
    attributes(g,-1,sg)
    if index==1:harvest(g,q-Y*.046)
    if index==2:tablets(g,(p+q)*.5+V((0,.086,.031)))
    if index==3:hydria(g,p+V((0,-.056,.057)))
    if index==4:comedy(g,q-Y*.066+Z*.057)
    if index==5:portico(g,(p+q)*.5+V((0,-.073,.08)))
    if index==6:olive(g,q-Y*.038)
    if index==7:fresh(g,(p+q)*.5+V((0,-.072,.022)))
    height=(1.012,1.062,.997,1.033,1.061,1.025,1.016,1.082)[index]
    g.transform(0,sc=((.884,.912,.869,.921,.919,.966,.947,.921)[index],.912,height))
    pts=np.asarray(g.v)
    assert np.isfinite(pts).all() and pts[:,2].max()<2.883 and pts[:,2].min()>-.006,(index,pts.min(axis=0),pts.max(axis=0))
    return g
