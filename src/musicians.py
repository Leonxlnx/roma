"""Hand-shaped people, instruments and beat-by-beat articulation of the musicians."""
from velarium import *
PARADE='20   Pompa • procession'
SPEED=1.04167
PERIOD=26
def head(g,skin,hair,role,variation):
    i0=len(g.v)
    # Full cross-sections through the jaw, cheeks, brow, temples and crown
    rows=[]
    for z,rx,ry,y in [(-.123,.025,.035,-.054),(-.116,.046,.057,-.039),(-.091,.066,.081,-.024),(-.069,.077,.089,-.014),(-.049,.082,.097,-.006),(-.026,.091,.102,-.003),(-.014,.092,.102,0),(.012,.091,.097,.003),(.031,.091,.103,.001),(.07,.089,.098,.005),(.103,.078,.082,.008),(.132,.043,.053,.012),(.136,.008,.011,.014)]:
        row=[]
        for j in range(20):
            a=tau*j/20
            cheek=.009*exp(-((z+.027)/.027)**2)*sin(2*a)**2*max(0.,-sin(a))
            row.append((rx*cos(a),y+ry*sin(a)-cheek,z))
        rows.append(row)
    g.patch(rows,skin,True,True,True)
    g.beam((0,-.093,.028),(0,-.126,-.035),.009,skin,11,.015)
    g.ball(0,-.125,-.036,.016,.018,.012,skin,9,5)
    for sg in (-1,1):
        g.ball(.092*sg,.005,-.011,.016,.018,.029,skin,9,6)
        g.ball(.103*sg,.002,-.009,.006,.008,.014,'Chisel',7,5)
        g.wire([(.017*sg,-.102,.021),(.037*sg,-.1,.028),(.059*sg,-.086,.024),(.068*sg,-.076,.017)],.0052,hair,6)
        g.ball(.041*sg,-.087,.004,.018,.006,.006,'Stola2',9,4)
        g.ball(.039*sg,-.092,.004,.0064,.004,.006,'Aperture',8,5)
        g.wire([(.023*sg,-.094,.005),(.039*sg,-.091,.01),(.057*sg,-.086,.006)],.0024,hair,5)
        g.ball(.013*sg,-.112,-.04,.011,.009,.007,skin,8,4)
        g.wire([(0,-.111,-.064),(.011*sg,-.111,-.062),(.026*sg,-.103,-.063)],.0037,'Chisel',6)
        if variation%4==1:
            g.wire([(.079*sg,-.019,-.034),(.068*sg,-.043,-.084),(.042*sg,-.081,-.102),(.009*sg,-.086,-.113)],.015,hair,7)
    g.ball(0,-.107,-.07,.022,.005,.005,skin,8,4)
    if variation%4==1:g.ball(0,-.079,-.112,.045,.032,.021,hair,9,5)
    g.ball(0,.01,.088,.101,.112,.069,hair,16,9)
    g.ball(0,.051,.039,.096,.073,.092,hair,14,7)
    for layer,count in [(0,18),(1,14),(2,9)]:
        for j in range(count):
            a=tau*(j+.41*layer)/count
            r=1-.109*layer-.055*layer*layer
            h=.031+.045*layer-.045*sin(a)*r+.006*cos(4*a+variation)
            x=r*.091*cos(a)
            y=r*.098*sin(a)+.002
            g.ball(x,y,h,.025,.029,.031,hair,8,4)
            g.wire([(x+.008*cos(a),y+.015*sin(a),h-.022),(x+.023*cos(a+.3),y+.025*sin(a+.3),h+.002),(x+.01*cos(a+.71),y+.02*sin(a+.71),h+.024)],.007,hair,5)
    # Narrow tied fillet and small paired laurel leaves
    g.wire([(.109*cos(a),.007+.117*sin(a),.048-.022*sin(a)) for a in np.linspace(0,tau,26)],.008,'Gilt' if role!='drum' else 'Wine',6)
    if role in ('sign','float','horn'):
        for sg in (-1,1):
            for i in range(11):
                a=pi*.52-i*.243
                d=V((sg*cos(a),sin(a),0))
                t=V((sg*sin(a),-cos(a),.17))
                p=d*.119+V((0,.007,.048-.022*sin(a)))
                tip=p+t*.044+d*.01+Z*(.028 if i%2 else .013)
                mid=p.lerp(tip,.51)
                g.poly([p,mid+Z*.012,tip,mid+d*.007],'Gilt')
                g.poly([p,mid+d*.007,tip,mid-Z*.011],'Gold')
    g.transform(i0,(0,-.028,1.611),.017*sin(variation) if role=='horn' else .133*sin(variation*3.764),(.97+.05*cos(variation),1.014,1.008))

def forearm(g,b,c,sg,skin,gold=True):
    b=V(b);c=V(c)
    elbow=b.lerp(c,.27)
    wrist=b.lerp(c,.91)
    g.beam(b,elbow,.052,skin,12,.061)
    g.beam(elbow,wrist,.061,skin,12,.034)
    g.beam(wrist,c,.035,skin,11,.037)
    for v in (.73,.775):
        g.beam(b.lerp(c,v),b.lerp(c,v+.037),.047,'Gilt' if gold else 'Copper',12,.046)
    g.ball(*c,.047,.045,.054,skin,10,6)
    for j in range(4):
        z=.033-.019*j
        p=c+V((sg*.028,-.012,z))
        g.wire([p,c+V((sg*.014,-.041,z)),c+V((-sg*.012,-.042,z-.006)),c+V((-sg*.026,-.036,z-.008))],.012,skin,6,True)
    g.beam(c+V((-sg*.022,.006,.017)),c+V((sg*.009,-.043,.028)),.017,skin,9,.012)

def play_drum(ob,skin,n):
    # The 150 bpm recording has eighth-note attacks every five film frames.
    # Rotate the stick, hand and forearm together, with a quick lift after contact.
    for sg in (-1,1):
        g=G()
        b=V((sg*.315,-.021,1.143))
        c=V((sg*.196,-.266,1.14))
        tip=V((sg*.107,-.488,1.024))
        forearm(g,b,c,sg,skin,False)
        g.beam(c.lerp(tip,-.318),tip,.014,'Oak',9,.011)
        g.beam(c.lerp(tip,.731),tip,.015,'Copper',9,.016)
        g.ball(*tip,.034,.034,.035,'Plinth',12,7)
        g.transform(0,-b)
        a=g.obj('Mallet • '+('R' if sg>0 else 'L'),PARADE,tuple(b));a.parent=ob
        phase=(0 if sg>0 else 5)+.069+.055*sin(n*3.12+sg)
        for f in range(-19,1028,10):
            accent=1 if (f-1)%40==0 else .831
            if 521<=f<=641:accent={521:1,561:1.04,601:1.083,621:.76,631:.936}.get(f,.924 if sg==1 else .798)
            peak=(.642+.047*sin(n+.214*f))*accent
            for dt,angle in [(0,0),(1.762,.353),(4.026,.711),(6.453,1),(8.417,.617)]:
                a.rotation_euler.x=-angle*peak
                a.keyframe_insert('rotation_euler',index=0,frame=f+dt+phase)

def horn(g):
    g.wire([(0,-.13,1.55),(0,-.333,1.537),(.01,-.41,1.501),(.038,-.452,1.45),(.081,-.483,1.372),(.137,-.482,1.257),(.166,-.441,1.193),(.166,-.372,1.151),(.166,-.29,1.14),(.166,-.214,1.146),(.166,-.168,1.159)],.021,'Gold',10)
    g.beam((0,-.133,1.55),(0,-.196,1.548),.031,'Gilt',12,.019)
    g.wire([(.166,-.168+.437*cos(a),1.596+.437*sin(a)) for a in np.linspace(-pi/2,2.214,48)],lambda j:.022+.000747*j,'Gold',11)
    bell=V((.166,-.43,1.946))
    axis=V((0,-.8,-.6))
    v=V((0,.6,-.8))
    # Hollow, flared bell with rolled lip and a dark throat
    rings=[]
    for t,r in [(0,.058),(.093,.066),(.162,.077),(.237,.106),(.283,.144),(.294,.148),(.302,.143),(.295,.135),(.272,.121),(.223,.09),(.157,.066),(.085,.04)]:
        rings.append([tuple(bell+axis*t+r*(X*cos(a)+v*sin(a))) for a in np.linspace(0,tau,25)[:-1]])
    g.patch(rings,lambda j,k:'Gilt' if k in (3,4,5,6) else 'Copper' if k>6 else 'Gold',True,False,True,True)
    g.beam(bell+axis*.083,bell+axis*.094,.049,'Aperture',16)
    for a in np.linspace(-1.5,2.02,6):
        p=V((.166,-.168+.437*cos(a),1.596+.437*sin(a)))
        d=V((0,-sin(a),cos(a)))
        g.beam(p-d*.014,p+d*.014,.031+.00891*(a+1.5),'Bronze',12)
    g.beam((.166,-.148,1.143),(.166,-.266,2.01),.019,'Bronze',9)
    g.beam((.166,-.261,1.446),(.006,-.342,1.507),.016,'Gilt',7)

DRUM_TILT=-.388
def drum_placement(y,z):
    # The drumhead pivots on the player's strike. Leave room for a forward knee.
    c=cos(DRUM_TILT);s=sin(DRUM_TILT)
    return -.488+c*(y+.234)-s*(z-1.024),1.024+s*(y+.234)+c*(z-1.024)

def drum(g):
    start=len(g.v)
    g.cyl(0,-.379,.644,.287,.313,'Oak',32)
    g.cyl(0,-.379,.954,.29,.035,'Sail1',36)
    for h in (.644,.943):
        g.cyl(0,-.379,h,.297,.029,'Bronze',32)
        g.cyl(0,-.379,h+.001,.301,.009,'Gilt',32)
    for j in range(14):
        a=tau*j/14
        for sign in (-1,1):
            b=a+.221*sign
            g.beam((.297*cos(a),-.379+.297*sin(a),.647),(.297*cos(b),-.379+.297*sin(b),.969),.008,'Rope',6)
        g.ball(.299*cos(a),-.379+.299*sin(a),.663,.013,.012,.013,'Gilt',6,4)
    g.v[start:]=[(x,*drum_placement(y,z)) for x,y,z in g.v[start:]]
    for sg in (-1,1):
        p=(sg*.257,*drum_placement(-.244,.967))
        clasp=V((sg*.203,-.229,1.191))
        g.wire([(sg*.149,-.082,1.45),(sg*.166,-.169,1.296),clasp,p],.022,'Umber',8)
        g.ball(*clasp,.027,.028,.029,'Gold',9,5)
        g.ball(*p,.036,.035,.038,'Bronze',9,5)
        g.ball(*V(p)+X*.027*sg,.016,.018,.018,'Gilt',8,5)

STANDARD_REACH=.095
def pole(g):
    first=len(g.v)
    g.cyl(0,-.348,.324,.031,3.717,'Oak',10)
    g.cyl(0,-.348,3.723,.048,.367,'Gold',10)
    g.beam((-.535,-.353,3.622),(.535,-.353,3.622),.036,'Bronze',10)
    for side in (-1,1):
        g.ball(.54*side,-.354,3.622,.058,.061,.061,'Gold',10,6)
        for j in range(5):
            g.wire([(side*.532,-.35,3.59),(side*.525,-.37,3.52),(side*(.524+.009*(j-2)),-.36,3.41)],.007,'Gilt',6)
    for x in np.linspace(-.412,.412,8):
        g.wire([(x,-.331,3.591),(x,-.335,3.661),(x,-.404,3.67),(x,-.446,3.615)],.012,'Embroidery',7)
    for z in (.323,.431,.75,1.737,1.856,1.943,2.073,3.573,3.893):
        g.cyl(0,-.348,z,.046,.044,'Bronze',12)
        g.cyl(0,-.348,z+.032,.047,.012,'Gilt',12)
    g.ball(0,-.348,3.986,.109,.099,.107,'Gold',14,8)
    g.beam((0,-.344,4.044),(0,-.344,4.182),.055,'Gilt',10,.029)
    g.transform(first,(0,-STANDARD_REACH,0))

def tunic(g,role,skin,robe,trim,n):
    hair='Hair'+str(I(0,4))
    # Linen is pulled in at the waist, then gathered into the belt
    sections=[(.979,.171,.133),(1.028,.168,.135),(1.041,.183,.154),(1.061,.193,.158),(1.109,.185,.146),(1.19,.189,.154),(1.292,.208,.161),(1.386,.221,.147),(1.439,.189,.129),(1.478,.098,.081),(1.475,.081,.074)]
    rows=[]
    for h,rx,ry in sections:
        row=[]
        for i in range(52):
            t=tau*i/52
            f=(.0072*cos(14*t+h+n*.32)+.0041*sin(t*9-h*4+n))*(.53+abs(1-h)*1.386)
            row.append(((rx+f)*cos(t),(ry+f)*sin(t),h+.009*sin(3*t+h*4+n*.4)))
        rows.append(row)
    def cloth(i,j):
        if j>1 and i in (34,35,42,43):return trim
        if j==9:return 'Embroidery'
        return robe
    g.patch(rows,cloth,True,True,True)
    buckle=G()
    buckle.lathe(0,0,0,[(.952,.183),(.974,.19),(1.038,.187),(1.047,.182)],'Umber',22)
    for z in (.954,1.027):buckle.cyl(0,0,z,.19,.012,'Copper',24)
    for j in range(15):
        a=tau*j/15
        buckle.ball(.186*cos(a),.186*sin(a),.996,.013,.013,.016,'Gilt',7,4)
    g.add(buckle,sc=(1,.863,1))
    g.beam((0,-.157,1.002),(0,-.183,1.002),.055,'Gold',16)
    g.beam((0,-.181,1.002),(0,-.19,1.002),.041,'Bronze',16)
    g.ball(0,-.19,1.002,.021,.011,.021,'Gilt',9,4)
    g.cyl(0,-.018,1.399,.071,.156,skin,12,.061)
    head(g,skin,hair,role,n)
    for sg in (-1,1):
        a=(sg*.189,0,1.373)
        if role=='sign':
            b=(sg*.267,-.207,1.165+.08*sg);c=(.01,-.342-STANDARD_REACH,1.217+.207*sg)
        if role=='drum':
            b=(sg*.315,-.021,1.143);c=(sg*.196,-.266,1.14)
        if role=='horn':
            b=(sg*.298,-.132,1.184);c=(.026,-.34,1.521) if sg<0 else (.141,-.26,1.444)
        if role=='float':
            b=(sg*.263,-.12,1.138);c=(sg*.172,-.279,1.39)
        g.beam(a,b,.094,robe,12,.081)
        g.beam(V(b)-(V(b)-V(a))*.198,b,.086,trim,12,.083)
        g.beam(V(b)-(V(b)-V(a))*.045,b,.087,'Embroidery',12,.086)
        g.ball(*b,.061,.061,.064,skin,12,6)
        g.ball(*a,.096,.116,.094,robe,12,6)
        if role!='drum':forearm(g,b,c,sg,skin)
        g.beam((sg*.161,-.1,1.391),(sg*.161,-.137,1.391),.036,'Bronze',12)
        g.ball(sg*.161,-.139,1.391,.028,.01,.028,'Gilt',10,5)
    if role=='sign':pole(g)
    if role=='drum':drum(g)
    if role=='horn':horn(g)

def mantle(ob,role,n):
    g=G();rows=[]
    for j in range(23):
        v=j/22
        row=[]
        for k in range(27):
            u=k/26
            ripple=.033*sin(u*29+v*.63)+.012*sin(u*43+v*6+n)
            row.append(((u-.5)*(.421+.148*v),.089+.232*v**.63+ripple,1.427-.7*v+.043*cos(12*u+v*.5)-.066*sin(pi*u)*(1-v)))
        rows.append(row)
    def dye(i,j):
        if j in (18,21) or i in (0,25):return 'Embroidery'
        return 'Wine' if role=='horn' else 'Crimson'
    g.patch(rows,dye,sm=True)
    obj=g.obj('Silk mantle',PARADE);obj.parent=ob
    xyz=np.array(g.v,dtype='f')
    u=xyz[:,0]/.5+.5;v=np.clip((1.43-xyz[:,2])/.722,0,1)
    deform=[]
    for a in (0,pi/2):
        dz=np.zeros_like(xyz)
        dz[:,0]=.039*v*v*np.sin(v*3.1+u*1.6+a)
        dz[:,1]=v*(.041*np.sin(v*5+.321*u+a)+.023*np.cos(v*10+u*7+a))
        dz[:,2]=v*v*(.031*np.cos(v*7.42+u*5+a))
        deform.append(dz)
    crowd_keys(obj,deform,PERIOD*1.012,n*.617,'Ripple')

def march_pose(phase,side):
    u=(phase+(.5 if side>0 else 0))%1
    half=SPEED*PERIOD/50
    if u<.5:
        y=half*(u*2-.5);lift=0;pitch=0
    else:
        t=2*u-1
        y=half*(.5-t*t*(3-2*t)+.145*sin(2*pi*t))
        lift=.134*sin(t*pi)**1.318
        pitch=.491*sin(t*tau)*sin(t*pi)**.761
    ankle=V((side*.107,y,.087+lift))
    hip=V((side*.084,0,.881-.019*cos(4*pi*phase)))
    f=hip-ankle
    kneeh=(max(.001,.423**2-f.length_squared*.25))**.5
    knee=(hip+ankle)*.5+V((0,-f.z,f.y)).normalized()*kneeh
    return ankle,knee,hip,pitch

def legs(phase,skin):
    g=G()
    for side in (-1,1):
        ankle,knee,hip,pitch=march_pose(phase,side)
        calf=ankle.lerp(knee,.632)+Y*.018
        # The same longitudinal meridian must stay on the same side of each
        # calf across all keys. An axis switch would twist the skin mid-stride.
        for p,q,levels in [
                (ankle,knee,[(0,.039,.041,0),(.125,.038,.043,.005),(.29,.043,.048,.009),(.49,.052,.059,.013),(.641,.061,.071,.016),(.776,.061,.068,.011),(.883,.058,.06,.003),(1,.061,.063,0)]),
                (knee,hip,[(0,.062,.064,0),(.14,.067,.071,.003),(.35,.076,.084,.005),(.54,.079,.089,.006),(.72,.073,.082,.004),(.88,.065,.071,.001),(1,.058,.066,0)])]:
            d=(q-p).normalized()
            v=d.cross(X).normalized()
            u=v.cross(d).normalized()
            rows=[]
            for t,rx,ry,dy in levels:
                center=p.lerp(q,t)+Y*dy
                rows.append([tuple(center+u*(rx*cos(i*tau/12))+v*(ry*sin(i*tau/12))) for i in range(12)])
            g.patch(rows,skin,True,True,True)
        g.ball(*knee,.066,.071,.067,skin,12,6)
        for t in [.14,.27,.39]:
            pt=ankle.lerp(calf,t)
            g.beam(pt,pt+(calf-ankle).normalized()*.022,.043+t*.032,'Umber',10)
        for k in (-1,1):
            g.wire([ankle.lerp(calf,f*.467)+V((k*.049*cos(b),.058*sin(b),0)) for f,b in ((0,-pi/2),(.23,0),(.5,pi/2),(.75,pi),(1,pi*1.5))],.009,'Copper',6)
        start=len(g.v)
        g.ball(0,-.05,-.021,.061,.137,.048,skin,11,6)
        g.ball(0,-.116,-.036,.068,.084,.026,skin,12,6)
        for i in range(5):g.ball((i-2)*.023,-.18+.003*abs(i-2)**2,-.045,.013,.021,.013,skin,7,4)
        g.ball(0,-.062,-.064,.074,.158,.016,'Umber',14,5)
        for yy in (-.039,-.115):
            g.wire([(.063*cos(t),yy,-.05+.077*sin(t)) for t in np.linspace(0,pi,9)],.012,'Copper',7)
        g.beam((0,-.034,.024),(0,-.126,.013),.014,'Umber',7)
        cs=cos(pitch);sn=sin(pitch)
        g.v[start:]=[(x+ankle.x,y*cs-z*sn+ankle.y,z*cs+y*sn+ankle.z) for x,y,z in g.v[start:]]
    return g
