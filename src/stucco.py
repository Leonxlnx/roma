"""Colored relief panels, painted vault and suspended motes for the gallery."""
from cavea import *

def leaf(g,start,end,side,m,depth=.009):
    a=V(start);b=V(end);v=(b-a).normalized()
    w=V((v.z,0,-v.x))*side
    q=a.lerp(b,.418)
    p=q-Y*depth
    r=a.lerp(b,.708)
    g.poly([a,q+w,p],m);g.poly([q+w,r+w*.69,b,p],m)
    g.poly([a,p,q-w],m);g.poly([p,b,r-w*.69,q-w],m)

def blossom(g,x,y,z,r,m,k=8):
    for i in range(k):
        a=tau*i/k
        p=V((x,y,z))
        t=V((cos(a),0,sin(a)))*r
        leaf(g,p+t*.13,p+t,r*(.169 if k>=9 else .215),m,r*.13)
    g.ball(x,y-.004,z,r*.206,r*.151,r*.206,'Gilt',8,4)

def curl(g,a,b,c,u,sg,m='Siena',r=.006):
    pts=[];h=sg
    for i in range(32):
        angle=i/31*7.921+u
        v=c*(1-.921*i/31)
        pts.append((a+h*cos(angle)*v,-.018,b+sin(angle)*v))
    g.wire(pts,lambda j:r*(1.16-.62*j/31),m,5)
    for i in (0,3,7,10):
        p=V(pts[i]);q=V(pts[i+3]);d=(q-p).normalized()
        n=V((d.z,0,-d.x))*sg
        leaf(g,p,p+d*c*.47+n*c*.192,c*.115,m,c*.064)
    g.ball(*pts[-1],.008,.006,.008,'Gilt',7,4)

def scroll_panel(kind=0):
    # Positive x across the panel, negative y out from the wall
    g=G()
    for w,h,r,m in [(1.31,.683,.016,'Siena'),(1.273,.646,.006,'Gilt'),(1.214,.597,.009,'Plinth'),(1.185,.565,.004,'Gilt')]:
        for sg in (-1,1):
            g.box(0,-.004,sg*h*.5,w,.014,r,m)
            g.box(sg*w*.5,-.004,0,r,.014,h,m)
    for sg in (-1,1):
        for j in range(25):
            g.ball((j-12)*.049,-.008,sg*.311,.005,.0046,.005,'Siena',6,3)
        for j in range(11):g.ball(sg*.62,-.008,(j-5)*.05,.005,.0046,.005,'Siena',6,3)
        for s2 in (-1,1):blossom(g,sg*.535,-.018,s2*.221,.046,'Plinth',6)
        g.wire([(sg*.493,-.01,-.222),(sg*.534,-.013,-.179),(sg*.544,-.012,0),(sg*.534,-.013,.179),(sg*.493,-.01,.22)],.005,'Siena',6)
        # curling vines and alternating leaves
        curl(g,.354*sg,.032,.144,-pi*.87,sg,'Siena' if kind else 'Cornice')
        curl(g,.254*sg,-.102,.126,pi*.26,sg,'Gilt')
        g.wire([(sg*x,-.018,z) for x,z in [(.032,-.164),(.109,-.096),(.214,-.036),(.289,.017),(.413,-.01),(.49,-.13)]],.008,'Siena',6)
        for i in range(6):
            a=.21+i*.425
            x=.134+sin(a)*.101;z=.215-.091*cos(a)
            leaf(g,(.089*sg,-.011,.012),(x*sg,-.015,z*.78),.018,'Siena' if i%2 else 'Plinth',.007)
        for i in range(4):
            leaf(g,(sg*(.326+.04*i),-.015,-.143-i*.016),(sg*(.384+.048*i),-.015,-.217),.019,'Plinth',.008)
        blossom(g,sg*.408,-.016,-.097,.046,'Gilt',6)
    if kind:
        # A small central urn with handles, a stem of leaves and a rounded foot
        for sign in (-1,1):
            g.wire([(sign*x,-.028,z) for x,z in [(.053,-.105),(.109,-.061),(.13,-.003),(.11,.027),(.077,.021),(.069,-.009)]],.012,'Gilt',6)
        g.lathe(0,.001,0,[(-.191,.094),(-.176,.094),(-.16,.048),(-.135,.035),(-.109,.064),(-.049,.091),(-.009,.078),(.011,.082),(.024,.082)],'Cornice',24)
        for i in range(7):
            a=-pi/2+(i-3)*.361
            g.wire([(cos(a)*r,-.002+sin(a)*r,h) for h,r in [(-.111,.069),(-.052,.094),(-.016,.083)]],.004,'Siena',5)
        for i in range(7):
            a=(i-3)*.236
            x=.127*sin(a);z=.23*cos(a)
            leaf(g,(0,-.018,.032),(x,-.021,z),.014,'Gilt' if i%2 else 'Cornice')
    else:
        g.beam((0,-.002,0),(0,-.018,0),.142,'Indigo',36)
        for r,m in [(.193,'Gilt'),(.15,'Plinth')]:
            g.wire([(r*cos(i*tau/32),-.027,r*sin(i*tau/32)) for i in range(33)],.005,m,6)
        laurel(g,0,-.031,0,.177,'Siena',0)
        blossom(g,0,-.026,0,.136,'Cornice',12)
        blossom(g,0,-.039,0,.076,'Gilt',8)
    return g

def low_panel():
    g=G()
    for sign in (-1,1):
        g.box(0,-.005,sign*.213,1.343,.012,.014,'Siena')
        g.box(sign*.666,-.004,0,.013,.012,.431,'Plinth')
        g.box(sign*.638,-.007,0,.011,.012,.39,'Siena')
        g.box(0,-.005,sign*.191,1.277,.012,.009,'Plinth')
    for j in range(4):
        x=(j-1.5)*.301
        g.poly([(x-.148,-.004,0),(x,-.004,-.18),(x+.148,-.004,0),(x,-.004,.18)],'Green marble')
        g.wire([(x-.148,-.008,0),(x,-.008,-.18),(x+.148,-.008,0),(x,-.008,.18),(x-.148,-.008,0)],.008,'Siena',5)
        g.beam((x,-.007,0),(x,-.013,0),.087,'Porphyry',24)
        blossom(g,x,-.016,0,.072,'Siena',8)
    return g

def painted_bay():
    g=G()
    for sg in (-1,1):
        k=sg*1.162
        g.box(k,.845,1.021,.021,.057,1.826,'Plinth')
        for q in (-1,1):g.box(k,.845+.043*q,1.03,.024,.01,1.801,'Siena')
        g.box(sg*1.198,.845,1.827,.231,.242,.051,'Cornice',.008)
        g.box(sg*1.209,.845,1.768,.202,.215,.062,'Siena',.007)
        g.box(sg*1.232,.845,.189,.226,.237,.066,'Siena',.008)
        for n in range(11):
            a=sg*1.245; b=-.71+n*.144
            g.ball(a,b,1.894,.026,.031,.034,'Plinth',7,4)
        g.box(sg*1.237,.036,1.855,.05,1.521,.01,'Siena')
    for i in range(14):
        a=pi*(i+.5)/14
        for shift in (-.078,.078):
            b=a+shift
            g.wire([(1.248*cos(b),y,1.943+1.248*sin(b)) for y in (-.567,.588)],.008,'Siena',6)
        for q in (-1,1):
            g.wire([(1.248*cos(b),.012+q*.572,1.943+1.248*sin(b)) for b in [a-.084,a,a+.084]],.008,'Siena',6)
        # Lozenge and rosette on the soffit of each recessed strip
        u=V((0,1,0));v=V((-sin(a),0,cos(a)));n=V((cos(a),0,sin(a)))
        p=V((0,.012,1.943))+n*1.243
        g.poly([p-u*.481,p-v*.087,p+u*.481,p+v*.087],'Porphyry' if i%2 else 'Green marble')
        g.wire([p-u*.481,p-v*.087,p+u*.481,p+v*.087,p-u*.481],.007,'Siena',6)
        for j in range(8):
            b=j*pi/4
            d=u*cos(b)+v*sin(b);e=u*sin(b)-v*cos(b)
            g.poly([p-n*.014,p+d*.046+e*.017-n*.01,p+d*.078-n*.011,p+d*.046-e*.017-n*.01],'Plinth')
        g.ball(*(p-n*.016),.021,.022,.021,'Gilt',8,4)
    for y in (.774,.91):
        ring(g,0,y,1.943,1.184,.041,.018,'Siena',40)
    ring(g,0,.824,1.943,1.194,.024,.046,'Porphyry',40)
    for j in range(45):
        a=(j+.5)*pi/45
        g.ball(1.191*cos(a),.847,1.943+1.191*sin(a),.018,.017,.018,'Gilt',6,4)
    return g

def embellish():
    pos,yaw=inpose(pi,26.25,18.22)
    reliefs=[scroll_panel(i).mesh('Acanthus and urns '+str(i)) for i in range(2)]
    socle=low_panel().mesh('Dado inlays')
    vault=painted_bay().mesh('Polychrome ribs')
    ca,sa=cos(yaw),sin(yaw)
    def world(x,y,z):
        return pos+V((ca*x-sa*y,sa*x+ca*y,z))
    for j in range(9):
        y=1.697+j*1.721
        instance(vault,'Painted coffers',ENTRY,world(0,y,0),yaw)
        for sg in (-1,1):
            p=world(sg*1.255,y,1.402)
            instance(reliefs[j%2],'Vines and palmettes',ENTRY,p,yaw-sg*pi/2)
            instance(socle,'Marble inlay',ENTRY,world(sg*1.296,y,.566),yaw-sg*pi/2)
    log('Painted reliefs and inlaid dado fitted')

def mote_light():
    from flight import solve
    rng=random.Random(4377)
    a='Against the light'
    colors=[(.57,.395,.224,1),(.296,.21,.115,1),(.992,.696,.364,1)]
    for i,c in enumerate(colors):
        mat=bpy.data.materials.new(a+' '+str(i));materials[mat.name]=mat
        mat.use_nodes=True
        mat.diffuse_color=c
        t=mat.node_tree
        src=t.nodes.new('ShaderNodeEmission')
        src.inputs[0].default_value=c
        src.inputs['Strength'].default_value=1.061
        mat.cycles.emission_sampling='NONE'
        t.links.new(src.outputs[0],t.nodes['Material Output'].inputs[0])
    elements=[]
    g=G()
    for i in range(145):
        loc=V((rng.uniform(-74.7,-67.23),rng.uniform(-1.154,1.154),rng.uniform(18.52,20.96)))
        d=V((rng.uniform(-.041,.119),rng.uniform(-.081,.087),rng.uniform(-.091,.033)))
        size=rng.triangular(.0013,.005,.00255)
        start=len(g.v)
        g.ball(0,0,0,size,size*.8,size*.85,a+' '+str(rng.choices([0,1,2],weights=[4,5,1])[0]),5,3)
        elements.append((loc,d,start,len(g.v),rng.random()*tau))
    xyz=np.array(g.v,dtype='f')
    def coords(f):
        eye=solve(f,2 if f<281 else 3)[0]
        near=max(0,min(1,(f-176)/19,(315-f)/19))
        q=xyz.copy()
        for p,v,i,j,ph in elements:
            t=(f-248)/25
            center=p+v*t+V((.072*cos(t+ph),.064*sin(1.472*t+ph),.043*cos(t*1.135+ph)))
            k=min(1.,max(.004,((center-eye).length-.762)/1.44))
            q[i:j]=xyz[i:j]*max(.002,k*near)+np.asarray(center)
        return q
    g.v=coords(176).tolist()
    ob=g.obj('Motes in the light',ENTRY)
    ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=ob.visible_transmission=False
    ob.shape_key_add(name='Rest',from_mix=False)
    for f in range(184,315,8):
        key=ob.shape_key_add(name='Eddy '+str(f),from_mix=False)
        key.data.foreach_set('co',coords(f).ravel())
        for t in (f-8,f,f+8):
            key.value=1.0 if t==f else 0
            key.keyframe_insert('value',frame=t)
    log('Traced the dust in the passage')
