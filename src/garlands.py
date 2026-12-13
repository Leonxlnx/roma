"""Hand-carved attributes and folded drapery for the exterior galleries."""
from stone import *

def victory(g,xyz,r,opening=.1):
    center=V(xyz)
    def ring(a):return V((sin(a),-.104*cos(a),-cos(a)))
    def advance(a):return V((cos(a),.104*sin(a),sin(a)))
    def leaf(p,q,w,t):
        b=p.lerp(q,.51)
        c=b+w*.162-Y*.011
        for sign in (-1,1):
            wing=b+w*sign
            g.poly([p,c,q,wing],t)
            g.poly([p,wing,q,b+Y*.006],t)
        g.beam(p,c,.0029,'Gilt',5,.0021)
    for sg in (-1,1):
        g.wire([tuple(center+ring(t*sg)*r) for t in np.linspace(-.11,pi-opening,34)],.055*r,'Bronze',7)
        for i in range(13):
            a=sg*(-.04+i*(pi-opening-.138)/13)
            unit=ring(a);p=center+unit*r
            t=advance(a)*sg
            for j in (-1,1):
                q=p+(t*.315+unit*(j*.219)-Y*(.022*(1+sin(7*a))))*r
                leaf(p,q,(unit*.077-t*j*.047)*r,'Gold' if j>0 else 'Gilt')
        for j in range(7):
            a=sg*(.239+j*.371)
            g.ball(*(center+ring(a)*r-Y*.022),.013,.014,.013,'Gilt',7,4)
        g.wire([tuple(center+ring(0)*r+V((sg*.051*sin(5*t),.013*t,-.241*t))) for t in np.linspace(0,1,16)],.016,'Bronze',6)
    g.ball(*(center+ring(0)*r),.045,.042,.044,'Gilt',10,6)

def attributes(g,kind,sg):
    if kind==0:
        # A writer carrying a bound scroll.
        p=V((.766,-.339,1.914))
        u=V((-.265,-.117,.954)).normalized()
        g.beam(p-u*.214,p+u*.36,.065,'Marble',19,.068)
        for w in (-.207,.287,.339):
            g.beam(p+u*w,p+u*(w+.022),.073,'Bronze' if w==.287 else 'Gilt',17)
        g.beam(p+u*.36,p+u*.364,.038,'Plinth',13)
        g.wire([p-Y*.067+u*.285,p-Y*.087+u*.171,p-Y*.064+X*.043+u*.094],.013,'Gold',7)
    if kind==1:
        # A small celestial sphere with two narrow brass meridians.
        p=V((-.796,-.472,1.873))
        r=.188
        g.ball(*p,r,r,r,'Marble',24,12)
        g.lathe(p.x,p.y,1.623,[(0,.056),(.045,.065),(.066,.118),(.084,.129),(.105,.103)],'Gilt',18)
        for s in (1,-1):
            def pos(t):
                return p+V((.854*cos(t),sin(t),.52*cos(t)*s))*(r+.002)
            g.wire([tuple(pos(a)) for a in np.linspace(0,tau,49)],.009,'Gold',6)
            for i in range(16):
                q=pos(i*tau/16)
                g.ball(*q,.012,.012,.012,'Bronze',6,4)
    if kind==2:
        # A lyre, seven strings stretched from the bridge to the pegs.
        h=V((.071,-.442,1.307))
        for sign in (-1,1):
            p=[(-.032,-.051,-.175),(.179,-.055,-.158),(.305,-.062,-.064),(.389,-.053,.052),(.39,-.059,.178),(.322,-.047,.339),(.306,-.051,.473),(.361,-.055,.592)]
            g.wire([h+V((sign*x,y,z)) for x,y,z in p],lambda j:.054-.0031*j,'Bronze',10,True)
            g.ball(*(h+V((sign*.362,-.059,.596))),.052,.049,.051,'Gilt',10,6)
        g.ball(*(h+V((0,-.041,-.137))),.348,.092,.146,'Marble',16,8)
        g.beam(h+V((-.38,-.068,.474)),h+V((.38,-.068,.474)),.027,'Gold',10)
        g.beam(h+V((-.193,-.126,-.094)),h+V((.193,-.126,-.094)),.022,'Gold',10)
        for k in range(-3,4):
            q=h+V((k*.069,-.088,.473))
            g.beam(q,h+V((k*.051,-.131,-.096)),.0056,'Gilt',5)
            g.beam(q-Y*.045,q+Y*.044,.014,'Gilt',6)
    if kind==3:
        # A laurel crown held just above eye level.
        victory(g,(-.759,-.403,2.482),.254,.13)
    # Bronze fibula clasping the mantle, with four tiny leaves.
    p=V((.313*sg,-.251,1.896))
    g.beam(p+Y*.071,p-Y*.055,.074,'Bronze',16,.073)
    g.beam(p-Y*.055,p-Y*.059,.062,'Gilt',16)
    g.ball(*(p-Y*.059),.026,.018,.026,'Gold',12,7)
    for i in range(4):
        t=tau*i/4
        g.ball(*(p-Y*.064+V((.045*cos(t),0,.045*sin(t)))),.009,.008,.009,'Bronze',7,4)

def stole(g,sg,variant,m):
    # A diagonal fold from hip to shoulder. Hollow creases and rounded ribs
    # are part of the continuous sheet, including the return at the shoulder.
    fall=[]
    for j in range(48):
        t=j/47
        row=[]
        for i in range(33):
            v=i/32
            wrinkle=.0183*sin(11*pi*v+1.01*t)+.0068*sin(25*pi*v+3.46*t)
            x=sg*(-.405+.812*t-.018*sin(pi*t)-.048*v*t)
            y=-.157-.159*sin(pi*t)**.652-.057*t+wrinkle
            z=1.469+.504*t-.371*sin(pi*t)**.829-v*(.221+.117*sin(pi*t))+.007*sin(4*t+variant)
            row.append((x,y,z))
        fall.append(row)
    g.patch(fall,m,sm=True)
    for i in [0,-1]:
        g.wire([q[i] for q in fall],.018,m,7)
    drape=[]
    for j in range(28):
        t=j/27;row=[]
        for i in range(37):
            v=i/36
            deep=sin(v*9*pi+t*1.7)
            x=sg*(.405+.079*sin(pi*t)+.047*deep-.032*t+.047*t**2*sin(v*4+variant))
            y=-.166+v*.418-.043*cos(4*pi*v+t)
            z=1.963-1.228*t+.058*t*t*cos(pi*v*3)+.046*deep*t*t
            row.append((x,y,z))
        drape.append(row)
    g.patch(drape,m,sm=True)
    g.wire(drape[-1],.017,m,7)
    g.wire([q[0] for q in drape],.018,m,7)

def clipeus(g):
    # Repoussé cords in alternating spirals around the shield boss.
    for sign in (-1,1):
        p=[]
        for i in range(241):
            a=tau*i/240
            r=1.348+sign*.026*sin(40*a)
            p.append((r*cos(a),-.137+sign*.024*cos(40*a),r*sin(a)))
        g.wire(p,.022,'Gilt' if sign==1 else 'Bronze',6)
    for j in range(24):
        t=tau*(j+.5)/24
        c=V((cos(t),0,sin(t)))
        w=V((-sin(t),0,cos(t)))
        p=c*.502-Y*.219
        q=c*1.091-Y*.212
        mid=p.lerp(q,.43)
        g.poly([p,mid-w*.065,q,mid-Y*.077],'Gilt')
        g.poly([p,mid-Y*.077,q,mid+w*.065],'Gold')

def cartouche(kind):
    """Four repoussé patterns for the alternating gilt roundels in the attic."""
    from sculpture import medallion
    from pulvinar import eagle
    g=G()
    if kind==0:
        medallion(g,0,0,0,1.471)
        clipeus(g)
        return g
    back=['Bronze','Copper','Verdigris','Bronze'][kind]
    g.beam((0,.083,0),(0,-.076,0),1.46,back,61,1.458)
    g.beam((0,-.071,0),(0,-.169,0),1.142,back,61,1.132)
    for r,depth,w,mat in [(1.414,-.084,.055,'Gilt'),(1.335,-.104,.026,'Bronze'),(1.176,-.116,.053,'Gold'),(1.073,-.166,.021,'Gilt')]:
        g.wire([(r*cos(t),depth,r*sin(t)) for t in np.linspace(0,tau,75)],w,mat,7)
    for i in range(45):
        a=tau*i/45
        g.ball(1.241*cos(a),-.11,1.241*sin(a),.048,.042,.048,'Gilt',8,5)
    if kind==2:
        eagle(g,0,-.188,0,.441)
        for side in (-1,1):
            g.wire([(side*.822*sin(t),-.197,-.873*cos(t)) for t in np.linspace(-.11,1.385,24)],.029,'Gold',7)
            for i in range(9):
                a=.13*i
                p=V((side*.83*sin(a),-.198,-.873*cos(a)))
                d=V((side*cos(a),0,sin(a)))
                v=V((-side*sin(a),0,cos(a)))
                for h in (-1,1):
                    q=p+d*.164+v*.093*h
                    mid=p.lerp(q,.49)
                    g.poly([p,mid+v*.042,q,mid-Y*.043],'Gold')
                    g.poly([p,mid-v*.042,q,mid-Y*.043],'Gilt')
        g.ball(0,-.19,.728,.15,.057,.146,'Gold',16,8)
    if kind in (1,3):
        n=12 if kind==1 else 8
        g.ball(0,-.214,0,.266,.156,.266,'Gilt',24,12)
        for j in range(n):
            angle=tau*j/n
            u=V((cos(angle),0,sin(angle)))
            v=V((-sin(angle),0,cos(angle)))
            rows=[]
            for i in range(13):
                a=i/12
                m=sin(pi*a)**.652
                b=u*(.137+.85*a)-Y*(.171+.126*(1-a))
                rows.append([b+v*((.168 if kind==1 else .199)*m*k/3)-Y*(.081-.023*abs(k))*m for k in range(-3,4)])
            g.patch(rows,'Gilt' if j%2 else 'Gold',sm=True)
            g.wire([p[3] for p in rows],.014,'Gold',5)
            if kind==3:
                q=.79*u+.331*v-Y*.206
                g.ball(*q,.128,.071,.128,'Gilt',12,6)
    return g
def placement():
    # Keep a mixed order, with no repeats in the next four bays or directly above.
    rng=random.Random(38491)
    def draw(avoid):
        row=[]
        for i in range(80):
            ban=set(row[-4:])|{avoid[i]}
            if i>75:ban.update(row[:i-75])
            candidates=[v for v in range(12) if v not in ban]
            row.append(min(candidates,key=lambda v:row.count(v)+rng.random()*1.24))
        return row
    a=draw([-1]*80)
    b=draw(a)
    return a,b
