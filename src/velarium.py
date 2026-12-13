"""Hand lofted awnings, trusses, edge tapes, standards and their wind animation."""
from romans import *
SAILS='12   Velarium'
CORDS='13   Spars and cordage'
FLAGS='14   Insignia'
def ropes(g,a,b,r=.04,sag=.3,n=6,m='Rigging'):
    g.wire([a+(b-a)*t-Z*(sag*4*t*(1-t)) for t in (j/n for j in range(n+1))],r,m,5)
def canopy():
    log('Setting the sails')
    random.seed(458)
    n=40
    from tackle import Lacing
    from selvedges import Needles
    fittings=Lacing()
    tailor=Needles()
    harness=G();fabric=G()
    fs=[];qs=[]
    def outer(a):return offset(a,52.866,-.36)
    def inner(a):return offset(a,46.84,-53.05)
    for i in range(n):
        a,b=bays[i*2],bays[i*2+2]
        p0,p1=outer(a),outer(b)
        q0,q1=inner(a),inner(b)
        # narrow radial ropes and a continuous twin centre ring
        delta=.368
        for d in [0,-delta]:
            harness.beam(q0+Z*d,q1+Z*d,.085,'Rope',7)
        harness.beam(q0-Z*.595,q0+Z*.391,.124,'Oak',8)
        harness.beam(p0-Z*.94,p0+Z*.36,.149,'Oak',9)
        harness.beam(p0,p1,.124,'Oak',9)
        for t in (.18,.5,.82):
            harness.beam(q0+(q1-q0)*t+Z*.095,q0+(q1-q0)*t-Z*.49,.037,'Rope',6)
        for t in (.083,.251,.416,.584,.749,.917):
            p=offset(mix(a,b,t),54.15,.765)
            ropes(harness,p,mix(p0,p1,t),.048,.05,2,'Rope')
            ropes(harness,p,mix(p0,p1,0 if t<.5 else 1),.027,.073,3)
            if t==.083 or t==.917:
                ropes(harness,p,mix(q0,q1,0 if t<.5 else 1),.036,.912,9,'Rope')
        ropes(harness,p0,q0,.078,2.42,19)
        ropes(harness,p0-Z*.141,q0-Z*.163,.039,2.42,19)
        for t in [.35,.58,.766,.96]:
            harness.beam(mix(p0,q0,t)+Z*(1.001*.35-2.42*4*t*(1-t)),mix(p0,q0,t)-Z*(.294+2.42*4*t*(1-t)),.081,'Copper',7)
        # Retracted along the sunlit bank to leave an ellipse of light on the sand
        length=1.0
        if i in (25,34):length=.814
        if i in (24,35):length=.956
        if 26<=i<=33:length=.446 if i in (26,33) else (.274 if i%2 else .254)
        if i in (6,13):length=.79
        if 7<=i<=12:length=.65 if i not in (7,12) else .71
        mat='Sail'+str(choice([0,0,1,2]))
        def point(u,v):
            t=v*length
            mid=sin(pi*u)
            base=mix(mix(p0,p1,u),mix(q0,q1,u),t)
            eased=mid*(1-.65*t)
            droop=(2.42*4*t*(1-t)+(1.254+1.317*sin(pi*t))*eased+.35*mid*sin(11*u+3*t+i))
            droop+=mid*(1-.71*t)*(.213*sin(i*7.921+3*t)+.126*cos(i*3.93+2*t))
            crease=(.132*sin(9*t+u*41+i)+.046*sin(8*t-u*78)+.13*sin(38*t+u*5+i))*mid
            crease+=mid*(.055*sin(48*v+u*25+i*1.791)+.036*cos(63*v-21*u))
            if length<.52:crease+=.24*sin(92*v+4*u)*mid
            wave=.24*mid*(.42+.58*v)
            phase=base.x*.16+base.y*.23+sin(u*pi*4)*.36
            return base-Z*(droop+.024-crease),wave*sin(phase),wave*cos(phase)
        # Reinforced parallel ivory gores outlined by red piping
        us=[.003,.009,.018,.028,.041,.046]+[j/36 for j in range(2,35)]+[.954,.959,.972,.982,.991,.997]
        vs=[0,.006,.017]+[j/38 for j in range(1,38)]+[.983,.989,.997,1]
        rows=[]
        for v in vs:
            row=[]
            for u in us:
                p,f,q=point(u,v)
                row.append(p)
                fs.append((0,0,f));qs.append((0,0,q))
            rows.append(row)
        def select(x,y):
            if y in (0,42,40):return 'Selvedge'
            if y==41:return 'Wine' if i%5==1 else 'Saffron'
            if x in (0,43):return 'Selvedge'
            if x in (1,42,4,39):return 'Crimson' if i%2==1 else 'Selvedge'
            if x in (2,3,40,41) and i%5==1:return 'Crimson'
            if x in (8,14,20,23,29,35):return 'Sail3'
            return mat
        fabric.patch(rows,select,sm=True)
        amount=len(us)*len(vs)
        tailor.sew(i,rows,fs[-amount:],qs[-amount:],length)
        for u in [.015,.985]:
            ropes(harness,mix(p0,p1,u),mix(q0,q1,u),.034,2.415,17,'Rope')
        fittings.join(i,CORDS,us,rows[-1],fs[-len(us):],qs[-len(us):],p0,p1,q0,q1,length)
    harness.obj('240 mast lines and the tension ring',CORDS)
    ob=fabric.obj('Forty sectors • sewn linen',SAILS)
    crowd_keys(ob,[fs,qs],116,0,'Sirocco')
    fittings.finish(CORDS)
    tailor.finish(SAILS)
def sunburst(g,x,y,z,r,m):
    g.beam((x,y+.018,z),(x,y-.025,z),r*.39,m,20)
    for j in range(16):
        a=j*tau/16
        g.poly([(x+cos(t)*rr*r,y,z+sin(t)*rr*r) for t,rr in [(a-.164,.365),(a,1 if j%2==0 else .771),(a+.164,.365)]],m)
def vexillum(w,h,pattern,seed,name='Vexillum'):
    # Template lives upright with the suspension edge at z=0. Applique, tassels and hem follow the same deformation.
    rr=random.Random(seed)
    g=G();gold='Embroidery';red='Wine' if pattern==1 else 'Crimson'
    us=[0,.013,.024,.044,.058]+[j/26 for j in range(2,25)]+[.942,.956,.976,.987,1]
    vs=[0,.021,.029]+[j/41 for j in range(2,40)]+[.975,.982,.993,1]
    def mat(i,j):
        if i in [1,3,len(us)-3,len(us)-5] or j in [1,len(vs)-4,len(vs)-2]:return gold
        if i in [0,len(us)-2]:return 'Wine'
        return red
    g.patch([[((u-.5)*w,0,-h*v) for u in us] for v in vs],mat,sm=True,inv=True)
    hh=-w*.671
    laurel(g,0,-.013*w,hh,w*.322,gold)
    script(g,'SPQR',0,-.021*w,hh-.04*w,w*.114,gold)
    sunburst(g,0,-.014*w,hh+w*.197,.09*w,gold)
    if h>w*2.15:
        for i in range(2):sunburst(g,0,-.014*w,-h*.846+i*w*.297,w*.074,gold)
    for k in range(31):
        a=w*((k+.5)/31-.5)
        g.beam((a,0,-h),(a,0,-h-w*.063),w*.009,gold,5,w*.006)
    pos=np.asarray(g.v,dtype='f')
    u=pos[:,0]/w+.5;v=-pos[:,2]/h
    ph=seed*1.162
    pos[:,1]+=w*(-.01-v*.12+(.025+.031*v)*np.sin(u*19+.56*np.sin(v*9+ph))+.02*np.sin(u*36+v*5+ph)+.041*v*np.sin(v*9+ph))
    pos[:,0]+=.058*w*v*np.sin(8*v+ph)
    pos[:,2]+=.092*w*np.sin(u*pi)*v
    g.v=pos.tolist()
    ob=g.obj(name,FLAGS);offsets=[]
    for a in [0,pi/2]:
        dz=np.zeros_like(pos)
        dz[:,0]=w*.039*v*np.sin(v*6+a+ph)
        dz[:,1]=w*v*(.051*np.sin(9*v+u*6+a+ph)+.05*np.cos(v*5+a+ph))
        dz[:,2]=w*.043*v*v*np.cos(8*v+u*6+a+ph)
        offsets.append(dz)
    crowd_keys(ob,offsets,rr.randrange(59,95),ph,'Wind')
    return ob
def rod(g,x,y,z,w):
    g.beam((x-w*.568,y,z),(x+w*.568,y,z),w*.018,'Bronze',10)
    for side in (-1,1):
        g.ball(x+w*.574*side,y,z,w*.031,w*.031,w*.031,'Gold',8,5)
        g.beam((x+w*.44*side,y,z),(x+w*.44*side,y+1.28,z+.034),.065,'Copper',8)
def standards():
    mount=G()
    for j in [2,8,11,17,22,28,31,37,42,48,51,57,62,68,71,77]:
        a=(bays[j+1]+bays[j])*.5
        p=offset(a,34.091,.976)
        if j in (8,11,28,31,48,51,68,71):
            p=offset(a,23.094,1.036)
        yaw=tangent(a)
        idx=len(mount.v)
        rod(mount,0,0,0,3.396)
        mount.transform(idx,p,yaw)
        ob=embroidered(3.496,8.825,j%2,j)
        ob.location=p;ob.rotation_euler[2]=yaw
    mount.obj('Outside standards • mountings',FLAGS)
    mount=G()
    for j,a in enumerate(sectorlist(36.55,20)[:-1]):
        p,yaw=inpose(a,35.81,39.85)
        idx=len(mount.v);rod(mount,0,0,0,1.818);mount.transform(idx,p,yaw)
        ob=vexillum(1.818,5.276,j%2,j+79,'Portico hanging')
        ob.location=p;ob.rotation_euler[2]=yaw
    mount.obj('Inside standards • mountings',FLAGS)
def embroidered(w,h,pattern,seed,name='Imperial gonfalon'):
    g=G();nn,mm=(84,126) if name=='Imperial gonfalon' else (48,63)
    rows=[];uv=[]
    for j in range(mm+1):
        row=[]
        v=j/mm
        for i in range(nn+1):
            u=i/nn
            row.append(((u-.5)*w,0,-h*v))
            uv.append((u,1-v))
        rows.append(row)
    g.patch(rows,'Aurum on silk',sm=True,inv=True)
    ph=seed*1.436
    xyz=np.asarray(g.v,dtype='f')
    u=xyz[:,0]/w+.5;v=-xyz[:,2]/h
    r=np.minimum(1,v*6)
    xyz[:,1]+=w*(-.027-.12*v+.012*np.sin(55*u+3*v)+(.013+v*.039)*np.sin(17*u+.477*np.sin(9*v+ph))+.02*r*np.sin(32*u-3*v+ph)+v*.057*np.sin(v*8+ph))
    xyz[:,0]+=.086*w*v*np.sin(9*v+ph)
    xyz[:,2]+=.047*w*np.sin(u*pi)*v
    g.v=xyz.tolist()
    ob=g.obj(name,FLAGS)
    me=ob.data
    tex=me.uv_layers.new(name='Sewn fields')
    coords=np.array(uv,dtype='f')
    tex.data.foreach_set('uv',coords[np.asarray(g.f).ravel()].ravel())
    keys=[]
    for a in [0,pi/2]:
        dz=np.zeros_like(xyz)
        dz[:,0]=w*.092*v*np.sin(v*7+a+ph)
        dz[:,1]=w*(v*(.082*np.sin(11*v+u*5+a+ph)+.107*np.cos(v*5+a+ph))+.018*r*np.sin(34*u+5*v+a+ph))
        dz[:,2]=w*(.059*v*v*np.cos(8*v+u*6+a+ph)+.009*r*np.sin(u*11+6*v+a))
        keys.append(dz)
    crowd_keys(ob,keys,78+12*sin(ph),ph,'Wind')
    return ob
