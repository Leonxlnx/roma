"""Clothed marble orators and musicians. All dimensions in the sculptor's local frame."""
from stone import *
from garlands import attributes
M='Marble'
def tform(g,i,axis,origin):
    base=V(origin)
    g.v[i:]=[tuple(base+axis@V(p)) for p in g.v[i:]]
def moulded_head(g,kind,sg,angles=None,headdress_id=None):
    """Connect the chin, cheeks, recessed eyes, brow, temples and occiput with one mesh."""
    begin=len(g.v)
    from portraits import portrait,locks
    variant=kind if headdress_id is None else headdress_id+4
    portrait(g,kind,variant)
    locks(g,kind,variant)
    if headdress_id is not None:
        from portico import headdress
        headdress(g,headdress_id)
    # Vary gaze, inclination and proportions, with emphasis on faces seen from below.
    angle=Euler((radians((14,20,16,11)[kind]),radians((-5,4,-4,7)[kind]),radians((14,-15,23,-8)[kind]))).to_matrix()
    if angles is not None:angle=Euler(tuple(radians(v) for v in angles)).to_matrix()
    xscale=(1.033,1.105,1.017,1.048)[kind]*(1.+.024*sin(variant*5.14))
    tform(g,begin,angle@Matrix.Diagonal((xscale,1.003,.94)),(-.044*sg,-.035,2.253))

def foot(g,h,sg):
    k=len(g.v)
    # Sole, rising instep, toe joints and the leather bands carved over them.
    g.patch([[(.111*sin(a)*(1+.09*cos(a)),-.061-.224*cos(a),z) for a in np.linspace(0,tau,28,endpoint=False)] for z in [0,.026]],M,True,True)
    g.ball(0,-.038,.071,.104,.158,.062,M,17,9)
    g.ball(0,.034,.107,.081,.094,.102,M,17,9)
    g.cyl(0,.044,.125,.075,.321,M,19,.117)
    for j in range(5):
        edge=.025-.0019*j
        x=h*(-.072+.035*j)
        g.ball(x,-.205+.012*j,.053,edge,.066-.003*j,.033-.0028*j,M,11,7)
    for y in (-.122,-.056):
        g.wire([(.103*cos(t),y+.027*cos(t)*h,.036+(.083-.245*(y+.122)+.011)*sin(t)**.66) for t in np.linspace(0,pi,21)],.014,M,6)
    for r in (-1,1):
        g.wire([(.095*r,-.096,.074),(.073*r,-.04,.119),(.031*r,.053,.172)],.012,M,7)
    tform(g,k,Euler((0,0,h*.231)).to_matrix(),(h*.181,(-.088 if sg==h else .102),0))
def fabric(g,sg,kind):
    # A bent forward knee and a shifted hip shape the tension of the cloth.
    profile=[
    (.086,.352,.237,.019,.016),
    (.215,.349,.242,.029,.008),
    (.411,.333,.223,.026,.004),
    (.623,.302,.219,.027,.014),
    (.781,.303,.233,.021,.009),
    (1.002,.316,.242,-.023,.014),
    (1.256,.322,.24,-.028,.002),
    (1.427,.298,.225,-.033,0),
    (1.545,.309,.239,-.031,0),
    (1.716,.36,.25,-.019,0),
    (1.831,.405,.214,-.017,.006),
    (1.925,.415,.182,-.023,.009),
    (1.969,.348,.156,-.034,.002),
    (2.027,.158,.118,-.04,.003)]
    def shape(a,z,thickness):
        z=max(profile[0][0],min(z,profile[-1][0]))
        i=1
        while profile[i][0]<z:i+=1
        lo,hi=profile[i-1:i+1]
        f=(z-lo[0])/(hi[0]-lo[0])
        rx,ry,cx,cy=[mix(lo[q],hi[q],f) for q in range(1,5)]
        knee=exp(-((a-.59)/.55)**2-((z-.656)/.32)**2)
        cx-=.009*knee
        cy-=.092*knee
        cat=exp(-((a-.315)/.78)**2-((z-.221)/.324)**2)
        cy-=.038*cat
        return (sg*(cx+(rx+thickness)*sin(a)),cy-(ry+thickness)*cos(a),z)
    # Fine, straight grooves under the mantle. At the shoulders they lean into the neck.
    plate=[]
    for j in range(83):
        f=j/82
        row=[]
        for i in range(146):
            a=tau*(i/146-.5)
            hem=.132+.032*sin(4*a+kind)-.024*cos(a+.912)
            z=mix(hem,2.025,f)
            phi=a+.057*sin(4*a+z)+.065*sin(3.2*z+.4*kind)-.126*max(0,z-1.42)*sin(a)
            depth=.021-.01*clamp((z-1.25)*4)
            ridge=depth*(.927*sin(phi*16)+.56*sin(9*phi+1.6*z)+.273*sin(32*phi+.38))
            if z>1.515 and abs(a)<1.513:
                factor=clamp((z-1.515)*5)*clamp((1.513-abs(a))*4)
                ridge=mix(ridge,.011*sin(19*phi+3*z)+.004*sin(39*phi+2*z),factor)
            row.append(shape(a,z,ridge))
        plate.append(row)
    g.patch(plate,M,True,True,True,sg<0)
    g.wire(plate[0]+plate[0][:1],.0125,M,7)
    # Splayed fan of folds from the ankle across the knee. Each crease has a
    # convex lip and a shallow undercut. Broader areas follow the planted leg.
    panel=[]
    for j in range(94):
        v=j/93
        row=[]
        for i in range(117):
            t=i/116
            a=mix(-2.,2.2,t)+.04*sin(v*4+t*2+kind)
            base=.231+.518*t**2.5-.143*sin(pi*t)+.024*sin(7*t+kind)
            top=1.338+.268*t*t-.146*sin(pi*t)+.037*sin(5*t+kind)
            z=mix(base,top,v)
            # Unequal radii give several independent folds, gathered on one hip.
            diag=.53+.403*a+.027*sin(a*2.15+z*2+.71*kind)
            radius=sqrt((1.352-z)**2+diag**2)+.087*sin(kind*.91-.25)*sin(2.42*a-1.6*v)
            d=.057+.013*sin(5.1*a+z)*cos(3*z+kind)
            d-=.022*exp(-((a+.871)/.61)**2-((z-.68)/.44)**2)
            tension=clamp((a+1.392)*.692)*clamp((2.3-a)*1.17)
            for k,width,strength,tilt in ((.475,.034,.022,.04),(.663,.048,.045,.04),(.91,.047,.05,.024),(1.1,.035,.035,.057),(1.244,.031,.042,.04),(1.306,.018,.024,.021)):
                u=(radius-k-tilt*sin(3.57*a+4*z+kind*.47+k*3))/width
                d+=(strength*exp(-((u-.34)*.97)**2)-strength*.462*exp(-((u+.918)*1.7)**2))*(.34+.826*tension)
            d+=.022*sin(47*z-7*a+1.4*kind)*exp(-((a+.927)/.54)**2-((z-.48)/.25)**2)
            if t>.79:d+=.026*sin(91*t+v*1.8)*clamp((t-.79)*7)
            row.append(shape(a,z,d))
        panel.append(row)
    g.patch(panel,M,sm=True,inv=sg<0)
    for edge in [panel[0],panel[-1],[r[0] for r in panel],[r[-1] for r in panel]]:
        g.wire(edge,.0135,M,8)
    # Curved sinus. Each end tapers towards a hand or shoulder.
    loop=[]
    for j in range(57):
        v=j/56
        row=[]
        for i in range(87):
            t=i/86
            a=-1.884+t*3.437-.12*t*v+.038*cos(4.2*v+kind)*sin(t*pi)
            low=1.467+.103*t-(.49+kind*.041)*sin(t*pi)**.726+.041*sin(t*4.8-.41*kind)
            high=1.491+.179*t-.149*sin(pi*t)**.925-.018*sin(t*6.28+kind)
            z=mix(low,high,v)+.008*sin(5*t+6*v)
            phase=2*pi*(3.28*v+.117*sin(5*t+.272*kind+v)+.073*sin(7.5*v+t))
            fold=.026*cos(phase)-.009*sin(2*phase)+.004*sin(3*phase-1.4*t)
            thickness=.094+.054*sin(v*pi)*sin(t*pi)+fold*(.753+.247*sin(pi*t))+.009*sin(5*t+4*v)
            row.append(shape(a,z,thickness))
        loop.append(row)
    g.patch(loop,M,sm=True,inv=sg<0)
    for edge in [loop[0],loop[-1],[r[0] for r in loop],[r[-1] for r in loop]]:
        g.wire(edge,.017,M,8)
    # Convex folds falling into a high cowl. Return behind each shoulder.
    shawl=[]
    for j in range(77):
        v=j/76
        row=[]
        for i in range(91):
            t=i/90
            mid=sin(pi*t)**.842
            a=mix(-1.507,1.321,t)+.246*(v-.5)*cos(t*pi)
            z=mix(1.945-.458*(1-v),1.984-.255*(1-v),t)
            z-=(.254+.065*sin(v*2)+.152*(1-v))*mid*(1-.185*cos(t*pi))
            z+=.019*sin(2*pi*v)*mid+.015*sin(7*t+kind)
            fold=sin(tau*(5.66*v+.17*sin(5*t+2*v+kind)+.114*sin(13*t+v)))
            shoulder=sin(tau*(5.9*t+2.6*t*t+.076*sin(7*v)+.19*kind))
            thick=.067+.023*fold+.014*shoulder-.034*v+.025*sin(pi*t)
            thick+=.104*exp(-((z-1.283)/.212)**2)*mid
            row.append(shape(a,z,thick))
        shawl.append(row)
    g.patch(shawl,M,sm=True,inv=sg<0)
    for edge in [shawl[-1],shawl[0],[r[0] for r in shawl],[r[-1] for r in shawl]]:
        g.wire(edge,.014,M,7)
    # Fine cowl folds from the shoulder to the throat.
    cowl=[]
    for j in range(47):
        v=j/46
        row=[]
        for i in range(72):
            t=i/71
            x=mix(-.411,.336,t)+.028*sin(v*4+t*3+kind)
            tall=sin(pi*t)**.683
            z=1.997-(.087+(.37+.026*kind)*(1-v))*tall-.084*(1-v)
            z+=.034*cos(pi*t)*sin(pi*v)+.006*sin(t*13+2*v)-.078*exp(-(min(t,1-t)/.088)**2)
            y=-.056-.168*tall-.157*(1-v)*sin(pi*t)**1.462
            y+=.023*sin(v*pi*8.46+1.22*sin(8*t+kind))+.015*cos(t*22-.62*v)
            row.append((x*sg,y,z))
        cowl.append(row)
    g.patch(cowl,M,sm=True,inv=sg<0)
    for edge in [cowl[0],cowl[-1],[r[0] for r in cowl],[r[-1] for r in cowl]]:
        g.wire(edge,.0135,M,7)
    # The upper fold rises from one side of the waist, then sweeps over the opposite shoulder.
    band=[]
    for j in range(69):
        t=j/68
        row=[]
        for i in range(47):
            v=i/46
            ripple=.021*sin(8.76*pi*v+.68*sin(5*t+kind))+.008*cos(17.81*pi*v-1.1*t)
            a=mix(-1.413,.86,t)+.475*(v-.5)*t
            z=1.348+.103*v+.524*t**2.14-.132*sin(pi*t)**1.11+.081*t
            z+=.014*sin(pi*t*2+v+kind)
            d=.095+ripple+.069*sin(pi*t)+.052*exp(-((z-1.42)/.221)**2)
            if t>.924:d-=.041*(t-.924)/.076
            row.append(shape(a,z,d))
        band.append(row)
    g.patch(band,M,sm=True,inv=sg>0)
    for edge in [band[0],band[-1],[r[0] for r in band],[r[-1] for r in band]]:
        g.wire(edge,.016,M,7)
    # Cross the forearm, then fall in a cluster of longer flutes.
    drape=[]
    spread=(.537,.519,.502,.45)[kind]
    high=(1.771,1.671,1.595,1.913)[kind]
    for j in range(52):
        t=j/51
        row=[]
        for i in range(59):
            v=i/58
            ridge=.045*sin(10*pi*v+t+.14*kind)+.023*sin(17*pi*v-1.7*t)
            x=spread-.118*t+.046*sin(5*t+v+.419*kind)+ridge
            y=-.237+.54*v-.047*sin(t*3.1+.312*kind)-.086*(1-t)*cos(3.56*v)
            z=mix(high,.206+.321*v+.197*cos(pi*v*2.7+.3*kind)+.027*sin(14*pi*v),t)
            z+=.086*sin(pi*v)+.031*sin(v*pi*6.62)*(1-t)
            row.append((x*sg,y,z))
        drape.append(row)
    g.patch(drape,M,sm=True,inv=sg>0)
    for edge in [drape[-1],drape[0],[r[0] for r in drape],[r[-1] for r in drape]]:
        g.wire(edge,.019,M,8)

def tube(g,a,b,widths,ripple=False,material=M):
    a=V(a);b=V(b)
    axis=(b-a).normalized()
    x=axis.cross(Y if abs(axis.y)<.9 else X).normalized()
    y=axis.cross(x)
    n=48 if ripple else 18
    circles=[]
    for f,rx,ry in widths:
        row=[]
        for i in range(n):
            angle=tau*i/n
            centre=a.lerp(b,f)
            wav=.014*cos(9*angle+f*2)+.007*cos(6*angle-1.6*f) if ripple else 0
            lift=.021*cos(angle*3-3.5*f) if ripple else 0
            row.append(tuple(centre+axis*lift+x*(rx+wav)*cos(angle)+y*(ry+wav)*sin(angle)))
        circles.append(row)
    g.patch(circles,material,True,True,True)
    if ripple:g.wire(circles[-1]+circles[-1][:1],.012,material,7)
def arms(g,kind,sg):
    for h in (-1,1):
        active=sg==h
        shoulder=V((.372*h,-.008,1.851))
        if active:
            elbow=V([(.607,-.108,1.58),(-.63,-.129,1.535),(.589,-.193,1.52),(-.694,-.137,1.835)][kind])
            palm=V([(.762,-.302,1.912),(-.795,-.434,1.626),(.417,-.456,1.359),(-.773,-.372,2.218)][kind])
        else:
            elbow=V((h*.539,-.119,1.498))
            palm=V((h*(.198,.099,.192,.173)[kind],-.433,(1.536,1.41,1.331,1.266)[kind]))
            if kind==3:elbow+=V((.01,.013,-.118))
            if kind==1:elbow+=V((-.003,-.04,-.033))
            if kind==2:
                elbow=V((-.511,-.112,1.479))
                palm=V((-.147,-.535,1.307))
        g.ball(*shoulder,.15,.159,.124,M,19,10)
        tube(g,shoulder,elbow,[(-.13,.14,.145),(.1,.164,.158),(.43,.159,.142),(.62,.141,.15),(.868,.14,.147)],True)
        tube(g,shoulder,elbow,[(.34,.121,.11),(.75,.11,.105),(1,.092,.093)])
        g.ball(*elbow,.092,.096,.095,M,15,9)
        tube(g,elbow,palm,[(0,.084,.085),(.12,.098,.089),(.267,.096,.09),(.455,.08,.081),(.618,.068,.071),(.748,.059,.067),(.823,.054,.06),(.942,.059,.065)])
        forward=(palm-elbow).normalized()
        g.ball(*palm,.071,.061,.071,M,14,9)
        if active:
            if kind==0:
                u=V((-.265,-.117,.954)).normalized()
                for j in range(4):
                    q=V((.766,-.339,1.914))+u*(j-1.5)*.032
                    g.wire([q+V((.074*cos(t),-.073*sin(t),-.018*t)) for t in np.linspace(-.656,1.996-.06*j,9)],lambda i:.02-.0006*i,M,8,True)
                g.wire([palm+Z*.058,palm-X*.058-Y*.029+Z*.044,palm-X*.083-Y*.054+Z*.034],.023,M,8,True)
            elif kind==1:
                for j in range(4):
                    q=palm+X*.032*(j-1.5)
                    g.wire([q-.022*Y,q-.071*Y+.008*Z,q-.11*Y+.029*Z,q-.131*Y+.066*Z],.017,M,7,True)
                g.wire([palm+.033*X,palm+.073*X-.037*Y+.022*Z,palm+.082*X-.061*Y+.057*Z],.022,M,7,True)
            else:
                for j in range(4):
                    q=palm+Z*.0295*(j-1.5)
                    g.wire([q+V((.072*cos(t)*h,-.072*sin(t)-.018,.016*sin(t*.71))) for t in np.linspace(-.47,2.382,10)],lambda i:.019-.00045*i,M,7,True)
                g.wire([palm+Z*.032,palm+Z*.072-Y*.058,palm+Z*.071-X*.026*h-.087*Y],.021,M,7,True)
        else:
            for j in range(4):
                q=palm+Z*(j-1.5)*.028-Y*.032
                length=.122-abs(j-1.94)*.013
                g.wire([q,q-h*X*.068-Y*.014+Z*.02,q-h*X*length+.018*Y+Z*.021,q-h*X*(length+.021)+.056*Y+Z*.011],lambda i:.0175-.0015*i,M,7,True)
            g.wire([palm+Z*.019,palm+Z*.077-Y*.019,palm+Z*.099-X*h*.04],.019,M,8,True)

def togatus(kind):
    sg=(-1 if kind%2 else 1)
    g=G()
    for side in (-1,1):foot(g,side,sg)
    fabric(g,sg,kind)
    g.lathe(-.044*sg,-.011,1.952,[(0,.149),(.07,.127),(.13,.111),(.182,.106),(.231,.109)],M,25)
    arms(g,kind,sg)
    moulded_head(g,kind,sg)
    attributes(g,kind,sg)
    g.transform(0,sc=((.871,.929,.892,.854)[kind],.928,(1.037,1.03,1.047,1.029)[kind]))
    pts=np.asarray(g.v)
    assert np.isfinite(pts).all() and pts[:,2].max()<(3.012 if kind==3 else 2.789) and pts[:,2].min()>-.01,(kind,pts.min(axis=0),pts.max(axis=0))
    return g
