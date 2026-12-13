"""Street elevations and roofs for the settled lots, in metres.

The parcel, radial clearance and surveyed pan count come from latium and
siting. The lost timber, paint, plantings, shutters and cloth are invented.
Matched by hand to photographs of the streets at Ostia and Pompeii.
"""
from math import sin,cos,pi,tau,sqrt,hypot
from random import Random
from stone import G,materials,log,s,bpy
from pigments import material,node,setv,rgbmix,color
from precinct import roof_tiles

# Dry plaster, red earth, lime mortar, grayed oak, yellow ochre.
WASH=('Limewash • pearl','Limewash • honey','Limewash • rose',
      'Limewash • sand','Limewash • chalk','Limewash • iron oxide')
BRICK='Fired brick • narrow Roman course'
BEAM='Eaves • sunbleached oak'
PAINT='Shutter • mallard blue'
ROSE='Shutter • madder'
LIME='Lime trim • sunlit'
DARK='Opening • shaded plaster'
SAILS=('Sail1','Sail2','Sail0','Sail3','Sail2','Sail1','Wine','Saffron','Stola6')
TILES=tuple('Tile'+str(i) for i in range(6))
FOLIAGE=('Pine0','Pine2','Pine3','Pine4','Pine5','Pine7')

def palette():
    """Weathering in world space. Pigment depth varies among linked tenements."""
    for name,c in zip(WASH+(LIME,BRICK),('EAD2AD','D89D57','C97956','CBAC87','E2D9BD','AA5141','F5DDB1','C36948')):
        mat=material(name,c,.846,0,'Travertino',(2.42,2.61,4.817),.008)
        t=mat.node_tree
        bs=t.nodes['Principled BSDF']
        base=bs.inputs['Base Color'].links[0].from_socket
        obj=node(t,'ShaderNodeObjectInfo',-1410,855)
        tint=rgbmix(t,'MIX',(.59,.51,.464,1),(1.142,1.072,.954,1),obj.outputs['Random'],-1105,862)
        world=node(t,'ShaderNodeNewGeometry',-1550,625)
        vec=node(t,'ShaderNodeVectorMath',-1355,665)
        vec.operation='MULTIPLY'
        setv(t,vec.inputs[0],world.outputs['Position'])
        vec.inputs[1].default_value=(1,1,.48)
        erosion=node(t,'ShaderNodeTexNoise',-1150,646)
        setv(t,erosion.inputs[0],vec.outputs[0])
        erosion.inputs['Scale'].default_value=.65
        erosion.inputs['Detail'].default_value=3.0
        ramp=node(t,'ShaderNodeValToRGB',-880,756)
        ramp.color_ramp.elements[0].position=.302
        ramp.color_ramp.elements[0].color=(.568,.433,.344,1)
        ramp.color_ramp.elements[1].position=.64
        setv(t,ramp.inputs[0],erosion.outputs[0])
        dye=rgbmix(t,'MULTIPLY',tint,ramp.outputs[0],.85,-515,690)
        if name==BRICK:
            # On orthogonal walls X+Y is the running dimension. Local Z is the
            # bed height, so rotated buildings all keep horizontal bed joints.
            tc=node(t,'ShaderNodeTexCoord',-1510,-525)
            split=node(t,'ShaderNodeSeparateXYZ',-1290,-551)
            setv(t,split.inputs[0],tc.outputs['Object'])
            add=node(t,'ShaderNodeMath',-1080,-527)
            add.operation='ADD'
            setv(t,add.inputs[0],split.outputs[0])
            setv(t,add.inputs[1],split.outputs[1])
            coord=node(t,'ShaderNodeCombineXYZ',-871,-527)
            setv(t,coord.inputs[0],add.outputs[0])
            setv(t,coord.inputs[1],split.outputs[2])
            brick=node(t,'ShaderNodeTexBrick',-649,-547)
            setv(t,brick.inputs[0],coord.outputs[0])
            for i,v in enumerate(((.542,.479,.448,1),(1.058,1.171,1.134,1),(1.13,1.53,1.51,1),1.,.0085,.365,0.,.447,.101),1):
                brick.inputs[i].default_value=v
            base=rgbmix(t,'MULTIPLY',base,brick.outputs[0],.99,-371,-353)
        finish=rgbmix(t,'MULTIPLY',base,dye,1,69,485)
        setv(t,bs.inputs['Base Color'],finish)
    for name,c in ((BEAM,'886046'),(PAINT,'34524D'),(ROSE,'852E22')):
        material(name,c,.749,0,'Cedar',(1.348,1.931,3.8),.003)
    material(DARK,'402C23',.934)

def panel(g,x,y,z,w,h,m):
    """Flat inlay on a wall facing local -Y."""
    l=x-w*.5
    r=x+w*.5
    g.poly([(l,y,z),(r,y,z),(r,y,z+h),(l,y,z+h)],m)

def box(g,a,b,y0,y1,z0,z1,m):
    if b-a>.001 and z1-z0>.001:
        g.box((a+b)*.5,(y0+y1)*.5,(z0+z1)*.5,b-a,y1-y0,z1-z0,m)

def rim(g,x,y,z,w,h,m,segments,thick=.149,seed=0):
    """Shallow fan of dressed arch bricks, following a segmental curve."""
    a=w*.5
    b=a+thick
    rows=[]
    for j in range(segments+1):
        p=j*pi/segments
        rows.append([(x+a*cos(p),y,z+h*sin(p)),(x+b*cos(p),y-.013,z+(h+thick)*sin(p))])
    def alternating(_,j):
        if j==segments//2 and seed%2==0:return LIME
        if (j+seed)%4==2:return 'Tufa' if m==BRICK else 'Plinth'
        return m
    g.patch(rows,alternating)

def drape(g,r,x,y,z,w,fall,mat,roll=False):
    """A garment over an oak rail or a folded shade flanking a shop door."""
    phase=r.random()*pi
    rows=[]
    horizontal=13 if not roll else 9
    for j in range(7):
        v=j/6
        row=[]
        for i in range(horizontal):
            u=i/(horizontal-1)
            crease=sin(u*6*pi+phase+v*.54)*.054+sin(u*12*pi-v*2)*.012
            sag=.036*sin(2*pi*u+.53)+.094*sin(pi*u)
            row.append((x+(u-.5)*w*(.972+.158*v)-.067*v*v,
                        y+crease*(.392+.71*v)-.098*sin(pi*v),
                        z-v*(fall+.082*cos(u*8.01+phase))-sag))
        rows.append(row)
    g.patch(rows,lambda i,j: 'Sail1' if j==4 and mat in ('Wine','Saffron','Stola6') else mat,sm=True,inv=True)

def planter(g,r,x,y,z,leaf=True):
    """Rimmed amphorae and planted pitchers."""
    k=r.uniform(.623,1.056)
    mat=r.choice(['Tile0','Tile3','Tile4','Siena'])
    g.lathe(x,y,z,[(a*k,b*k) for a,b in [(0,.106),(.063,.117),(.312,.219),(.411,.192),(.527,.118),(.556,.154),(.581,.147)]],mat,9)
    g.cyl(x,y,z+.581*k,.116*k,.008, DARK,9)
    for sg in (-1,1):
        g.wire([(x+sg*k*rx,y,z+k*b) for rx,b in ((.112,.535),(.226,.491),(.241,.423),(.181,.338))],.018*k,mat,5,True)
    if not leaf:return
    for i in range(r.randrange(10,19)):
        a=2.39996*i+.17*r.random()
        t=k*r.uniform(.213,.426)
        h=k*r.uniform(.176,.519)
        px,py=x+t*cos(a),y+t*sin(a)
        midx,midy=.512*(px-x)+x,.512*(py-y)+y
        u=.067*k*sin(a)
        v=.067*k*cos(a)
        m=r.choice(FOLIAGE)
        point=(x,y,z+.552*k)
        tip=(px,py,z+.581*k+h-.127)
        mid=(midx,midy,z+.583*k+h)
        g.poly([point,(midx-u,midy+v,mid[2]-.037),tip,mid],m)
        g.poly([point,mid,tip,(midx+u,midy-v,mid[2]-.037)],m)

def screen(g,r,x,z,w,h,m,near):
    """Hinged shutter leaves, some folded back or nearly closed."""
    if not near:
        sign=r.choice((-1,1))
        width=r.uniform(.22,.62)*w
        # A leaf on a real hinge throws a thin shadow on the plaster.
        rot=Random(round(abs(x)*3763+w*1105+z*154)).choice((.031,.361,.827,1.441,2.573,2.763))
        block=len(g.v)
        g.box(.5*sign*width,0,.5*h,width,.052,h-.044,m)
        for t in (.19,.814):
            g.box(.5*sign*width,-.037,t*h,width-.013,.038,.071,'Umber')
        g.transform(block,(x-.5*sign*w,-.069,z),-sign*rot)
        return
    for sg in (-1,1):
        if r.random()<.146:continue
        angle=r.choice([.037,.053,.251,.66,1.146,2.63,2.991])
        start=len(g.v)
        width=.484*w
        # The hinge is the origin. Both leaves open towards the street.
        g.box(sg*width*.5,0,h*.5,width,.068,h,m)
        for j in range(1,4):
            g.box(sg*width*j/4,-.038,h*.5,.014,.017,h-.046,'Umber')
        for q in (.158,h-.158):
            g.box(sg*width*.49,-.052,q,width*.918,.063,.071,BEAM)
            g.box(sg*.118,-.09,q,.194,.019,.042,'Iron')
        g.transform(start,(x+sg*w*.512,-.066,z),-sg*angle)

def crackle(g,r,x,z,w,h):
    """Irregular exposed brick at the edge of a strip of failing stucco."""
    half=.47*w
    base=z+h*r.uniform(.34,.741)
    count=r.randrange(9,15)
    extent=r.uniform(.203,.907)*h
    rows=[]
    for j in range(count):
        u=j/(count-1)
        px=x-half+2*half*u
        fall=sin(pi*u)**.376*extent
        lo=max(z+.029,base-fall*r.uniform(.441,.899))
        hi=min(z+h-.014,base+fall*r.uniform(.217,.441))+.008
        rows.append([(px,-.008,lo),(px,-.008,hi)])
    g.patch(rows,BRICK,inv=True)
    for j in range(2):
        X=x+r.uniform(-half,half)
        Z=z+.042+h*r.uniform(.11,.84)
        g.poly([(X,-.016,Z),(X+.131,-.016,Z+.041),(X+.097,-.016,Z+.127),(X-.022,-.016,Z+.183)],'Tufa')

def shopshade(g,r,x,z,width,cloth,near):
    """The little cloth canopy rests on two projecting spars."""
    depth=r.uniform(.727,.998)
    if near:
        n=6
        m=5
        for sign in (-1,1):
            X=x+sign*(width*.5-.09)
            g.beam((X,.033,z-.072),(X,-depth,z-.348),.041,BEAM,5)
            g.beam((X,0,z-.855),(X,-depth*.742,z-.276),.028,'Oak',5)
        g.beam((x-width*.5,-depth,z-.33),(x+width*.5,-depth,z-.33),.036,'Umber',6)
    else:n,m=2,1
    rows=[]
    for j in range(m+1):
        v=j/m
        rows.append([(x+(i/n-.5)*width,-.039-depth*v,z-.324*v-.103*sin(v*pi)-.069*sin(i*pi/n)) for i in range(n+1)])
    if near:
        rows.append([(x+(i/n-.5)*width,-depth-.067,z-.528-.065*sin(i*pi/n)+.042*sin(5*i+1.17)) for i in range(n+1)])
    striped=near and r.random()<.6
    g.patch(rows,lambda i,j: 'Sail1' if striped and i%2 else cloth,sm=True,inv=True)

def balcony(g,r,w,z,count,near,style):
    """Street balcony. A parapet or timber lattice is carried on diagonal struts."""
    reach=.813
    stone=style%3==0
    eave='Tufa' if stone else BEAM
    g.box(0,-.355,z,2*w-.058,.916,.179,eave)
    if stone:
        g.box(0,-reach+.073,z+.437,2*w-.124,.139,.786,r.choice([LIME,'Plinth','Stucco6']))
        g.box(0,-reach+.073,z+.863,2*w-.09,.256,.128,'Cornice')
    else:
        g.box(0,-reach+.069,z+.926,2*w-.126,.146,.114,'Umber')
        if not near:g.box(0,-reach+.054,z+.607,2*w-.17,.078,.397,'Oak')
    if not near:
        local=Random(round(w*43+z*878)+style*343)
        for sg in (-1,1):
            g.box(sg*(w-.142),-.423,z+.44,.102,.794,.804,eave)
        n=max(3,round(2*w/1.76))
        for k in range(n):
            x=(2*k/(n-1)-1)*(w-.221)
            g.beam((x,0,z-.696),(x,-.747,z-.09),.078,eave,5)
            if not stone:g.box(x,-.743,z+.383,.093,.092,.818,eave)
        if w>3.212 and local.random()<.571:
            x=local.uniform(-.661,.661)*w
            drape(g,local,x,-.916,z+.938,local.uniform(1.,2.211),local.uniform(.724,1.43),local.choice(SAILS))
        return
    g.box(0,-.813,z+.034,2*w,.102,.056,'Tile4')
    for sg in (-1,1):
        g.box(sg*(w-.144),-.397,z+.918,.121,.855,.107,eave)
        g.box(sg*(w-.142),-.421,z+.48,.094,.092,.875,eave)
    length=2*w-.342
    n=max(3,count*2)
    for i in range(n+1):
        x=length*(i/n-.5)
        if stone:
            g.box(x,-reach+.053,z+.411,.129,.229,.813,LIME)
            g.box(x,-.203,z-.29,.268,.503,.451,'Tufa')
            g.box(x,-.373,z-.17,.311,.749,.169,'Plinth')
        else:
            g.box(x,-reach+.068,z+.503,.106,.114,.993,'Umber')
            if i<n:
                g.beam((x,-reach+.059,z+.098),(x+length/n,-reach+.059,z+.908),.036,BEAM,4, smooth=False)
                g.beam((x,-reach+.088,z+.908),(x+length/n,-reach+.088,z+.098),.036,BEAM,4, smooth=False)
            g.beam((x,-.022,z-.718),(x,-.719,z-.114),.072,'Oak',4,smooth=False)
        g.box(x,-.451,z-.117,.163,.933,.163,eave)
    if r.random()<.714:
        x=r.uniform(-w*.53,w*.53)
        drape(g,r,x,-.896,z+1.045,r.uniform(.812,1.574),r.uniform(.71,1.176),r.choice(SAILS))
        g.box(x,-.787,z+.978,1.038,.251,.049,'Sail2')
    if r.random()<.66:
        v=r.choice([-1,1])
        for j in range(r.randint(1,3)):
            planter(g,r,v*(w-.489-.436*j),-.403,z+.093,j==0 or not stone)

def loggia(g,r,w,z0,z1,wall,trim,band,near,hero):
    """A shaded top storey with actual masonry voids rather than a black decal."""
    span=z1-z0
    n=max(3,round(2*w/(2.43 if near else 2.949)))
    width=2*w/n
    pillar=.381 if near else .443
    chord=width-pillar
    z=z1-.281
    rise=min(.763,chord*.317)
    spring=z-rise
    pier=z0+.276
    panel(g,0,.79,z0,w*2,span-.079,DARK)
    g.box(0,.334,z0+.108,2*w,.866,.24,trim)
    g.box(0,.258,z1-.121,2*w,.845,.268,wall)
    sill=z0+.731
    g.box(0,.043,z0+.403,2*w,.223,.504,wall)
    g.box(0,.036,sill,2*w,.284,.154,trim)
    for j in range(n+1):
        x=-w+j*width
        x1=max(-w,x-pillar*.5)
        x2=min(w,x+pillar*.5)
        box(g,x1,x2,-.019,.31,pier,z1-.146,wall)
        if near:
            if j>0 and j<n:
                g.cyl(x,.012,sill+.075,pillar*.41,spring-sill-.153,trim,10,pillar*.349)
                g.box(x,-.051,spring-.028,pillar+.156,.381,.097,trim)
                g.box(x,-.035,sill+.172,pillar+.079,.347,.248,trim)
        if j==n:continue
        X=x+width*.5
        rows=[]
        step=9 if near else 4
        for i in range(step+1):
            f=i/step
            px=X-.5*chord*cos(pi*f)
            Z=spring+rise*sin(pi*f)
            rows.append([(px,.276,Z),(px,-.014,Z),(px,-.014,z1-.232)])
        g.patch(rows,wall,sm=False,inv=True)
        if near:
            rim(g,X,-.062,spring,chord,rise,band,13,.129,j)
            panel(g,X,.722,z0+.31,chord*.716,span-1.071,'Aperture')
            g.box(X,.642,pier+.073,chord,.22,.11,BEAM)
            if j==(0 if hero else n-1) and chord>1.16 and j%3!=1:
                from household import threshold
                threshold(g,X,z0,chord)
            if hero or r.random()<.431:
                if j%3==1:
                    g.beam((X-.977*chord/2,.017,spring-.03),(X+.977*chord/2,.017,spring-.03),.045,BEAM,7)
                    drape(g,r,X-chord*.226,.109,spring+.021,chord*.492,spring-sill-.047,'Sail0')
                else:
                    for m in (-1,1):
                        if r.random()<.746:planter(g,r,X+chord*.304*m,.033,sill+.076,True)
            if j==(n-1)//2 and (hero or r.random()<.33):
                xcloth=X+r.uniform(-.146,.146)
                drape(g,r,xcloth,-.191,sill+.164,chord*.452,.867,'Wine' if hero else r.choice(SAILS))
        elif j==1 and r.random()<.392:
            panel(g,X,-.151,sill-.548,chord*.42,.661,r.choice(SAILS))
    if near:
        g.box(0,-.054,pier-.063,2*w-.047,.262,.064,band)

def storey(g,r,w,z0,z1,wall,trim,band,shutters,near,style,f,facade,rail):
    """Irregular bays, timber lintels, painted wall panels and recessed openings."""
    store=f==0
    h=z1-z0
    archbase=store and h>4.08
    average=(3.164 if store else (2.577,2.371,2.819,3.319)[style%4])
    n=max(1,round(w*2/average))
    if not store and n>3 and r.random()<.34:n-=1
    weights=[r.uniform(.862,1.11) for _ in range(n)]
    cuts=[-w]
    for v in weights:cuts.append(cuts[-1]+v*2*w/sum(weights))
    if store:
        g.box(0,.169,z0-.867,2*w,.415,1.91,'Tufa')
        g.box(0,.082,z0+.038,2*w,.419,.158,'Plinth')
    if not near:
        box(g,-w,w,.0,.394,z0,z1,wall)
    if f:
        g.box(0,.033,z0+.019,2*w+.035,.285,.136,band if style%3==0 else trim)
        if near and style%2==0:
            g.box(0,.056,z0+.143,2*w+.045,.297,.057,'Tufa')
    if f>0 and style%3==0:
        panel(g,0,-.013,z1-.319,2*w,.069,band)
    if near and store and archbase:
        panel(g,0,-.015,3.133,2*w,.075,'Tile0')
    paint=store and r.random()<.529
    shutterline=not store and style%4==0
    for i in range(n):
        a,b=cuts[i:i+2]
        dx=b-a
        x=(a+b)*.5
        width=min(dx*.738,2.118) if store else min(dx*.514,1.366)
        # A few narrower service entrances and a second leaf on broad shop fronts.
        if (i==0 and store and n>=3) or (not store and i==n-1 and style%5==1):
            width*=.688
        door=rail and i==n//2
        sill=z0+(.11 if store else .148 if door else min(.865,h*.266))
        crown=z0+(2.749 if store else h*.797)
        H=crown-sill
        left=x-width*.5
        right=x+width*.5
        use_arch=store or style%4 in (1,3)
        visible=(r.random()<.843 or store or door or shutterline)
        niche=not store and n>=4 and i==n//2 and facade%2==0 and style%3==0 and not door
        if not visible and not niche:
            if near:
                box(g,a,b,.0,.325,z0,z1,wall)
                if r.random()<.6:crackle(g,r,x,z0+.213,dx*.821,h-.396)
            continue
        if near:
            box(g,a,left,.0,.325,z0,z1,wall)
            box(g,right,b,.0,.325,z0,z1,wall)
            box(g,left,right,.0,.325,z0,sill,wall)
            box(g,left,right,.0,.325,crown,z1,wall)
            if r.random()<.275 and dx-width>.378:crackle(g,r,(left+a)*.5,z0+.086,left-a,h-.217)
        deep=.29 if near else -.017
        panel(g,x,deep,sill,width+.008,H,r.choice(('Aperture','Aperture','Aperture',DARK)) if not niche else 'Tufa')
        if niche:
            panel(g,x,deep-.006,sill+.066,width*.671,H-.131,wall)
            if near:
                g.box(x,.034,sill+.126,width+.07,.344,.194,trim)
                g.lathe(x,.018,sill+.217,[(0,.139),(.077,.116),(.152,.162),(.346,.215),(.457,.119),(.53,.131)],'Siena',9)
        if not near:
            # At 300 to 600 m the effect of an open shutter is still a few pixels.
            if r.random()<.603:screen(g,r,x,sill,width,H,shutters,False)
            if store and facade%2==0 and r.random()<.428:
                shopshade(g,r,x,crown-.032,width+.197,r.choice(SAILS),False)
            if use_arch or r.random()<.343:
                g.box(x,-.076,crown+.091,width+.26,.171,.194,trim if not store else band)
            if not store:
                # The narrow shadow under the sill survives a distant view.
                g.box(x,-.116,sill-.067,width+.165,.286,.147,trim if style%3 else band)
                if style%3==2 or i==0:
                    g.box(left-.039,-.068,sill+H*.5,.108,.146,H+.077,trim)
                    g.box(right+.039,-.068,sill+H*.5,.108,.146,H+.077,trim)
                if i%4==1 and style%6==1:
                    g.box(x,-.114,sill+H*.616,width,.093,.082,'Umber')
                    g.box(x,-.096,sill+H*.5,.081,.099,H,'Umber')
            if archbase:
                panel(g,x,-.052,z0+3.33,width*.536,.548,'Aperture')
            continue
        g.box(x,-.027,crown+.04,width+.272,.236,.143,trim if not store else 'Oak')
        g.box(x,.013,sill-.046,width+.251,.383,.119,trim)
        for sig in (-1,1):
            g.box(x+sig*(width*.5-.032),.125,(sill+crown)*.5,.073,.118,H,'Umber')
            if paint or (not store and style%3==0):
                panel(g,x+sig*(width*.5+.082),-.024,sill,.098,H,band)
        if use_arch:
            rim(g,x,-.036,crown+.106,width+.107,.227 if store else .164,BRICK if store else trim,11,.127,i)
        if archbase:
            opening=min(1.,width*.595)
            mid=z0+3.338
            panel(g,x,-.022,mid,opening,.552,'Aperture')
            g.box(x,-.051,mid-.036,opening+.146,.178,.096,trim)
            g.box(x,-.053,mid+.286,.055,.106,.586,BEAM)
            # Narrow arches spring over the mezzanine lights at the next floor.
            rim(g,x,-.075,mid+.407,dx*.808,.383,band,13,.137)
        if store:
            if r.random()<.496:
                cloth=r.choice(SAILS)
                shopshade(g,r,x,crown-.017,width+.242,cloth,True)
                if r.random()<.547:
                    g.box(x,-.166,.512,width*.772,.518,.834,'Oak')
                    g.box(x,-.199,.972,width*.918,.657,.112,BEAM)
                    for q in range(r.randrange(2,5)):
                        planter(g,r,x+(q-1.5)*.367,-.247,1.029,False)
            elif r.random()<.783:
                cols=max(3,round(width/.275))
                for q in range(cols):
                    g.box(left+(q+.5)*width/cols,.073,(sill+crown)*.5,width/cols-.018,.102,H,r.choice(['Oak','Oak',BEAM]))
                g.box(x,.002,sill+.543,width,.068,.094,'Umber')
                g.box(x,.002,crown-.393,width,.068,.111,'Umber')
            elif r.random()<.597:
                drape(g,r,x,.084,crown,width*.813,.936,r.choice(SAILS))
        elif not niche:
            v=r.random()
            if v<.762:
                screen(g,r,x,sill+.024,width,H-.044,shutters,True)
            if v>.716 and v<.904:
                g.box(x,.067,crown-.042,width,.066,.059,'Oak')
                drape(g,r,x,.095,crown+.049,width*.813,H*.708,r.choice(SAILS))
            elif v>=.904:
                for q in range(1,5):
                    g.box(left+width*q/5,.064,(sill+crown)*.5,.036,.048,H,'Umber')
                g.box(x,.068,sill+H*.47,width,.049,.043,'Umber')
            if v<.134:planter(g,r,x+.296*width,.026,sill+.024,True)
    if rail:balcony(g,r,w,z0+.111,n,near,style)

def shaded_roof(g,r,x,y,z,w,d,near):
    """Timber-frame shade on a usable flat terrace."""
    height=r.uniform(1.953,2.38)
    cloth=r.choice(('Sail0','Sail2','Sail1','Sail1','Saffron'))
    key=r.random()
    for i in (-1,1):
        for j in (-1,1):
            g.box(x+i*w,y+j*d,z+.5*height,.116,.116,height+.21,'Umber')
        g.box(x,y+i*d,z+height,2*w+.21,.133,.154,BEAM)
        g.box(x+i*w,y,z+height-.08,.148,2*d+.186,.152,'Oak')
    if near:
        n=max(5,round(d*4.44))
        from household import laundry
        laundry(g,x,y,z,w,d,height)
        for i in range(n):
            g.box(x,y-d+2*d*i/(n-1),z+height+.042,2*w+.29,.076,.101,BEAM)
    if key<.726 or not near:
        n=6 if near else 2
        rows=[]
        for j in range(n+1):
            v=j/n
            row=[]
            for i in range(n+1):
                u=i/n
                sag=.092*sin(pi*u)+.168*sin(pi*v)+.046*sin(8.03*u+14.28*v)
                row.append((x+(2*u-1)*w,y+(2*v-1)*d,z+height+.15-sag))
            rows.append(row)
        g.patch(rows,cloth,sm=True)
    if key>.604 and near:
        # A grapevine establishes clusters of shade on the pergola.
        for j in range(3):
            start=r.uniform(-d,d)
            g.wire([(x-w-.054+.049*sin(v*7+j),y+start+.139*sin(v*4.8+j),z+v*height+.061) for v in [k/6 for k in range(7)]],.018,BEAM,5)
            for k in range(28):
                xx=x-w+r.uniform(-.082,.481)
                yy=y+start+r.uniform(-.161,.161)
                zz=z+height+r.uniform(-.091,.312)
                t=k*2.4
                dx=.193*cos(t)
                dy=.193*sin(t)
                g.poly([(xx,yy,zz),(xx+.56*dx-.481*dy,yy+.56*dy+.481*dx,zz+.077),
                        (xx+dx,yy+dy,zz+.079),(xx+.56*dx+.481*dy,yy+.56*dy-.481*dx,zz-.025)],r.choice(FOLIAGE))
    if near:
        for i in range(3):
            planter(g,r,x-.559*w,y-d+.356+.467*i,z,i%2==0)

def terrace(g,r,w,d,h,wall,trim,near,style):
    # The low wall, little enclosed stair and shade all stay on the reserved lot.
    w-=.062
    d-=.073
    deck=h+.199
    g.box(0,0,h+.062,2*w,2*d,.288,'Tile0' if style%3==0 else 'Road2')
    for sg in (-1,1):
        g.box(0,sg*(d-.124),deck+.317,2*w-.141,.22,.719,wall)
        g.box(sg*(w-.124),0,deck+.317,.22,2*d-.142,.719,wall)
        g.box(0,sg*(d-.124),deck+.684,2*w-.014,.273,.069,trim)
        g.box(sg*(w-.124),0,deck+.684,.273,2*d-.015,.068,trim)
    bw=min(1.67,w-.361)
    bd=min(1.31,d*.26)
    y=d-bd-.392
    x=w-bw-.391
    if bw>.459:
        g.box(x,y,deck+1.063,2*bw,2*bd,2.134,wall)
        g.box(x,y,deck+2.199,2*bw+.224,2*bd+.186,.166,'Tile2')
        panel(g,x,y-bd-.007,deck,.918,1.869,'Umber')
        if near:
            for j in range(5):g.box(x-bw+.087+(2*bw-.174)*j/4,y-bd-.095,deck+2.097,.098,.253,.099,BEAM)
    if style%3!=1 or near:
        shaded_roof(g,r,-.07*w,-.47*d,deck,min(w*.724,2.683),min(1.428,d*.317),near)
    elif w>2.376:
        g.box(-w*.54,-d*.324,deck+.346,1.632,1.081,.694,'Tile2')
        g.box(-w*.54,-d*.324,deck+.766,1.738,1.188,.192,'Tufa')

def roof_vent(g,r,x,y,z,w,d,near):
    # Small tile-covered hood at the ridge, on short rendered cheeks.
    m=r.choice((BRICK,WASH[1],WASH[3]))
    cap=r.choice(('Tile1','Tile2','Tile3'))
    if not hasattr(g,'flues'):g.flues=[]
    g.flues.append(len(g.v))
    g.box(x,y,z-.113,2*w,2*d,.918,m)
    for sg in (-1,1):
        g.box(x,y+sg*d,z+.239,w*1.72,.041,.217,DARK)
        g.poly([(x-w-.127,y+sg*(d+.131),z+.291),(x+w+.127,y+sg*(d+.131),z+.291),
                (x+w+.127,y,z+.589),(x-w-.127,y,z+.589)][::(-1 if sg>0 else 1)],cap)
        g.poly([(x+sg*w,y-d,z+.309),(x+sg*w,y+d,z+.309),(x+sg*w,y,z+.588)][::sg],m)
        if near:
            for i in range(7):
                xx=x+(2*i/6-1)*(w+.081)
                g.beam((xx,y+sg*(d+.132),z+.312),(xx,y,z+.598),.046,'Tile4',5)
    g.box(x,y,z+.593,2*w+.283,.149,.106,cap)

def roof(g,r,w,d,h,style,wall,trim,near,survey,profile):
    """One of five roof outlines. Full tegula and imbrex meshes at the near lots."""
    if profile=='terrace':
        terrace(g,r,w,d,h,wall,trim,near,style)
        return 0
    count=0
    base=h+.176
    if near:
        # A measured roof starts from the original pitch and course counts.
        # The main volume may share its lot with a narrower open terrace.
        width,depth,pitch,cap,expected=survey
        ridge=width-min(.69*width,depth)
        origin=len(g.v)
        for sg in (-1,1):
            g.poly([(-width-.429,sg*(depth+.428),base),(width+.429,sg*(depth+.428),base),
                    (ridge,0,h+pitch),(-ridge,0,h+pitch)][::-sg],cap)
            g.poly([(sg*(width+.429),-depth-.428,base),(sg*(width+.429),depth+.428,base),
                    (sg*ridge,0,h+pitch)][::sg],cap)
        start=len(g.f)
        count=roof_tiles(g,width,depth,ridge,h,pitch,cap)
        if count!=expected:raise ValueError(('Roof survey changed',count,expected))
        # Uneven streaks of replacement pan tiles. Cap seams survive the repair.
        for _ in range(r.randint(3,8)):
            j=r.randrange(start,max(start+1,len(g.f)-109))
            new=r.choice(('Tile0','Tile1','Tile2','Tile4','Tile5'))
            for k in range(j,min(len(g.f),j+r.randrange(21,83))):
                if g.m[k] in TILES and r.random()>.149:g.m[k]=new
        for sign in (-1,1):
            for corner in (-1,1):
                p=(corner*(width+.429),sign*(depth+.428),base+.051)
                q=(corner*ridge,0,h+pitch+.059)
                g.beam(p,q,.135,'Tile2',8)
        g.beam((-ridge,0,h+pitch+.059),(ridge,0,h+pitch+.059),.152,'Tile4',9)
        sx=w/(width+.429)
        sy=d/(depth+.428)
        g.transform(origin,sc=(sx,sy,1))
        # Centimetric sag in older eaves. Pan, lip and cap deform together.
        phase=r.random()*pi
        for i in range(origin,len(g.v)):
            X,Y,Z=g.v[i]
            dz=.032*sin(X*1.14+phase)*cos(Y*.623)+.024*sin(Y*1.31+X*.433)
            g.v[i]=(X,Y,Z+dz)
        hood=None
        if style%5 in (0,3) or style==6:
            hood=r.uniform(-.383,.383)*ridge*sx
            roof_vent(g,r,hood,0,h+pitch,.816,.633,True)
        from household import ridge as birds
        birds(g,phase,h+pitch,ridge*sx,style,hood)
        return count
    cap=r.choice(TILES)
    if profile in ('gable','offset','pair'):
        N=2 if profile=='pair' else 1
        for j in range(N):
            Y0=2*d*j/N-d
            Y1=2*d*(j+1)/N-d
            mid=(Y0+Y1)*.5
            if profile=='offset':mid+=.277*d
            top=base+r.uniform(.271,.47)*min(w,d/N)
            if j:top+=.367
            for sign in (-1,1):
                Y=Y0 if sign<0 else Y1
                g.poly([(-w,Y,base),(w,Y,base),(w,mid,top),(-w,mid,top)][::-sign],cap)
                X=sign*(w-.099)
                g.poly([(X,Y0,base-.034),(X,Y1,base-.034),(X,mid,top)][::sign],wall)
                for k in (-1,1):
                    xi=k*(w-.053)
                    g.beam((xi,Y,base),(xi,mid,top),.089,'Tile2',4, smooth=False)
            g.box(0,mid,top,2*w,.215,.149,'Tile2')
            if profile=='offset' and w>4:
                roof_vent(g,r,.37*w,mid,top,.97,.634,False)
        return count
    ridge=w-min(.711*w,.861*d)
    top=base+min(w,d)*r.uniform(.204,.496)
    for sg in (-1,1):
        g.poly([(-w,d*sg,base),(w,d*sg,base),(ridge,0,top),(-ridge,0,top)][::-sg],cap)
        g.poly([(sg*w,-d,base),(sg*w,d,base),(sg*ridge,0,top)][::sg],cap)
        for side in (-1,1):
            g.beam((sg*w,side*d,base),(sg*ridge,0,top),.087,'Tile2',4,smooth=False)
    g.box(0,0,top,ridge*2,.186,.139,'Tile2')
    return count

def volume(g,r,w,d,h,levels,style,near,survey,profile,hero=False,wing=False):
    """The four faces, with returns and beam ends under each eave."""
    wall=WASH[0] if hero else r.choice(WASH+(WASH[3],WASH[1],WASH[4],BRICK,BRICK))
    below=r.choice((BRICK,BRICK,BRICK,WASH[5],'Tufa',WASH[2]))
    band=r.choice((BRICK,WASH[5],'Tile2','Tile1','Tufa'))
    trim=r.choice((LIME,'Plinth','Lime4','Tufa',LIME))
    shutters=PAINT if hero else r.choice((PAINT,ROSE,'Umber','Oak',BEAM,'Umber'))
    # The measured envelope includes eaves and spouts. Shop canopies cannot
    # occupy the street or the neighbouring parcel.
    rx=w-.16
    ry=d-.41
    wx=w-min(.983,w*.247)
    wy=d-min(1.163,d*.267)
    if wing:wx=max(.843,w-.39)
    depth=min(.892,.424*wx,.424*wy)
    g.box(0,0,(h-8)*.5,2*(wx-depth),2*(wy-depth),h+8,DARK)
    g.box(0,0,-3.938,2*wx-.013,2*wy-.017,8.166,'Tufa')
    g.box(0,0,h-.091,2*wx+.481,2*wy+.51,.327,wall if wing else trim)
    g.box(0,0,h+.073,2*rx-.064,2*ry-.074,.188,'Umber' if near else BEAM)
    ground=4.416 if levels>=3 else 3.904
    heights=[0,h] if levels==1 else [0]+[ground+(h-ground)*i/(levels-1) for i in range(levels)]
    for face in range(4):
        origin=len(g.v)
        wide=face%2==0
        W,D=(wx,wy) if wide else (wy,wx)
        W-=0 if wide else .319
        W=max(.69,W)
        top=levels-1
        leading=face==0
        exterior=face in (0,2)
        open_gallery=(hero and leading) or (style%5 in (0,2) and exterior) or (style%6==4 and not exterior)
        if wing:open_gallery=False
        for f in range(levels):
            z0,z1=heights[f:f+2]
            m=below if not f else wall
            if f and f==top and open_gallery and W>3.32:
                loggia(g,r,W,z0,z1,wall,trim,band,near,hero)
                continue
            rail=(f==max(1,levels-2) and (exterior or style%4==0) and (style%4!=2 or hero) and W>2.63)
            storey(g,r,W,z0,z1,m,trim,band,shutters,near,style,f,face,rail)
        # Bands and joints vary by household. Some shops have an ochre or
        # madder socle like the walls surviving at the Campanian sites.
        if near:
            for sg in (-1,1):
                g.box(sg*(W-.117),.023,h*.5,.221,.143,h,band if style%4==1 else wall)
            g.box(0,.026,h-.176,2*W,.442,.17,trim)
            g.box(0,-.092,h-.302,2*W-.021,.222,.103,band)
            n=max(2,round(2*W/.668))
            for j in range(n):
                X=2*W*((j+.5)/n-.5)
                g.box(X,-.271,h-.053,.157,.723,.158,BEAM)
                g.box(X,-.17,h-.152,.127,.472,.083,'Umber')
        reach=d-wy if wide else w-wx
        g.transform(origin,(0,-D,0),0,(1,min(.994,(reach-.03)/1.101),1))
        if face:g.transform(origin,yaw=face*pi*.5)
    return roof(g,r,rx,ry,h,style,wall,trim,near,survey,profile)

def prototype(code,version,foot,levels,survey):
    """Reuse an elevation across a street group but mix the roof line by lot."""
    near=bool(survey[-1])
    hero=code==3
    r=Random(169043+code*841+version*4417)
    w,d=foot
    style=code+11*version
    if not near:
        levels=max(1,min(5,levels+r.choice([-1,0,0,0,1])))
    h=levels*3.459+.39 if near else 3.797+(levels-1)*r.uniform(2.897,3.588)
    profile='hip' if near else r.choice(('hip','hip','hip','gable','offset','pair','terrace','terrace'))
    divide=code in (0,1,3,5,6,9,10,12,16,17) if near else r.random()<.468
    divide=divide and w>6.04 and levels>=2
    g=G()
    if divide:
        # Change the silhouette with a lower side range and an open terrace.
        # Both modules and their roofs stay inside the original parcel.
        sign=1 if hero else r.choice((-1,1))
        side=max(1.634,w*(.252 if hero else r.uniform(.239,.298)))
        main=w-side
        count=volume(g,r,main,d,h,levels,style,near,survey,profile,hero=hero)
        g.transform(0,(-sign*side,0,0))
        n=max(1,levels-(1 if near else r.choice((1,1,2))))
        side_h=max(3.683,h-(levels-n)*r.uniform(3.081,3.629))
        j=len(g.v)
        side_d=d-r.uniform(.316,1.119)
        side_y=(d-side_d)*r.uniform(-.592,.658)
        volume(g,r,side,side_d,side_h,n,style+1,near,survey,'terrace',wing=True)
        g.transform(j,(sign*main,side_y,0))
        seam=sign*(main-side)
        g.box(seam,side_y,(side_h-5.363)*.5,2.411,side_d*1.378,side_h+5.25,WASH[3])
        g.box(seam,side_y,side_h-.047,1.664,side_d*1.396,.207,'Tile3')
        type_name=profile+' and stepped terrace'
    else:
        count=volume(g,r,w,d,h,levels,style,near,survey,profile,hero=hero)
        type_name=profile
    # Keep ancillary fabric, hinge leaves and spouts within the same surveyed
    # envelope, including the small edge clearances supplied by siting.
    maxX=max(abs(p[0]) for p in g.v)
    maxY=max(abs(p[1]) for p in g.v)
    sx=min(1.,(w-.012)/maxX)
    sy=min(1.,(d-.012)/maxY)
    if sx<1 or sy<1:
        g.transform(0,sc=(sx,sy,1))
    return g,count,levels,type_name

def remodel():
    """Run after siting.plan(). Only the data linked to each house is changed."""
    from siting import buildings
    houses=buildings()
    if not houses:return
    cache={}
    originals=set()
    tile_total=covered=terraces=0
    before=after=0
    for ob in houses:
        old=ob.data
        code=int(old.name.split()[1])
        foot=tuple(float(v) for v in old['Roof footprint'])
        pans=int(old['Roof tiles'])
        version=0 if pans else (round(ob.location.x*173)+round(ob.location.y*71)+code*127)%6
        key=(code,version)
        if key not in cache:
            # latium.villa starts with three solid boxes. The wall top and
            # first roof polygon encode the original pitch and course color.
            height=float(old.vertices[4].co.z)
            levels=round((height-.39)/3.459)
            pitch=float(old.vertices[26].co.z)-height
            cap=old.materials[old.polygons[18].material_index].name
            survey=(foot[0]-.563,foot[1]-.563,pitch,cap,pans)
            g,count,floors,kind=prototype(code,version,foot,levels,survey)
            assert count==pans
            me=g.mesh('Insula %02d %d • %s'%(code,version,kind))
            me['Roof footprint']=foot
            me['Roof tiles']=count
            from household import restore
            restore(g,me)
            me['Perched doves']=getattr(g,'perched',0)
            # Keep each hood's actual centre after all terrace transforms.
            if hasattr(g,'flues'):
                me['Flues']=[sum(p[k] for p in g.v[i:i+8])*.125+(.593 if k==2 else 0.)
                             for i in g.flues for k in range(3)]
            me['Storeys']=int(floors)
            me['Roof type']=kind
            cache[key]=me
            after+=len(g.v)
        if old not in originals:
            originals.add(old)
            before+=len(old.vertices)
        ob.data=cache[key]
        tile_total+=pans
        covered+=int(pans>0)
        terraces+=int('terrace' in ob.data['Roof type'])
    # These are the superseded procedural templates created in this rebuild.
    for original in originals:
        if original.users==0:bpy.data.meshes.remove(original)
    s['District elevations']=len(cache)
    s['Perched doves']=sum(o.data['Perched doves'] for o in houses)
    s['Residential terraces']=terraces
    s['Residential roof pans']=tile_total
    log('District •',len(houses),'houses,',len(cache),'elevations,',terraces,
        'terraced plots,',covered,'detailed roofs,',tile_total,'pans,',after-before,'additional vertices')
