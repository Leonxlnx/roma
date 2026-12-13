"""Distant Roman landmarks, built over the original peristyles and bridge bays.

Run palette() after swatches and before aerial_perspective. Call flourish()
once after the district has been placed. All meshes remain in collection 18.
Geometry describes an imagined city, not a reconstruction of a specific year.
"""
from math import cos,sin,pi,tau,sqrt
from random import Random
import bpy
from stone import G,V,instance,layer,materials,log,s
from pigments import material

# Hand-picked minerals. Use the same embedded maps as the rest of the film.
GRANITE='Forum • grey granite'
VEIN='Forum • olive cipollino'
CLAY='Forum • worn brick'
DARK='Forum • smoked tuff'
ASH='Forum • pale lapis'
RED='Forum • Pompeian red'
BRASS='Forum • antiqued brass'
BLUE='Forum • azurite glass'
GREEN='Forum • rain-worn bronze'
COPPER='Forum • weathered copper'
TILE='Forum • dried tile'
PANEL='Forum • warm bronze'
def palette():
    specs=[
        (GRANITE,'A19A8E',.57,0,'Travertino',2.03,.009),
        (VEIN,'7A8971',.39,0,'Carrara',2.9,.003),
        (CLAY,'AF6140',.79,0,'Travertino',4.27,.018),
        (DARK,'795546',.83,0,'Travertino',3.65,.025),
        (ASH,'CAA47A',.79,0,'Travertino',4.45,.019),
        (RED,'8C342A',.53,0,'Carrara',3.86,.003),
        (BRASS,'DCAB62',.44,.69,'Aes',1.17,.003),
        (BLUE,'354744',.28,.21,'Carrara',1.87,.002),
        (GREEN,'527970',.52,.47,'Aes',1.67,.003),
        (COPPER,'766546',.53,.61,'Aes',1.52,.002),
        (TILE,'B46241',.76,0,'Travertino',4.53,.012),
        (PANEL,'91603C',.47,.66,'Aes',1.73,.004)]
    for key,c,r,metal,map_,size,bump in specs:
        if key not in materials:material(key,c,r,metal,map_,size,bump)

def _arc(g,x,y,z,inner,thick,depth,m,n=17,rise=1.):
    """Half round archivolt from its front plane back to the wall."""
    a=[]
    for i in range(n+1):
        cs,sn=cos(pi*i/n),sin(pi*i/n)
        a.append([(x+r*cs,y+off,z+r*rise*sn) for r,off in
                  ((inner+thick,0),(inner,0),(inner,depth),(inner+thick,depth))])
    g.patch(a,m,True,True)

def _sundisc(g,x,y,z,r,m):
    """Rosette facing the street, with separate petal facets."""
    g.beam((x,y+.12,z),(x,y-.025,z),r,m,16)
    g.beam((x,y-.022,z),(x,y-.088,z),r*.81,'Porphyry',16)
    for i in range(10):
        a=tau*i/10
        def p(j,angle,d):return (x+r*j*cos(a+angle),y+d,z+r*j*sin(a+angle))
        g.poly([p(.099,0,-.099),p(.43,-.252,-.092),p(.786,0,-.117),p(.48,0,-.163)],m)
        g.poly([p(.099,0,-.099),p(.48,0,-.163),p(.786,0,-.117),p(.43,.252,-.092)],'Gilt')
    g.beam((x,y-.064,z),(x,y-.19,z),r*.219,'Gold',12,r*.137)

def _finial(kind):
    """Freestanding palmette. Each pointed blade is folded down its spine."""
    g=G()
    metal=('Bronze',GREEN,'Marble')[kind]
    base='Siena' if kind!=2 else 'Lime3'
    g.box(0,0,.115,1.281,1.112,.26,base,.04)
    g.box(0,0,.302,.916,.787,.214,metal,.041)
    g.box(0,0,.484,1.17,.955,.178,'Cornice',.029)
    g.lathe(0,0,.56,[(0,.503),(.077,.461),(.249,.312),(.294,.384),(.438,.263),(.54,.283)],metal,12)
    for j in range(-5,6):
        a=j*.245
        long=(1.833-.114*abs(j))*(1+.045*cos(j*2.7+kind))
        dy=.088*sin(j*1.77)
        line=[]
        for t in (0.,.29,.62,.84,1.):
            width=.017+.142*sin(t*pi)**.75
            xx=sin(a)*long*t*(1+.242*t)
            zz=.796+long*t*cos(a)+.11*sin(t*4.137)-.13*t*t*abs(sin(a))
            yy=dy*t+.02*t*t
            x=width*cos(a)
            z=-width*sin(a)
            line.append([(xx-x,yy,zz-z),(xx,yy-.125,zz+.017),
                         (xx+x,yy,zz+z),(xx,yy+.124,zz+.019)])
        g.patch(line,'Gilt' if j==0 else metal,True,True)
    for sign in (-1,1):
        line=[]
        for k in range(22):
            t=k/21
            a=pi*(1.+3.*t)
            r=.34-.237*t
            line.append((sign*(.734+r*cos(a)),0,.816+r*sin(a)))
        g.wire(line,lambda j:.095-.0024*j,metal,7,True)
    g.ball(0,-.098,.871,.224,.165,.247,BRASS,11,6)
    return g

def _cloth(g,x,y,z,w,drop,seed,body='Wine',trim='Embroidery'):
    """Small, asymmetrically gathered fabric under a portico."""
    rows=[]
    for j in range(10):
        f=j/9
        row=[]
        for i in range(24):
            u=i/23
            curve=sin(u*pi)**.734
            wave=sin(17*f+.77*sin(9*u+seed)+u*1.7)
            row.append((x+(u-.5)*w,
                        y-.09-.098*wave-.129*curve-.112*f,
                        z-curve*drop-.286*f-.434*f*curve+.112*cos(u*3.1+seed)))
        rows.append(row)
    g.patch(rows,lambda i,j:trim if j==7 else body,sm=True,inv=True)
    for side in (-1,1):
        x1=x+w*.48*side
        g.beam((x1,y+.22,z),(x1,y-.16,z),.091,'Bronze',6)
        g.ball(x1,y-.19,z,.138,.136,.136,BRASS,7,4)

def _flutes(g,x,y,z0,z1,r,m,n=18):
    """Thin tapered fluted sleeve around an existing round shaft."""
    rings=[]
    for u,s,t in ((0,.994,.016),(.025,1.,.049),(.232,.989,.047),(.963,.906,.046),(1.,.902,.013)):
        row=[]
        for j in range(n*3):
            a=tau*j/(n*3)
            radius=r*(s+.014+(t if j%3==0 else 0))
            row.append((x+radius*cos(a),y+radius*sin(a),z0+(z1-z0)*u))
        rings.append(row)
    g.patch(rings,m,True)
    for z,b in ((z0,1.057),(z1-.102,.982)):
        g.cyl(x,y,z,r*b,.107,'Siena',16)

def _shrine_door(g):
    # The cella is set well back between the front columns.
    g.box(0,-33.529,8.48,6.06,.146,12.41,'Plinth')
    g.box(0,-33.627,8.57,5.741,.155,11.86,'Chisel')
    for h in (-1,1):
        x=h*1.25
        g.box(x,-33.737,8.53,2.467,.209,11.532,PANEL,.026)
        g.box(x+h*.991,-33.875,8.53,.08,.096,11.37,'Bronze')
        g.box(x-h*1.088,-33.866,8.53,.138,.091,11.37,BRASS)
        for j in range(4):
            ht=4.276+2.748*j
            g.box(x,-33.87,ht,1.805,.091,2.315,'Copper')
            g.box(x,-33.945,ht,1.611,.082,2.113,'Bronze')
            g.beam((x,-33.98,ht),(x,-34.117,ht),.324,BRASS,11,.138)
            for k in (-1,1):
                g.beam((x+k*.844,-33.937,ht+1.053),(x+k*.844,-34.066,ht+1.053),.104,'Gilt',8)
        g.box(h*3.247,-33.548,8.529,.731,.517,12.253,'Marble')
        g.box(h*3.247,-33.826,8.529,.267,.098,11.967,VEIN)
    for z,w,d,t,m in ((14.526,7.631,.689,.389,'Cornice'),(14.979,7.876,.823,.317,RED),
                      (15.301,8.222,.973,.336,'Marble'),(15.56,8.6,1.198,.221,'Siena')):
        g.box(0,-33.576,z,w,d,t,m)

def _elaborate_eaves(g,length,distance,number):
    """Modillions, shadow beds, dentils and gilded drip edges."""
    for z,ofs,d,t,m in ((19.822,-.274,.669,.211,'Siena'),
                         (20.226,.009,.396,.193,'Marble'),
                         (20.967,.114,.433,.161,'Cornice'),
                         (21.609,.132,.344,.119,BRASS),
                         (22.314,.372,.606,.208,'Lime4'),
                         (22.51,.449,.856,.132,'Cornice')):
        g.box(0,-distance-ofs,z,length,d,t,m)
    for i in range(number):
        x=length*((i+.5)/number-.5)
        g.box(x,-distance-.427,22.017,.466,.748,.392,'Cornice')
        g.box(x,-distance-.248,21.834,.319,.456,.164,'Marble')
        for side in (-1,1):
            g.box(x+side*length/(4*number),-distance-.279,20.793,.213,.327,.26,'Lime2')
        if i%4==2:
            g.beam((x,-distance-.078,21.294),(x,-distance-.354,21.294),.235,BRASS,8,.159)

def _tympanum(g,back):
    # Fields recessed behind the original eagle on the front pediment.
    g.prism([(-16.29,22.923),(16.29,22.923),(0,27.775)],-39.395,-39.322,RED)
    g.box(0,-39.56,22.751,36.73,.827,.238,'Marble')
    g.box(0,-39.82,22.908,34.415,.241,.124,BRASS)
    for sign in (-1,1):
        g.beam((sign*17.141,-39.73,22.866),(0,-39.73,28.021),.104,'Gilt',8)
        # Scrolling acanthus stems between the central device and the corners.
        for j in range(3):
            u=6.063+j*2.251
            k=1-j*.21
            line=[]
            for t in range(26):
                f=t/25
                a=f*2.553*pi
                r=k*(.961-.788*f)
                line.append((sign*(u+sin(a)*r),-39.507,23.134+.913*k-cos(a)*r))
            g.wire(line,lambda i:.124*k-.0023*i,BRASS,6,True)
            px,yy,pz=line[-1]
            g.ball(px,yy,pz,.167*k,.173,.181*k,'Gilt',7,4)
            g.beam((sign*(u-.59),-39.483,23.071),(sign*(u+1.341),-39.511,23.167),.092,'Gold',6,.044)
        for t in range(25):
            p=(t+.25)/25
            g.box(sign*16.454*p,-39.727,27.831-4.959*p,.239,.332,.231,'Cornice')
    if back:_sundisc(g,0,-39.407,24.879,1.879,'Marble')
    else:
        for i in range(-7,8):
            x=i*.429
            g.beam((x,-39.411,25.9-.186*abs(i)),(x*1.347,-39.438,27.376-.212*abs(i)),.056,BRASS,6,.019)
    _shrine_door(g)

def _temple_craft():
    g=G()
    for side in (-1,1):
        pts=[((j-4.5)*3.629,37.27*side) for j in range(10)]
        pts.extend([(16.338*side,3.737*(j-9)) for j in range(19)])
        for x,y in pts:
            _flutes(g,x,y,3.994,17.886,.924,GRANITE,16)
            for j in range(10):
                a=tau*j/10
                q=(x+.883*cos(a),y+.883*sin(a),17.988)
                b=(x+1.205*cos(a),y+1.205*sin(a),18.965)
                g.beam(q,b,.045,'Lime2',5,.167)
            g.cyl(x,y,18.968,1.222,.103,BRASS,14)
    for i in range(4):
        k=len(g.v)
        if i%2==0:
            _elaborate_eaves(g,36.18,39.075,31)
            _tympanum(g,i==2)
        else:
            _elaborate_eaves(g,79.171,17.849,65)
            # Contrasting revetment on the inner wall between deep column shadows.
            for j in range(17):
                xx=(j-8)*3.778
                g.box(xx,-12.082,9.333,3.534,.235,11.845,'Porphyry')
                g.box(xx,-12.211,10.218,3.113,.16,9.134,VEIN if j%2==0 else 'Siena')
                g.box(xx,-12.362,16.605,3.666,.217,1.028,'Cornice')
                g.box(xx,-12.38,4.105,3.731,.236,1.383,'Plinth')
        g.transform(k,yaw=i*pi*.5)
    return g

def _shrine_life():
    g=G()
    for i in range(4):
        k=len(g.v)
        if i%2==0:
            for j in range(-4,5):
                if abs(j) in (1,2,4):continue
                x=j*3.629
                _cloth(g,x,-38.04,17.713,3.588,.761,i+j,'Wine' if j==0 else 'Sail1')
        else:
            for j in (-8,-7,7,8):
                _cloth(g,(j+(.5 if j>0 else -.5))*3.737,-17.001,17.701,3.713,.721,i+j,
                       'Wine' if abs(j)==8 else 'Sail2')
        g.transform(k,yaw=i*pi/2)
    return g

def _shrine_roof(style):
    """Cover both pitched faces of the existing temple between the real ribs."""
    gen=Random(471+style)
    if style==0:colours=[TILE,'Tile4','Tile4','Tile1','Tile1',CLAY,'Tile2','Tile3']
    elif style==1:colours=['Verdigris','Verdigris',GREEN,GREEN,'Verdigris',COPPER]
    else:colours=['Tile1',CLAY,'Tile2',DARK,'Tile2','Tile2',RED]
    rib='Bronze' if style==1 else 'Tile2'
    g=G()
    rows=21 if not style else 16
    for side in (-1,1):
        for j in range(97):
            y1=-39.54+j*.813+.007
            y2=y1+.797
            tint=gen.choice(colours)
            for i in range(rows):
                x0=18.652*i/rows
                x1=18.652*(i+1)/rows
                offset=.018*gen.random()
                z0=28.283-5.65*x0/18.652+.041+offset
                z1=28.283-5.65*x1/18.652+.109+offset
                color=gen.choice(colours) if gen.random()<.573 else tint
                a=(side*x0,y1,z0);b=(side*x1,y1,z1)
                c=(side*x1,y2,z1);d=(side*x0,y2,z0)
                g.poly((a,b,c,d) if side==1 else (a,d,c,b),color)
                u=(side*x1,y1,z1-.093);v=(side*x1,y2,z1-.093)
                g.poly((b,u,v,c) if side==1 else (b,c,v,u),rib)
        for j in range(98):
            y=-39.54+j*.813
            # A soft-edged, deliberately weathered clay or bronze ridge.
            g.beam((side*18.731,y,22.731),(0,y,28.391),gen.uniform(.114,.129),rib,7,.082)
            if j%2==1:
                g.beam((side*18.581,y,22.777),(side*18.822,y,22.708),.184,
                       'Siena' if j%5 else BRASS,8,.159)
                g.beam((side*18.801,y,22.708),(side*18.871,y,22.688),.091,'Chisel',7)
        g.beam((side*18.417,-39.482,22.702),(side*18.417,39.482,22.702),.165,'Siena',8)
    for j in range(76):
        y=-39.434+j*1.038
        g.beam((0,y,28.487),(0,y+1.077,28.487),.286,
               gen.choice([rib,rib,rib,'Bronze' if style else 'Tile4']),9,.238)
    return g

def _temples(assembly,statues):
    # The western temple has more elaborate roof corners than the hillside sanctuaries.
    structures=sorted((o for o in assembly.collection.objects if o.name.startswith('Peripteral temple')),
                      key=lambda ob:ob.name)
    detail=assembly.make(_temple_craft(),'Sanctuary • panelled portico')
    drapes=assembly.make(_shrine_life(),'Sanctuary • votive cloth')
    roofs=[assembly.make(_shrine_roof(j),'Sanctuary • tile courses '+str(j+1)) for j in range(3)]
    acroteria=[assembly.make(_finial(j),'Sanctuary • carved palmette '+str(j+1)) for j in range(3)]
    acrote_base=G()
    acrote_base.box(0,0,.118,1.76,1.728,.302,'Plinth',.047)
    acrote_base.box(0,0,.48,1.382,1.332,.512,RED,.059)
    acrote_base.box(0,0,.766,1.579,1.564,.184,'Marble',.041)
    pedestal=assembly.make(acrote_base,'Sanctuary • corner plinth')
    for num,o in enumerate(structures):
        x,y,z=o.location
        yaw=o.rotation_euler.z
        sc=o.scale.x
        hero=abs(x+218)<1 and abs(y)<1
        style=0 if hero else (2,1,0,2,0,1,2)[num%7]
        def place(mesh,title,pos=(0.,0.,0.),heading=0.,size=1.):
            a,b,c=pos
            pt=(x+sc*(a*cos(yaw)-b*sin(yaw)),y+sc*(a*sin(yaw)+b*cos(yaw)),z+sc*c)
            return assembly.put(mesh,title,pt,yaw+heading,(size*sc,)*3)
        portico=place(detail,'Sanctuary • dressed stone')
        # Vary the shaft and frieze without duplicating any high-density mesh.
        tone=(GRANITE,'Lime4','Lime1',VEIN,'Plinth','Lime2','Siena')[num%7]
        swaps={GRANITE:tone,RED:(RED,'Porphyry',BLUE)[style]}
        for slot in portico.material_slots:
            if slot.material.name in swaps:
                m=swaps[slot.material.name]
                if m!=slot.material.name:
                    slot.link='OBJECT'
                    slot.material=materials[m]
        place(roofs[style],'Sanctuary • roof')
        if hero or num%3==2:place(drapes,'Sanctuary • fabric')
        for side in (-1,1):
            rot=pi if side>0 else 0
            place(acroteria[style],'Sanctuary • crown',(0,side*38.827,28.498),rot,1.517 if hero else 1.17)
            for hand in (-1,1):
                p=hand*16.688,side*38.635,23.317
                place(pedestal,'Sanctuary • corner plinth',p,rot)
                loc=p[0],p[1],p[2]+.852
                if hero and statues:
                    place(statues[(int(hand>0)+2*int(side>0))%len(statues)],'Sanctuary • rooftop figure',
                          loc,rot+hand*side*.319,1.089)
                else:
                    place(acroteria[(style+1)%3],'Sanctuary • corner crest',loc,rot,.781+.079*(num%3))
    return len(structures)

def _forum_walk():
    """Covered side walk with a new inner line of supports, to fit the court."""
    g=G()
    for i in range(40):
        x=-73+3.737*i
        g.box(x,35.187,.23,1.247,1.247,.472,'Plinth',.02)
        g.lathe(x,35.187,.429,[(0,.598),(.171,.604),(.363,.445),
                       (9.166,.379),(9.287,.49),(9.475,.546),(9.612,.612)],VEIN,12)
        g.box(x,35.187,10.147,1.316,1.275,.392,'Cornice')
        if i in (0,1,7,12,16,24,29,33,38):
            _cloth(g,x+1.86,34.941,9.663,3.74,.677,.5*i,'Sail3' if i%2 else 'Wine')
    g.box(0,35.187,10.827,149,2.44,1.12,'Lime3')
    g.box(0,35.187,11.563,149.5,2.97,.41,RED)
    for side in (-1,1):
        y=37.351+side*3.856
        g.box(0,y-side*.336,11.569,150.344,.671,.385,'Cornice')
        g.box(0,y-side*.124,11.86,150.677,.507,.206,'Siena')
        for i in range(116):
            x=-74.298+1.292*i
            g.box(x,y-side*.167,11.279,.438,.552,.312,'Marble')
        for i in range(220):
            x=-75.317+.68471*i
            y0=37.351
            pts=[(x,y0,13.07),(x+.685,y0,13.07),(x+.685,y,11.916),(x,y,11.916)]
            g.poly(pts if side==1 else pts[::-1],('Tile4','Tile2',TILE,'Tile1')[(i+int(i/7))%4])
            g.beam((x,y0,13.11),(x,y,11.968),.092,'Tile2' if i%6 else 'Tile1',5)
        i0=len(g.v)
        g.prism([(-3.864,11.694),(3.864,11.694),(0,13.086)],-.181,.164,RED)
        for h in (-1,1):g.beam((3.864*h,0,11.886),(0,0,13.174),.216,'Cornice',6)
        g.transform(i0,(side*75.317,37.351,0),side*pi*.5)
    g.beam((-75.434,37.351,13.179),(75.434,37.351,13.179),.203,'Tile3',9)
    return g

def _forecourt(assembly,statues):
    forum=bpy.data.objects.get('Forum precinct')
    if not forum:return
    g=G()
    for x in (-55.13,55.13):
        for y in (-27.11,27.11):
            for z,w,h,m in ((.202,3.652,.27,'Lime3'),(.509,3.32,.391,'Marble'),
                            (.816,2.951,.282,'Plinth'),(1.859,2.745,1.919,RED),
                            (2.807,2.894,.201,'Siena'),(3.018,3.207,.229,'Cornice')):
                g.box(x,y,z,w,w,h,m,.044)
            if statues:
                idx=int(x>0)+int(y>0)*2
                loc=V(forum.location)+V((x,y,3.126))
                assembly.put(statues[idx%len(statues)],'Sacred terrace • figure',loc,(-1 if y>0 else 1)*.579,(1.52,)*3)
    assembly.put(assembly.make(g,'Sacred terrace • offerings'),'Sacred terrace • pedestals',forum.location)
    wing=assembly.make(_forum_walk(),'Sacred terrace • covered outer walk')
    for a in (0.,pi):
        assembly.put(wing,'Sacred terrace • colonnade',forum.location,a)

def _light(g,x,y,z,r,h,panes=3):
    """High round-headed opening with deep marble jambs and bronze muntins.

    The centre of the semicircle is at z. The base is z-h on an existing wall.
    """
    base=z-h
    front=y-.159
    m='Marble'
    if h>.02:
        g.box(x,y-.07,z-h*.5,2*r,.189,h,BLUE)
        for side in (-1,1):
            g.box(x+side*(r+.138),y-.196,z-h*.5,.293,.48,h,m)
            g.box(x+side*(r+.144),y-.222,z-.073,.526,.589,.261,'Siena')
        for s1 in range(1,1+int(h/1.364)):
            g.box(x,front-.05,base+h*s1/(1+int(h/1.364)),2*r,.169,.107,'Bronze')
    else:
        g.box(x,y-.203,z-.149,2*r+.323,.382,.338,BLUE)
    arc=[(x+r*cos(pi*j/22),front,z+r*sin(pi*j/22)) for j in range(23)]
    g.poly(arc,BLUE)
    _arc(g,x,y-.388,z,r-.009,.239,.437,m,21)
    _arc(g,x,y-.506,z,r+.226,.122,.439,'Siena',21)
    _arc(g,x,y-.246,z,r-.063,.139,.174,BRASS,20)
    g.box(x,y-.287,z,2*r+.394,.528,.163,'Cornice')
    if h>.02:g.box(x,y-.301,base,2*r+.749,.833,.24,'Cornice')
    for j in range(1,panes):
        px=r*(2*j/panes-1)
        high=h+sqrt(max(0.,r*r-px*px))
        heavy=(j*3)%panes==0
        g.box(x+px,front-.093,base+.5*high,.14 if heavy else .069,
              .317 if heavy else .18,high,m if heavy else 'Bronze')
    for side in (-1,1):
        for level in (.33,.663):
            xt=r*sqrt(1-level*level)
            g.box(x+side*xt*.5,front-.04,z+level*r,xt,.12,.099,'Bronze')
    g.box(x,y-.361,z+r+.159,.643,.522,.517,'Lime2',.029)

def _drum(g):
    # Existing thirty-six-sided masonry base, each bay given a recessed field.
    m=36
    for j in range(m):
        k=len(g.v)
        y=-17.73
        g.box(0,y-.046,23.834,2.966,.262,3.588,'Lime4' if j%5 else 'Lime3')
        g.box(1.465,y-.206,23.924,.377,.693,3.28,'Cornice')
        g.box(1.465,y-.277,25.32,.587,.83,.311,'Siena')
        if j%3!=1:
            g.box(0,y-.274,23.868,1.725,.223,1.868,GRANITE)
            g.box(0,y-.402,23.897,1.476,.127,1.597,'Aperture')
            for offset in (-.497,0,.497):
                g.box(offset,y-.51,23.897,.084,.173,1.641,'Bronze')
            g.box(0,y-.535,23.876,1.531,.142,.094,'Bronze')
            for sign in (-1,1):g.box(0,y-.416,23.869+sign*.94,2.053,.534,.183,'Marble')
        else:
            g.box(0,y-.19,23.83,2.177,.245,2.157,RED)
            _sundisc(g,0,y-.357,23.875,.801,'Siena')
        g.transform(k,yaw=(j+.5)*tau/m+pi/2)
    for z,r,h,mt in ((21.989,18.403,.247,'Plinth'),(22.21,18.117,.202,'Cornice'),
                     (22.419,18.113,.117,RED),(25.535,18.258,.241,'Lime4'),
                     (25.756,18.548,.258,'Marble'),(25.977,18.621,.218,BRASS),
                     (26.143,18.349,.187,'Plinth')):
        g.cyl(0,0,z,r,h,mt,72)

def _dome():
    """Overlapping metal plates over the domes of the thermal halls."""
    g=G();rng=Random(8781)
    _drum(g)
    # End points of the four slopes match the underlying stone shell.
    courses=[(26.236,18.117),(27.5,17.063),(31.3,12.463),(33.4,6.615),(34.1,.865)]
    rings=[]
    for i,sub in enumerate((2,6,6,5)):
        z0,r0=courses[i];z1,r1=courses[i+1]
        for j in range(sub):
            t=j/sub
            rings.append((z0+(z1-z0)*t,r0+(r1-r0)*t))
    rings.append(courses[-1])
    for j in range(44):
        m=rng.choice([GREEN,GREEN,'Verdigris','Verdigris',COPPER,'Verdigris'])
        a0=tau*j/44
        a1=tau*(j+1)/44
        def pos(a,r,z):return r*cos(a),r*sin(a),z
        for row in range(len(rings)-1):
            z0,r0=rings[row];z1,r1=rings[row+1]
            lift=rng.uniform(.028,.057)
            mat=m if rng.random()<.681 else rng.choice([GREEN,'Verdigris',COPPER])
            # Slight kick of the lower edge gives metalwork a fine cast shadow.
            strip=[[(a0,r0+.031,z0+lift),(a1,r0+.031,z0+lift)],
                   [(a0,r1,z1+.009),(a1,r1,z1+.009)]]
            p0,p1=[pos(*q) for q in strip[0]];p2,p3=[pos(*q) for q in strip[1]]
            g.poly([p0,p1,p3,p2],mat)
            g.poly([pos(a0,r0,z0),pos(a1,r0,z0),p1,p0],COPPER)
        g.wire([pos(a0,r+.069,z+.133) for z,r in courses],
               lambda i:(.139-.017*i) if j%2==0 else .058,BRASS if j%11==0 else COPPER,7,True)
        if j%2==0:
            g.ball(*pos(a0,17.11,27.67),.177,.177,.172,'Bronze',8,5)
    for z,r,m in ((26.271,18.213,BRASS),(27.596,17.107,COPPER),(31.407,12.487,COPPER),
                  (33.51,6.646,BRASS)):
        g.wire([(r*cos(i*tau/44),r*sin(i*tau/44),z) for i in range(45)],.091,m,6)
    # Everted bronze lip at the central skylight. The old dome closes under it.
    g.lathe(0,0,33.928,[(0.,2.55),(.326,2.618),(.445,2.34),(.683,2.32),(.84,2.512),
                      (.924,2.523),(1.017,2.204),(1.019,1.749),(.884,1.742),(.578,1.806)],'Bronze',40,True,False)
    g.cyl(0,0,34.41,1.815,.121,'Aperture',40)
    g.wire([(2.511*cos(i*tau/40),2.511*sin(i*tau/40),34.863) for i in range(41)],.082,BRASS,6)
    return g

def _bath_hall():
    g=G()
    for edge in range(4):
        k=len(g.v)
        # Wing is rectangular. Original columned fronts on the short ends.
        broad=edge%2==1
        y=-19.5 if broad else -22.5
        if not broad:
            for j in range(9):
                x=(j-4)*4.28
                _light(g,x,y,15.92,1.097,7.83)
                _flutes(g,x,-23.9,5.917,19.032,.72,GRANITE,14)
            for i in (-4,-3,2,3):
                _cloth(g,(i+.5)*4.28,-24.313,18.859,4.274,.823,i,'Sail3' if i%2 else 'Wine')
        else:
            for j in range(-3,4):
                x=6.273*j
                _light(g,x,y,14.4,2.146,6.18,6)
                g.box(x,y-.313,6.508,4.756,.764,1.851,'Plinth')
                g.box(x,y-.759,6.555,4.163,.223,1.531,VEIN if j%2 else 'Siena')
            for j in range(-4,4):
                x=(j+.5)*6.174
                g.box(x,y-.253,11.948,1.057,.922,13.933,GRANITE,.049)
                for z,w,d,h,mt in ((5.485,1.485,1.438,1.039,'Plinth'),(6.309,1.291,1.364,.406,'Siena'),
                                   (18.476,1.219,1.355,.377,'Siena'),(18.943,1.557,1.393,.554,'Cornice')):
                    g.box(x,y-.318,z,w,d,h,mt)
        out=y-1.071 if broad else y-3.17
        if broad:g.box(0,-19.896,20.511,51.271,1.261,2.218,GRANITE)
        for h,d,w,m in ((19.463,.367,.351,'Siena'),(19.744,.367,.226,'Marble'),
                         (20.261,.187,.708,RED),(20.746,.481,.328,'Lime2'),(21.3,.723,.332,'Cornice'),
                         (21.642,.873,.274,'Marble'),(21.845,.927,.16,'Siena')):
            # Long cornice turns over both projecting porches at the ends.
            half=25.813 if broad else 20.813
            g.box(0,out+d*.128,h,half*2,d,w,m)
        n=47 if broad else 38
        for i in range(n):
            x=(i+.5-n*.5)*1.062
            g.box(x,out-.182,21.082,.409,.737,.364,'Marble')
            if i%4==0:g.beam((x,out+.117,20.247),(x,out-.344,20.247),.224,BRASS,9,.132)
        g.transform(k,yaw=edge*pi*.5)
    # The projecting cornices tie into a stepped platform and lower arcade.
    for side in (-1,1):
        for j in range(-5,6):
            x=j*4.75
            # Project out of the existing podium by a few centimetres.
            k=len(g.v)
            _light(g,x,-30.,3.026,1.031,.454,3)
            g.transform(k,yaw=pi if side>0 else 0)
        g.box(0,30.083*side,4.25,54.576,.801,.286,'Siena')
        g.box(0,30.172*side,4.856,54.69,1.037,.361,'Cornice')
        for j in range(-4,5):
            x=j*6.447
            k=len(g.v)
            g.box(x,-27.12,3.013,5.925,.353,2.346,GRANITE)
            g.box(x,-27.334,3.037,5.464,.196,1.907,'Lime1')
            g.transform(k,yaw=pi*.5*side)
        g.box(27.117*side,0,4.823,.837,60.437,.371,'Cornice')
    return g

def _bath_centre():
    # A shallow pediment, a raised roof lantern and glazed upper windows.
    g=G()
    for j in range(4):
        start=len(g.v)
        narrow=(j%2==0)
        r=2.414 if narrow else 2.336
        count=7 if narrow else 9
        y=-27.5 if narrow else -21.
        for i in range(count):
            x=(i-(count-1)*.5)*5.98
            _light(g,x,y,27.21,r,2.274,6)
        for z,mt,w,h in ((24.17,'Plinth',.83,.318),(24.461,'Siena',.97,.242),
                         (30.244,RED,.981,.478),(30.785,'Cornice',1.281,.592),
                         (31.343,'Marble',1.421,.424)):
            g.box(0,y-.081,z,44.143 if narrow else 57.289,w,h,mt)
        if narrow:
            g.prism([(-21.977,31.411),(21.977,31.411),(0,36.628)],-28.984,-27.793,'Lime3')
            g.prism([(-17.53,31.923),(17.53,31.923),(0,35.836)],-29.023,-28.928,VEIN)
            _sundisc(g,0,-29.054,33.771,1.717,BRASS)
            for k in (-1,1):g.beam((21.96*k,-28.992,31.497),(0,-28.992,36.639),.322,'Marble',7)
        g.transform(start,yaw=j*pi*.5)
    for k in (-1,1):
        for j in range(90):
            y=-28.934+j*.64297
            a=(0,y,36.61);b=(21.937*k,y,31.538);c=(21.937*k,y+.643,31.538);d=(0,y+.643,36.61)
            g.poly([a,b,c,d] if k==1 else [a,d,c,b],TILE if j%4 else 'Tile1')
            g.beam((0,y,36.684),(k*22.114,y,31.591),.114,'Tile2',6)
        # Marble crossbars and recessed window panels on the original atrium.
        start=len(g.v)
        for j in range(-7,8):
            _light(g,j*4.344,-33.5,18.842,1.127,9.866)
        for z,d,h,m in ((7.73,.377,.412,'Plinth'),(8.367,.513,.474,'Siena'),
                         (21.706,.398,.531,RED),(22.221,.564,.492,'Cornice')):
            g.box(0,-34.167,z,68.85,d,h,m)
        g.transform(start,yaw=pi if k>0 else 0)
    g.beam((0,-29.232,36.726),(0,29.232,36.726),.313,'Tile2',9)
    return g

def _baths(assembly):
    obj=next((ob for ob in assembly.collection.objects if ob.name.startswith('Baths • Oppian Hill')),None)
    if obj is None:return
    rotunda=assembly.make(_bath_hall(),'Thermae • thermal windows and piers')
    bronze=assembly.make(_dome(),'Thermae • segmented bronze vault')
    main=assembly.make(_bath_centre(),'Thermae • clerestory')
    assembly.put(main,'Oppian summit • clerestory and pitched roof',obj.location)
    for sign in (-1,1):
        loc=V(obj.location)+V((68*sign,0,0))
        assembly.put(rotunda,'Oppian summit • thermal wing',loc)
        assembly.put(bronze,'Oppian summit • skylight, tiles and standing seams',loc)

def _aqueduct_span(seed):
    """Two conduits, voussoirs and impost stones over the old structural arch."""
    rng=Random(617+seed*978)
    g=G()
    spring=14.11
    red=seed in (2,4,8)
    rock=([CLAY,'Tile1',CLAY,'Tufa',CLAY,'Tufa',RED] if red
          else ['Tufa',ASH,'Tufa',DARK,'Plinth','Tufa',ASH])
    for end in (-1,1):
        k=len(g.v)
        for i in range(19):
            a=pi*(i+.022)/19
            b=pi*(i+.978)/19
            key=(i==9)
            radius=3.786-(.149 if key else 0)
            outer=4.681+rng.uniform(-.041,.033)
            pts=[(rad*cos(t),spring+rad*sin(t)) for rad,t in
                 ((radius,a),(outer,a),(outer,b),(radius,b))]
            y=-rng.uniform(.155,.269)-(.17 if key else 0)
            g.prism(pts,y,.044,ASH if key else rng.choice(rock))
            if red:
                p2=[(rad*cos(t),spring+rad*sin(t)) for rad,t in
                    ((4.711,a),(4.907,a),(4.907,b),(4.711,b))]
                g.prism(p2,-.146,.053,RED if i%7 else CLAY)
        # Masonry in the triangular areas above each load-bearing arch.
        radius=4.915 if red else 4.712
        for sign in (-1,1):
            for i in range(6):
                h0=.819*i+.023
                h1=min(.819*(i+1)-.023,4.876)
                def left(h):return sqrt(max(0.,radius*radius-h*h))
                pts=[(4.986,spring+h0),(4.986,spring+h1),
                     (left(h1),spring+h1),(left((h0+h1)/2),spring+(h0+h1)/2),
                     (left(h0),spring+h0)]
                if sign<0:pts=[(-x,z) for x,z in pts[::-1]]
                g.prism(pts,-rng.uniform(.086,.145),.032,rng.choice(rock))
        if end>0:g.transform(k,(0,3.,0),pi)
    # Dressed string courses and a shallow raised second conduit.
    for z,dep,h,m in ((19.082,3.911,.273,'Plinth'),(19.316,3.594,.181,ASH),
                      (21.377,3.996,.199,'Plinth'),(21.57,4.074,.211,ASH),
                      (22.928,3.593,.185,CLAY),(23.113,3.903,.228,'Plinth')):
        g.box(0,1.5,z,9.997,dep,h,m,.037)
    for j in range(3):
        offset=-4.998
        for i in range(4):
            w=(4.998-offset)/(4-i)+(rng.uniform(-.391,.391) if i<3 else 0.)
            g.box(offset+w*.5,1.5,19.715+j*.631,w-.02,3.53+rng.uniform(0,.134),.609,
                  rng.choice(rock),.033)
            offset+=w
    top=CLAY if seed in (2,3,7) else 'Tufa'
    g.box(0,1.5,22.276,10.006,3.212,1.331,top)
    for j in range(2):
        for i in range(6):
            x=(i-2.5)*1.6666
            m=top if rng.random()<.814 else rng.choice(rock)
            g.box(x,1.5,21.943+j*.578,1.658,3.302+.084*rng.random(),.56,m,.017)
    g.box(0,1.5,23.269,9.998,3.37,.155,'Tufa')
    if seed in (0,5):
        g.box(1.7,1.5,23.413,1.521,1.733,.182,'Plinth')
    return g

def _aqueduct_pier(seed):
    rng=Random(1301+67*seed)
    g=G()
    dark=rng.choice([DARK,'Tufa',DARK])
    paired=seed in (1,5,8,11)
    worn=seed in (2,4,8)
    patch=rng.uniform(-14.,3.)
    top=rng.uniform(2.,11.)
    layers=rng.randrange(45,57)
    base=-35.5
    h=(13.448-base)/layers
    for j in range(layers):
        z=base+h*(j+.5)
        taper=1.-j/layers
        w=2.419+.091*taper+rng.uniform(.02,.086)
        depth=3.201+.298*taper+rng.uniform(.005,.152)
        if patch<z<top and worn:
            course=rng.choice([CLAY,'Tufa','Tile1',CLAY,CLAY,CLAY])
        else:course=rng.choice([dark,'Tufa','Tufa','Tufa',DARK if j%9==2 else ASH])
        if j%4==1:
            w0=w*rng.uniform(.335,.665)
            g.box(-(w-w0)*.5,1.5,z,w0-.014,depth+.019,h-.019,course,.028)
            g.box(w0*.5,1.5,z,w-w0-.014,depth,h-.019,rng.choice(['Tufa',ASH,dark]),.027)
        else:
            g.box(0,1.5,z,w,depth,h-.02,course,.032)
        if paired and z<top:
            for side in (-1,1):
                g.box(0,1.5+side*(depth/2+.116),z,1.956+.51*taper,.59+taper*.87,h-.019,
                      CLAY if j%4!=3 else 'Tufa',.036)
    if paired:
        # Projecting buttress heads and drip mouldings for rebuilt sections.
        n=max(j for j in range(layers) if base+h*(j+.5)<top)
        level=base+h*(n+1)
        for side in (-1,1):
            p=1.5+side*1.88
            g.box(0,p,level+.049,2.473,1.341,.298,'Plinth',.047)
            g.box(0,p,level+.288,2.124,.875,.257,ASH,.026)
    for z,w,d,h,m in ((13.518,2.718,3.74,.224,DARK),
                      (13.73,2.922,3.931,.263,'Plinth'),
                      (13.957,3.078,4.142,.232,ASH),
                      (14.137,2.804,3.764,.133,'Tufa')):
        g.box(0,1.5,z,w,d,h,m,.035)
    return g

def _bridge(assembly):
    bays=sorted((o for o in assembly.collection.objects if o.name.startswith('Aqueduct')),
                key=lambda o:o.location.x)
    if not bays:return 0
    spans=[assembly.make(_aqueduct_span(i),'Specus • paired conduit '+str(i+1)) for i in range(9)]
    piers=[assembly.make(_aqueduct_pier(i),'Specus • dressed pier '+str(i+1)) for i in range(12)]
    rng=Random(728133)
    for j,o in enumerate(bays):
        # Small runs of joined repairs alternate with unpatched lengths.
        brick=(7<j%27<12 or 16<j%43<20)
        a=rng.choice([2,4,8]) if brick else rng.choice([0,1,3,5,6,7])
        p=rng.choice([2,4,5,8]) if brick else rng.randrange(len(piers))
        assembly.put(spans[a],'Claudian arcade • channel and arch blocks',o.location)
        assembly.put(piers[p],'Claudian arcade • coursed pier',V(o.location)-V((5,0,0)))
    assembly.put(piers[-1],'Claudian arcade • terminal pier',V(bays[-1].location)+V((5,0,0)))
    return len(bays)

class _Assembly:
    def __init__(self,collection):
        self.collection=layer(collection)
        self.verts=0
        self.links=0
        self.meshes=0
    def make(self,g,name):
        self.verts+=len(g.v)
        self.meshes+=1
        return g.mesh(name)
    def put(self,mesh,name,location,yaw=0.,scale=(1.,1.,1.)):
        self.links+=1
        return instance(mesh,name,self.collection.name,location,yaw,scale)

def flourish():
    """Decorate the existing temple and bath plots. Preserve their original bounds."""
    from latium import BATHS
    if GRANITE not in materials:raise RuntimeError('Run forumfinish.palette() before aerial_perspective()')
    work=_Assembly(BATHS)
    figures=[bpy.data.meshes.get('Robed marble '+str(i)) for i in range(4)]
    figures=[me for me in figures if me is not None]
    count=_temples(work,figures)
    _forecourt(work,figures)
    _baths(work)
    spans=_bridge(work)
    s['Monument carving']='Arcade masonry, covered forum walks, thermal windows, roof palmettes and paired bronze skylights.'
    s['Dressed sanctuaries']=count
    s['Dressed aqueduct spans']=spans
    s['Landmark detail vertices']=work.verts
    log('Monument detail',work.links,'placements from',work.meshes,'new meshes,',work.verts,'vertices')
    return dict(temples=count,bays=spans,meshes=work.meshes,placements=work.links,vertices=work.verts)
