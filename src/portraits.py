"""Marble heads for the arcade. A continuous front surface carries all the planes
from the bridge and nostrils to the philtrum. The eyelids and ears return into it.
The curves describe imaginary faces. Local forward is negative Y."""
from stone import *
M='Marble'

def interpolate(knots, z):
    # Cubic Hermite with one-sided slopes at chin and crown.
    pts=np.asarray(knots,dtype=float);k=pts[:,0]
    index=np.clip(np.searchsorted(k,z)-1,0,len(k)-2)
    a=k[index];b=k[index+1];v=(z-a)/(b-a)
    out=[]
    for col in pts[:,1:].T:
        derivative=np.gradient(col,k)
        d=derivative[index]*(b-a)
        e=derivative[index+1]*(b-a)
        y=col[index];r=col[index+1]
        out.append(y+v*(d+v*(3*(r-y)-2*d-e+v*(d+e-2*(r-y)))))
    return out

def portrait(g,kind,variant):
    female=kind in (2,3)
    elder=kind==1
    seed=variant*3.476+1.93*kind
    jaw=(.93 if female else 1.058 if elder else 1.)+.031*cos(seed)
    separation=.0544+.0029*sin(seed)
    nose_scale=(.88 if female else 1.119 if elder else 1.009)+.057*cos(2.2*seed)
    lip_scale=(1.03 if female else .839 if elder else .964)+.187*sin(seed*.597)
    weight=(.62 if female else 1.15 if elder else .92)+.14*cos(3.8*seed)
    smile=.00293*sin(seed*1.231)+(.00288 if female else -.00082)
    # Sculptor's horizontal sections. Height, half width, projection and nape.
    skull=[
        (-.196,.006,.136,-.126),(-.193,.024,.153,-.088),
        (-.186,.042,.163,-.048),(-.175,.057,.168,-.006),
        (-.148,.084,.162,.065),(-.12,.105,.164,.099),
        (-.091,.119,.161,.129),(-.056,.136,.158,.149),
        (-.034,.141,.155,.156),(-.008,.141,.151,.161),
        (.011,.14,.153,.163),(.034,.141,.162,.166),
        (.065,.144,.161,.167),(.102,.137,.151,.156),
        (.137,.119,.126,.138),(.163,.096,.095,.113),
        (.188,.058,.054,.084),(.199,.023,.013,.046),(.201,.005,-.011,.023)]
    def section(z):
        w,f,b=interpolate(skull,z)
        w=w*(1.+(jaw-1.)*np.exp(-((z+.132)/.058)**2))
        return w,f,b
    def dome(t):return np.exp(-t*t)
    def depth(x,z,c=None,fr=None,nape=None):
        if c is None:
            rx,fr,nape=section(z)
            c=np.sqrt(np.clip(1.-(x/rx)**2,0.,1.))
        # The cheek and orbital tissues keep the profile rounded through the temples.
        side=np.tanh(108*x)
        u=np.abs(x);sx=u-separation
        z=z+.00163*side*dome((z-.01)/.066)*sin(seed)
        d=fr-(fr+nape)*.5*(1.-c)
        cover=np.clip(c*3.8,0.,1.)
        p=.0122*dome((u-.086)/.052)*dome((z+.022)/.096)
        # Recess the sockets and draw the bony arc around each eye.
        brow=.0346+.0058*dome((u-.071)/.031)-.0077*dome((u-.102)/.017)
        p+=(.0117+.0043*weight)*dome((z-brow)/.0141)*dome((u-.052)/.044)
        p+=.0052*weight*dome(u/.0247)*dome((z-.0421)/.0349)
        p-=.0229*dome(sx/.0348)*dome((z-.0043)/.0208)
        p-=.0058*dome((sx-.015)/.0265)*dome((z-.0164)/.0142)
        p+=.0073*dome(sx/.0341)*dome((z+.0158)/.009)
        p-=.0048*weight*dome(sx/.032)*dome((z+.0226-.086*abs(sx))/.00485)
        p+=.0159*dome((u-.078)/.0354)*dome((z+.042)/.0286)
        p-=.0073*weight*dome((u-.091)/.0269)*dome((z+.084)/.0329)
        p-=.0061*dome((u-.123)/.021)*dome((z-.031)/.031)
        # The nose grows directly out of the glabella, with soft wings either
        # side, incised nares and a small overhang at the columella.
        bridge=interpolate([(-.196,0),(-.092,0),(-.078,.0028),(-.073,.021),
                         (-.067,.047),(-.059,.0634),(-.051,.059),
                         (-.031,.049),(-.008,.0381),(.021,.0231),
                         (.045,.0079),(.068,.0003),(.13,0),(.201,0)],z)[0]
        width=.0163+.0061*dome((z+.057)/.016)+.0057*dome((z-.036)/.024)
        nose=x+.00162*sin(seed)*dome((z+.061)/.026)
        p+=nose_scale*bridge*dome(nose/(nose_scale*width))
        wing=np.abs(nose)-.0225*nose_scale
        p+=.0314*nose_scale*dome(wing/.0114)*dome((z+.0607)/.0141)
        p-=.0207*dome((wing+.0033)/.0071)*dome((z+.0663-.398*wing)/.0048)
        p-=.0063*dome((wing-.0118)/.0048)*dome((z+.0597)/.0131)
        # A gentle fold from the side of each nostril toward the lip.
        fold=u-.0314+.492*(z+.064)
        p-=.0038*weight*dome(fold/.0062)*dome((z+.086)/.031)
        p+=.0051*dome((fold-.014)/.016)*dome((z+.073)/.028)
        p+=.0071*dome(u/.0566)*dome((z+.102)/.0267)
        p+=.0031*dome((u-.008)/.0048)*dome((z+.086)/.0112)
        p-=.0021*dome(x/.0046)*dome((z+.087)/.0091)
        # Resting lips. The very narrow dip at the seam casts its own shadow.
        width=.0475+.0042*cos(seed)
        a=u/width
        taper=np.clip(1.-a**2.21,0.,1.)**.81
        line=-.1083+.00192*dome((a-.34)/.231)+smile*np.minimum(a,1.)**2+.0008*side
        l=z-line
        p+=.01291*lip_scale*taper*dome((l-.0052-.0015*dome((a-.23)/.17))/.0067)
        p+=.01219*lip_scale*taper*dome((l+.00721)/.0077)
        p-=.0046*taper*dome(l/.00146)
        p-=.0065*dome((a-.956)/.123)*dome(l/.0054)
        p-=.0072*dome((l+.021)/.0079)*dome(u/.029)
        p+=.0107*jaw*dome((z+.1592)/.0221)*dome(u/.0425)
        p-=.00258*weight*dome(x/.0076)*dome((z+.164)/.0138)
        if elder:
            for i in range(3):
                w=.066+.0116*i-.0062*dome((x-.022)/.048)+.00113*np.sin(161*x+i*.714)
                p-=.00172*dome((z-w)/.00262)*dome(x/.089)
        return d+p*cover
    # Allocate more vertices where two millimetres make a visible difference.
    angles=np.r_[np.linspace(-pi,-1.301,21,endpoint=False),np.linspace(-1.301,1.301,132,endpoint=False),np.linspace(1.301,pi,21,endpoint=False)][None,:]
    z=np.r_[np.linspace(-.196,-.137,16,endpoint=False),
            np.linspace(-.137,-.043,59,endpoint=False),
            np.linspace(-.043,.05,47,endpoint=False),np.linspace(.05,.201,24)][:,None]
    rx,f,b=section(z)
    x=rx*np.sin(angles)
    d=depth(x,z,np.cos(angles),f,b)
    rings=np.stack((x,-d,z*np.ones_like(x)),axis=-1).tolist()
    g.patch(rings,M,True,True,True)
    # A lenticular marble eye under a cut upper lid. The socket and rim turn
    # into the cheek without a free-standing globe or painted iris.
    for sign in (-1,1):
        a=np.linspace(0,1,39)
        q=(a*2-1)
        o=np.sin(pi*a)**.806
        side=.0308+.0016*cos(seed+1)
        px=sign*(separation+q*side)
        cz=.0033+.00293*q+.00086*sign*sin(seed)
        hi=cz+(.0137 if not elder else .01181)*o
        lo=cz-(.00821 if not elder else .00768)*o
        edge=.1456-.0214*a*a+.0114*o
        yy=.1458-.0191*a*a+.0108*o
        lens=[]
        for v in np.linspace(0,1,12):
            level=lo+(hi-lo)*v
            proj=yy+(.0015+.00396*o)*sin(v*pi)
            if variant not in (0,1,7):
                radial=np.sqrt((px-sign*separation)**2+(level-.002)**2)
                proj-=.0028*dome((radial-.0101)/.00142)+.00315*dome(radial/.0041)
            lens.append(np.stack((px,-proj,level),axis=1).tolist())
        g.patch(lens,M,sm=True,inv=sign<0)
        for upper in (True,False):
            direction=1 if upper else -1
            base=hi if upper else lo
            layers=[(.0,.00146),(.0023,.00376),(.0046,.00303),(.0061,.00018),(.0078,-.0036),(.013,-.0093),(.0193,-.0111)] if upper else [(.0,.0007),(.0023,.00163),(.0049,.00028),(.0095,-.00126),(.0153,-.004)]
            rings=[]
            for dz,offset in layers:
                zz=base+direction*dz*(.27+.73*o)
                xx=px+sign*q*dz*.607
                stop=depth(xx,zz)
                pr=edge+offset+.0019
                mixin=np.clip((dz-.003)/.011,0.,1.)
                project=pr*(1-mixin)+(stop-.004)*mixin
                rings.append(np.stack((xx,-project,zz),axis=1).tolist())
            g.patch(rings,M,sm=True,inv=sign*direction<0)
        # Model the folded helix and the recessed bowl behind the tragus.
        rings=[]
        for scale,reach in [(1.012,.1331),(.957,.151),(.864,.162),(.769,.163),(.674,.154),(.507,.15),(.206,.146),(.032,.145)]:
            row=[]
            for t in np.linspace(0,tau,28,endpoint=False):
                h=cos(t)*scale
                w=sin(t)*scale*(1+.242*cos(t))
                y=-.007+.0319*w+.0167*h
                z=-.009+.0435*h
                pos=reach+.0081*w+.0094*h-.0032-.0148*(max(0.,-h)**1.39)
                row.append((sign*pos,y,z))
            rings.append(row)
        g.patch(rings,M,True,True,True,sign>0)
        g.ball(.138*sign,-.024,-.015,.009,.0093,.012,M,10,7)
        g.wire([((.149+.007*sin(t)+.0074*cos(t))*sign,-.011+.015*sin(t)+.0095*cos(t),-.009+.024*cos(t)) for t in np.linspace(.07,3.911,17)],.00396,M,7,True)

def locks(g,kind,variant):
    # The marble has connected waves carved into its surface. Each flute
    # follows the direction in which the lock was combed over the temples.
    phase=variant*3.767+.394*kind
    def point(a,v):
        brim=-.504+.527*np.cos(a)+.11*np.cos(2*a)+(.037,.135,.211,.148)[kind]
        brim+=.0447*np.cos(5*a+phase)+.022*np.sin(11*a-phase)+.0287*np.cos(4*a+1)
        if kind in (0,1):
            brim+=.051*np.sin(1.295+phase)*np.cos(a)
        else:
            brim+=.0913*np.exp(-((np.cos(a)-1)/.037)**2)
        brim+=.361*np.exp(-((np.cos(a)-.122)/.326)**2)
        b=brim+(1.5673-brim)*v
        # The parting and the size of the broad curls change with each face.
        swing=(.206,.195,.122,.163)[kind]*np.sin((1-v)*pi*2.174+.634+phase*.21)*(.68+.32*np.cos(a*4.))
        swing+=.13*np.cos(a*2.0+phase+7.13*v)*np.sin(pi*v)
        part=(.25 if kind==1 else -.34 if kind==0 else .19)*v
        t=a+swing+part+.0451*np.sin(a*4+phase)
        w=(16,25,24,17)[kind]*a+phase+.713*np.sin(6*a+4.4*v)+.427*np.sin(7*a-3.52*v+.55*phase)
        groove=(1-.87*np.exp(-1.73*(np.sin(w*.5)/.429)**2))
        edge=groove+.115*np.cos(w*3+.4)+.158*np.sin(3*t+phase+6.32*v)
        scale=(1-v)**.613
        feather=np.minimum(1,v*19.763)**.634
        extra=(.021,.017,.013,.019)[kind]*scale*edge
        offset=extra+.0046*np.sin(w*2.0+phase+3.9*v)*scale+.00379*np.cos(t*9.0+phase)*scale**1.85
        border=.973+.053*feather-.061*np.exp(-(v/.008)**2)
        rx=(.15+offset)*border
        ry=(.181+offset)*border
        return (rx*np.sin(t)*np.cos(b),.0123-ry*np.cos(t)*np.cos(b),.0482+(.163+offset)*np.sin(b))
    a=np.linspace(0,tau,217,endpoint=False)[None,:]
    z=np.r_[0,.008,.021,.036,.048,np.linspace(.058,.999,34)][:,None]
    p=point(a,z)
    g.patch(np.stack(p,axis=-1).tolist(),M,True,True,True)
    if kind in (0,1,3):
        # Locks sweep across the forehead then curl into the hairline.
        # Carve a second groove asynchronously toward the upper end.
        n=(11,15,12,13)[kind]
        rng=random.Random(582+variant*187)
        for j in range(n):
            phi=(j-(n-1)*.5)*2.517/(n-1)+rng.uniform(-.041,.039)
            lean=(1 if j/n>.506 else -1) if kind==3 else (1 if variant%2 else -1)
            size=rng.uniform(.72,1.086)
            shift=rng.uniform(-.17,.26)
            rise=rng.uniform(.26,.497)
            for k in (0,1):
                path=[]
                for i in range(24):
                    v=i/23
                    t=phi+lean*size*(.129*sin(pi*v*1.72+shift)+.051*cos(pi*v))
                    height=rise*(1-v)+.027*v
                    p=V(point(t+.059*k,height))
                    outward=V((sin(t),-cos(t),.039)).normalized()
                    p+=outward*(.0091*sin(pi*v)**.543-.0093+.006*k)
                    p+=Z*(-v**3*.018+.009*v**11)
                    path.append(p)
                radius=size*((.0147 if kind!=1 else .0104) if not k else .0051)
                g.wire(path,lambda i:radius*(.111+sin(pi*i/23)**.431),M,7,True)
    if kind>=2:
        # A low coiled knot with tresses winding in and out of a simple band.
        g.ball(0,.162,.042,.098,.084,.085,M,21,14)
        for j in range(11):
            a=tau*j/11
            path=[(.101*cos(a+t*.714)*sin(t),.163+.089*cos(t),.041+.089*sin(a+t*.714)*sin(t)) for t in np.linspace(.199,2.411,18)]
            g.wire(path,.013,M,8)
        g.wire([(.157*sin(t),.013-.181*cos(t),.098+.047*cos(t)) for t in np.linspace(0,tau,53)],.009,'Gilt',8)
    if kind==1:beard(g,variant)
def beard(g,variant):
    # A scalloped beard, tapering to the jaw, with the lips left visible.
    a=np.linspace(-1.551,1.551,149)[None,:]
    v=np.linspace(0.,1.,44)[:,None]
    jaw=np.abs(np.sin(a))**1.816
    top=-.116+.089*jaw-.014*np.exp(-(a/.452)**2)
    bottom=-.226+.111*jaw
    z=top+(bottom-top)*v
    wave=a*31+variant+2.01*np.sin(6.676*v+np.sin(5.1*a))
    layer=.0046*np.sin(wave)+.0027*np.cos(2*wave+.47)
    depth=(.038+.0033*np.cos(11*a)+layer)*np.sin(v*pi)**.579
    x=(.122-.037*v+.008*np.sin(v*pi)+depth*.567)*np.sin(a)
    y=-.0031-(.16-.083*v**5+depth)*np.cos(a)
    z=z+.0023*np.cos(wave)+.0013*np.cos(wave*.37)
    g.patch(np.stack((x,y,z),axis=-1).tolist(),M,False,False,True,True)
    for sg in (-1,1):
        for j in range(8):
            points=[]
            for i in range(22):
                t=i/21
                x=.0003+.0589*t
                z=-.079-.00264*j-.0061*t-.0247*t**3+.0013*cos(t*6+j*.193)
                y=-.178+.0191*t**2-.00645*sin(pi*t)-.0038*sin(j*pi/7)
                points.append((x*sg,y,z))
            g.wire(points,lambda j:.00413-.0018*(j/21)**2,M,7,True)
