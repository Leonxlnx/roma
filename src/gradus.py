"""Oppian approach. A stairway, two lower terraces and a colonnaded court.
The scale and placement are an interpretation, not a survey of the site.
"""
from latium import *
from pigments import node,setv,material

def promenade():
    rng=random.Random(81624)
    g=G()
    figures=[]
    bank=bpy.data.collections['Actors • avenue']
    # The leading pine stands well back from the stair parapet.
    for tree in layer(TREES).objects:
        x,y,z=tree.location
        if tree.name.startswith('Pinus') and abs(x-7.2)<.15 and abs(y-149)<.15:
            tree.location=(15.146,152.434,terra(15.146,152.434)-.25)
    base=-.765
    deck=1.581
    upper=17.509
    def paving(x0,x1,y0,y1,z,size=1.947):
        nx=max(1,round((x1-x0)/size));ny=max(1,round((y1-y0)/(size*.777)))
        dx=(x1-x0)/nx;dy=(y1-y0)/ny
        g.box((x0+x1)/2,(y0+y1)/2,(z-.084-2.741)*.5,x1-x0,y1-y0,z-.084+2.741,'Tufa')
        for i in range(nx):
            for j in range(ny):
                m=rng.choice(['Road0','Road1','Road1','Road2','Road3'])
                g.box(x0+(i+.5)*dx,y0+(j+.5)*dy,z-.047,dx-.012,dy-.012,.094,m)
        for x in (x0+.182,x1-.182):g.box(x,(y0+y1)/2,z+.006,.311,y1-y0,.023,'Basalt')
        for y in (y0+.182,y1-.182):g.box((x0+x1)/2,y,z+.008,x1-x0-.68,.311,.021,'Basalt')
    def visitors(x,y,z,n,span):
        # Nearby groups occupy only clear areas of each landing.
        a=rng.uniform(0,tau)
        for j in range(n):
            angle=a+j*tau/n
            p=V((x,y,z+.019))+polar(angle,span*rng.uniform(.91,1.08))
            v=rng.uniform(.943,1.042)
            figures.append((p,(0,0,angle-pi*.5+rng.uniform(-.255,.255)),(v,v,v),rng.randint(0,len(bank.objects)-1)))
    def flight(x,y,z,width,count,length,height):
        step=length/count;rise=height/count
        for j in range(count):
            front=y+j*step;top=z+(j+1)*rise
            g.box(x,front+step*.5,(top-2.839)*.5,width,step+.003,top+2.839,'Plinth' if j%7==5 else 'Lime3')
            g.box(x,front+.096,top-.036,width+.011,.247,.067,'Cornice')
        for sign in (-1,1):
            # Solid inclined balustrade with a pale projecting cap
            t=x+sign*(width/2-.186)
            start=len(g.v)
            g.prism([(0,-2.62-z),(length,-2.62-z),(length,height+.629),(0,.629)],-.274,.274,'Tufa')
            g.prism([(0,.628),(length,height+.628),(length,height+.764),(0,.764)],-.339,.339,'Marble')
            g.prism([(0,.543),(length,height+.543),(length,height+.606),(0,.606)],-.303,.303,'Siena')
            g.transform(start,(t,y,z),pi/2)
            for q in (0,1):
                p=V((t,y+length*q,z+height*q))
                g.box(p.x,p.y,p.z+.46,.837,.827,.921,'Lime1',.018)
                g.box(p.x,p.y,p.z+.964,.916,.926,.127,'Cornice',.023)
                g.lathe(p.x,p.y,p.z,[(1.026,.217),(1.105,.274),(1.188,.192),(1.243,.17),(1.393,.337),(1.444,.354),(1.469,.311)],'Bronze',14)
    def roof(x,y,z,n,step=3.246,yaw=0):
        i0=len(g.v)
        half=(n-1)*step*.5
        w=half+.838
        for side in (-1,1):
            for j in range(n):
                xx=-half+step*j
                column(g,xx,side*1.633,0,5.651,0,.309,'Cornice',False,'Marble')
                for t in range(3):
                    g.box(xx+(t-1)*step/3,side*1.688,6.171,.242,.55,.217,'Siena')
            for h,d,t,m in [(5.792,.724,.273,'Lime1'),(6.104,.794,.306,'Plinth'),(6.341,.928,.143,'Cornice'),(6.497,1.038,.171,'Marble')]:
                g.box(0,side*1.632,h,2*w,d,t,m)
            g.poly([(-w-.127,side*2.311,6.559),(w+.127,side*2.311,6.559),(w+.127,0,7.413),(-w-.127,0,7.413)],'Tile3')
            count=int(w*6)
            for j in range(count+1):
                xx=(w+.123)*(2*j/count-1)
                g.beam((xx,side*2.309,6.581),(xx,0,7.445),.058,rng.choice(['Tile4','Tile4','Tile1','Tile2']),6,cap=False)
            pont=len(g.v)
            g.prism([(-2.219,6.452),(2.219,6.452),(0,7.397)],-.193,.193,'Cornice')
            g.transform(pont,(side*(w-.027),0,0),-side*pi/2)
        g.beam((-w-.144,0,7.451),(w+.144,0,7.451),.109,'Tile4',10)
        g.transform(i0,(x,y,z),yaw)
    # The lower flight starts on the level of the market, above the old road.
    flight(0,109.381,base,12.418,14,6.832,deck-base)
    flight(16.652,110.597,base,8.448,14,5.616,deck-base)
    paving(-6.43,26.633,116.213,125.546,deck)
    paving(6.411,26.633,125.546,130.417,deck)
    roof(24.074,123.314,deck,5,3.012,pi/2)
    for x,y,n in [(-3.9,122.4,3),(-1.9,118.11,4),(2.85,121.6,4),(7.73,123.8,3),(10.2,119.123,3),(14.6,117.7,4),(20.789,123.337,2),(18.694,128.565,3),(9.341,128.044,5)]:
        visitors(x,y,deck,n,.898)
    land=(180.618-125.546-5*7.632)/5
    dh=(upper-deck)/5
    # Five successive runs with figures on the landings
    stat=[bpy.data.meshes['Robed marble '+str(j)] for j in range(4)]
    for j in range(5):
        y=125.546+(7.632+land)*j
        z=deck+j*dh
        flight(0,y,z,11.774,18,7.632,dh)
        y+=7.632;z+=dh
        paving(-6.218,6.218,y,y+land,z)
        for sign in (-1,1):
            x=sign*5.629
            g.box(x,y+land/2,z+.583,1.226,1.242,1.166,'Plinth',.032)
            g.box(x,y+land/2,z+1.231,1.34,1.33,.158,'Marble',.018)
            g.box(x,y+land/2,z+.091,1.392,1.41,.2,'Cornice',.02)
            instance(stat[rng.randrange(4)],'Figures of the stairway',BATHS,(x,y+land/2,z+1.321),-sign*.43,(1.13,)*3)
            visitors(sign*rng.uniform(1.022,3.364),y+.493*land,z,rng.randint(2,4),.79)
    # Eastern terrace, joined to the first high landing and to the side courtyard
    mid=deck+dh
    paving(6.218,48.66,133.178,145.336,mid)
    roof(28.215,141.924,mid,13)
    for i in range(8):
        visitors(9.64+i*5.159,136.505+sin(i)*1.096,mid,rng.randint(2,4),.886)
    # Replace the main face of the retaining wall with a row of shallow arches.
    for i in range(10):
        x=9.027+4.074*i
        g.box(x,133.051,mid-2.62,2.426,.217,2.256,'Porphyry')
        start=len(g.v)
        g.cyl(0,0,0,1.201,.067,'Porphyry',24)
        g.v[start:]=[(x+dx,132.962-dz,mid-1.566+dy) for dx,dy,dz in g.v[start:]]
        ring(g,x,132.818,mid-1.566,1.176,.298,.36,'Lime3',20)
        for sign in (-1,1):g.box(x+sign*1.326,132.932,mid-2.666,.308,.461,2.24,'Lime3')
        g.box(x,132.998,mid-.094,4.075,.628,.209,'Cornice')
        if i%2==0:medallion(g,x,132.902,mid-1.616,.541,True)
    court=g.obj('Oppian steps • 104 principal risers, landings and porticoes',BATHS)
    court['Principal steps']=104
    court['Landings']=6
    scatter('People on the terraces',STREET,bank,figures)
    s['Terraces']=len(figures)
    basin(15.96,123.323,deck)
    log('Oppian approach •',len(figures),'visitors')

def basin(x,y,z):
    g=G()
    g.cyl(x,y,z,3.636,.169,'Plinth',56)
    g.cyl(x,y,z+.154,3.399,.143,'Lime1',56)
    g.cyl(x,y,z+.28,3.139,.249,'Green marble',56)
    for r,h,a,m in [(3.124,.38,.115,'Cornice'),(3.017,.554,.165,'Marble'),(3.173,.582,.029,'Siena')]:
        g.wire([(x+r*cos(t),y+r*sin(t),z+h) for t in np.linspace(0,tau,91)],a,m,8)
    g.lathe(x,y,z,[(.467,.841),(.704,.873),(.798,.909),(.873,.616),(1.014,.367),(1.746,.342),(1.963,.417),(2.018,.812),(2.246,1.162),(2.319,1.254),(2.417,1.247),(2.341,.766),(2.24,.354)],'Marble',32)
    g.lathe(x,y,z,[(2.34,.182),(2.614,.117),(2.811,.223),(2.902,.074)],'Bronze',16)
    g.ball(x,y,z+2.897,.112,.112,.116,'Gilt',12,6)
    for j in range(16):
        t=tau*j/16
        g.ball(x+3.156*cos(t),y+3.156*sin(t),z+.526,.103,.101,.063,'Siena',9,4)
        g.beam((x+.313*cos(t),y+.313*sin(t),z+.839),(x+.311*cos(t),y+.311*sin(t),z+1.876),.047,'Siena',7)
    g.obj('Circular marble basin',BATHS)
    # A rippled surface with two out-of-phase wave keys
    material('Fons • reflected sky','497A74',.192,.183)
    water=bpy.data.materials['Fons • reflected sky']
    t=water.node_tree;bs=t.nodes.get('Principled BSDF')
    bs.inputs['Specular IOR Level'].default_value=.657
    air=node(t,'ShaderNodeGroup',706,213);air.node_tree=bpy.data.node_groups['Aerial perspective']
    setv(t,air.inputs[0],bs.outputs[0]);setv(t,t.nodes['Material Output'].inputs[0],air.outputs[0])
    water.cycles.emission_sampling='NONE'
    g=G()
    rings=[]
    for r in np.linspace(.813,2.965,23):
        rings.append([(r*cos(a),r*sin(a),.542+.0081*sin(17*r+2.4*sin(4*a))) for a in np.linspace(0,tau,73)[:-1]])
    g.patch(rings,water.name,True,False,True,True)
    for j in range(8):
        t=tau*j/8
        g.wire([((1.22+.58*q)*cos(t),(1.22+.58*q)*sin(t),2.398-1.913*q*q) for q in np.linspace(0,1,13)],.027,water.name,6)
    ob=g.obj('Ripples at the fountain',BATHS,(x,y,z))
    p=np.asarray(g.v,dtype='f')
    waves=[]
    for a in (0,pi/2):
        dz=np.zeros_like(p)
        dz[:23*72,2]=.013*np.sin(21*np.linalg.norm(p[:23*72,:2],axis=1)+a)
        waves.append(dz)
    crowd_keys(ob,waves,36,.104,'Concentric ripples')
