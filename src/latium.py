"""Original procedural neighborhood, inspired by the topography of the valley."""
from pulvinar import *
from precinct import ridges,roof_tiles
from siting import GARDENS
import capitol
CITY='15   Insulae'
HORIZON='16   Distant hills'
TREES='17   Pine and cypress'
BATHS='18   Forum and temples'
PLAZA='19   Valley'
def terra(x,y):
    # Keep the valley at grade, then break the horizon into several crowns
    r=math.hypot(x*.915,y*1.081)
    a=1-clamp((r-125)/231)
    site=clamp(max((abs(x+221)-87)/26,(abs(y)-51)/31))
    relief=-.805+site*(1-a)*(22+13*sin(.014*x+.003*y)+6*sin(.024*y-.007*x)+5*cos(.021*y-.014*x)+10*cos(.011*y+.009*x))+clamp((r-465)/350)*(39+29*sin(x*.006)*cos(.013*y)+11*sin(x*.027+y*.0043)+3.9*cos(x*.14-y*.064)+2.1*sin(.21*x+.115*y))
    # Blend the meadow into the foot of the first distant ridge before
    # reaching the edge of the survey grid. Avoid a vertical cliff edge.
    falling=clamp((max(abs(x),abs(y))-949.)/157.)
    relief=mix(relief,-23.,falling*falling*(3-2*falling))
    return capitol.ground(x,y,relief)
def hills():
    g=G();N=124
    g.patch([[(x,y,terra(x,y)-clamp((math.hypot(x,y)-177)/110)*2.1-.041) for x in range(-N*9,(N+1)*9,9)] for y in range(-N*9,(N+1)*9,9)],'Valley meadow',sm=True)
    ridges(g)
    g.obj('Latium • the valley and distant ridges',HORIZON)
def platea():
    random.seed(1358);g=G()
    g.rim(A-4,B-4,-1.37,60,.553,'Road1',256)
    for j in range(26):
        r=2.576+j*1.062
        n=round((W*80+tau*r)/1.726)
        start=U(0,.01)
        for k in range(n):
            gap=.000077
            a=start+tau*k/n;b=start+tau*(k+1)/n
            if j in [5,6,13,22]:m='Plinth' if j!=13 else 'Basalt'
            else:m=choice(['Road0','Road1','Road1','Road2','Road2','Road3','Road4'])
            dc=U(.003,.011)
            g.rim(A+r,B+r,-.893,1.049,.101+dc,m,1,a+gap,b-gap)
    g.obj('Platea • travertine setts',PLAZA)
    g=G()
    for j,a in enumerate(evenly(A+18,B+18,160)[:-1]):
        if j%40 in (0,1,39):continue
        i=len(g.v)
        g.box(0,0,.796,.764,.673,1.586,'Plinth',.052)
        g.box(0,0,1.651,.769,.685,.168,'Lime3',.041)
        g.box(0,0,.97,.817,.701,.103,'Bronze')
        g.lathe(0,0,1.714,[(0,.163),(.051,.146),(.091,.077)],'Copper',12)
        g.wire([(.17*sin(t),.042*sin(2*t),1.897-.17*cos(t)) for t in np.linspace(0,tau,29)],.033,'Bronze',7)
        for sign in (-1,1):
            for h in (.64,1.293):
                g.box(sign*.375,0,h,.037,.175,.164,'Chisel',.008)
                g.beam((.371*sign,0,h),(.426*sign,0,h),.066,'Bronze',8)
        g.transform(i,offset(a,-.75,18.3),tangent(a))
    g.obj('Outer line of cippi',PLAZA)
    for i,angle in enumerate([0,pi/2,pi,-pi/2]):
        g=G()
        for q in range(3):
            g.box(0,155+q*99,-.911,11,101,.254,'Road3')
            for k in (-1,1):g.box(k*5.79,155+q*99,-.84,.591,99,.274,'Road1')
        g.obj('Road from the valley',PLAZA,yaw=angle)
from routes import streetcrowd
def villa(width,depth,floors,detail):
    g=G()
    m='Stucco'+str(I(0,7));roof='Tile'+str(I(0,5))
    h=3.459*floors+.39;w=width*.5;d=depth*.5
    g.box(0,0,(h-5)*.5,width,depth,h+5,m)
    g.box(0,0,h-.107,width+.48,depth+.48,.285,'Lime4')
    g.box(0,0,1.54,width+.076,depth+.076,3.291,choice(['Tufa','Cinnabar','Stucco1','Tufa','Plinth']))
    pitch=U(.25,.467)*min(w,d)
    ridge=w-min(.69*w,d)
    for sign in (-1,1):
        g.poly([(-w-.429,sign*(d+.428),h+.176),(w+.429,sign*(d+.428),h+.176),(ridge,0,h+pitch),(-ridge,0,h+pitch)],roof)
        g.poly([(sign*(w+.429),-d-.428,h+.176),(sign*(w+.429),d+.428,h+.176),(sign*ridge,0,h+pitch)],roof)
        if detail:
            for k in (-1,1):
                g.beam((sign*(w+.429),k*(d+.428),h+.176),(sign*ridge,0,h+pitch),.159,'Tile4',6)
                g.beam((sign*w,k*(d+.195),h-.274),(-sign*w,k*(d+.195),h-.274),.114,'Umber',4)
    g.covering=roof_tiles(g,w,d,ridge,h,pitch,roof) if detail else 0
    g.beam((-ridge,0,h+pitch),(ridge,0,h+pitch),.148,'Tile4',7)
    for face in range(4):
        idx=len(g.v);w0,d0=(w,d) if face%2==0 else (d,w)
        cnt=round(w0/.153*.131*1.054)
        for f in range(floors):
            ht=f*3.459
            if detail:g.box(0,-d0-.113,ht+3.379,2*w0+.155,.341,.142,'Plinth')
            if f and R()<.369 and detail:
                g.box(0,-d0-.581,ht+.172,2*w0+.2,1.416,.24,'Oak')
                g.box(0,-d0-1.153,ht+1.236,2*w0+.2,.097,.152,'Umber')
                for i in range(2*cnt+1):g.box((i-cnt)*w0/cnt,-d0-1.151,ht+.667,.081,.087,1.137,'Oak')
            for i in range(cnt):
                x=(2*(i+.5)/cnt-1)*w0
                height=1.485 if f else 2.71
                a0=ht+(1.009 if f else 0)
                wd=.856 if f else 1.674
                g.box(x,-d0-.024,a0+height*.5,wd,.11,height,'Aperture' if R()<.78 else 'Oak')
                if detail:
                    g.box(x,-d0-.121,a0+height,wd+.43,.235,.159,'Lime3')
                    g.box(x,-d0-.118,a0,wd+.216,.225,.129,'Lime4')
                    if f:
                        for k in [-1,1]:
                            if R()<.631:g.box(x+k*.597,-d0-.121,a0+height*.5,.377,.108,height,choice(['Oak','Umber','Green marble']))
                    elif R()<.671:
                        g.poly([(x-1.013,-d0,a0+height),(x+1.013,-d0,a0+height),(x+1.003,-d0-1.57,a0+height-.385),(x-1.003,-d0-1.578,a0+height-.385)],choice(['Sail0','Saffron','Wine','Sail2']))
        g.transform(idx,yaw=face*pi*.5)
    return g
def district():
    random.seed(4972)
    log('District • tile roofs, stucco, shutters and balconies')
    templates=[]
    for j in range(38):
        width=U(10.21,17.963)
        depth=U(8.13,13.027)
        floors=choice([1,2,2,2,3,3,3,3,4,5])
        house=villa(width,depth,floors,j<18)
        mesh=house.mesh('Insula '+str(j))
        mesh['Roof tiles']=house.covering
        mesh['Roof footprint']=(width/2+.563,depth/2+.563)
        templates.append((mesh,width,depth))
    def exclude(x,y):
        if (x/132)**2+(y/113)**2<1:return True
        if abs(x+215)<87 and abs(y)<69:return True
        if abs(x-194)<67 and abs(y-90)<41:return True
        if abs(y-216)<76 and abs(x)<125:return True
        if abs(x-68)<55 and abs(y+177)<42:return True
        if abs(y+249)<12:return True
        return False
    count=0
    for row in range(-30,31):
        yy=row*17.229+U(-1,1)
        if row==0:continue
        for sign in [-1,1]:
            x0=12+R()*5
            yaw=U(-.122,.122)
            while x0<594:
                d=math.hypot(yy,x0)
                if d>599:break
                if R()<.154:yaw=U(-.21,.21)
                idx=I(0,17) if d<240 else I(18,37)
                mesh,w,h=templates[idx]
                x=sign*(x0+w/2)
                y=yy+U(-1,1)+sin(x*.037)*3.856
                if not exclude(x,y) and R()>.163:
                    sc=U(.902,1.072)
                    instance(mesh,'Insula',CITY,(x,y,terra(x,y)),yaw,(1,1,sc))
                    count+=1
                x0+=w+U(.34,2.214)+(U(6.6,10.433) if R()<.139 else 0)
    log(count,'insulae')
def cypress():
    g=G();h=U(11,19)
    g.cyl(0,0,-1,.214,1+h*.83,'Oak',6,.087)
    rows=[]
    for i in range(17):
        z=h*(.128+.882*i/16)
        r=(sin(pi*i/16)**.524)*(1.276-i*.035)
        row=[]
        for j in range(12):
            a=tau*j/12;r1=r*U(.773,1.24)
            row.append((r1*cos(a)+.11*sin(z*.631),r1*sin(a),z+U(-.251,.25)))
        rows.append(row)
    g.patch(rows,'Pine1',True,True,True)
    sprigs=random.Random(434+round(h*130))
    for i in range(876):
        a=tau*R();t=R()
        q=polar(a,(1.338-t*.556)*(sin(t*pi))**.52,h*(.115+t*.896))
        tip=q+Z*U(.22,.663)+polar(a,U(.12,.334))
        rad=U(.098,.245)
        tint='Pine'+str(choice([0,1,2,3,5,6]))
        g.beam(q-Z*.39,tip,rad*.787,tint,5,.021,True,False)
        for k in (-1,1):
            b=q.lerp(tip,sprigs.uniform(.098,.71))
            v=b+polar(a+k*.872,sprigs.uniform(.072,.253),sprigs.uniform(.144,.481))
            g.beam(b-Z*.114,v,rad*.419,tint,4,.013,True,False)
    return g
def pine():
    g=G()
    h=U(8,15);p=V((U(-.81,.81),U(-.81,.81),h*.677))
    sprigs=random.Random(131+round(17*h))
    g.beam((0,0,-1),p,.454,'Umber',8,.211)
    for i in range(14):
        a=2.4*i;d=U(1.42,5.981)
        b=polar(a,d*.523,h*.78-d*.176);c=polar(a+.009,d,h-d*.29)
        g.beam(p,b,.211,'Umber',6,.131)
        g.beam(b,c,.147,'Umber',5,.089)
        for j in range(5):
            q=c+polar(j*2.45,U(.81,1.725),U(-.324,.424))
            r=U(.895,1.556)
            g.beam(b*.31+c*.69,q,.061,'Umber',4,.026)
            rows=[]
            for h1,r1 in [(-.693,.37),(-.326,1),(.266,.994),(.67,.567),(.885,.13)]:
                rows.append([tuple(q+polar(k*tau/7+j,r*r1*U(.711,1.239),h1+U(-.231,.233))) for k in range(7)])
            k=choice([0,0,1,2,3,3,4,5])
            g.patch(rows,lambda i,j:'Pine'+str(5 if j<=1 else k),True,True,True)
            for j1 in range(29):
                v=polar(j1*2.39,r*U(.7,1.35),U(-.45,.9))
                v2=v.normalized()
                rad=U(.14,.41)
                tint='Pine'+str(choice([1,2,3,4,k,k]))
                g.beam(q+v*.661,q+v*1.123,rad*.758,tint,6,.086,True,False)
                # Finer tufts break up the hard boundary of the umbrella canopy.
                for k1 in range(6):
                    a0=k1*2.396+.319*j1
                    pt=q+v*sprigs.uniform(.919,1.121)+polar(a0,rad*.579,sprigs.uniform(-.126,.133))
                    fan=polar(a0+pi/2,sprigs.uniform(.041,.124))
                    end=pt+v2*sprigs.uniform(.106,.296)+polar(a0,.159,sprigs.uniform(.011,.141))
                    g.poly([pt-fan,pt+fan,end+fan*.32,end-fan*.33],tint)
                    g.poly([pt-Z*.126,pt+Z*.069,end-Z*.013],tint)
    return g
def gardens():
    random.seed(4400)
    templates=[cypress().mesh('Cypress') for i in range(5)]+[pine().mesh('Umbrella pine') for i in range(4)]
    def place(x,y,k=None,sc=None):
        k=I(0,8) if k is None else k
        sc=sc or U(.674,1.398)
        instance(templates[k],'Cupressus' if k<5 else 'Pinus',TREES,(x,y,terra(x,y)-.25),tau*R(),(sc,sc,sc))
    for j in range(746):
        a=R()*tau;r=U(137,418)
        x,y=r*cos(a),r*sin(a)
        if abs(y+249)<14 or abs(x)<8 or abs(y)<7:continue
        if (abs(x+221)<85 and abs(y)<59) or (abs(y-227)<74 and abs(x)<117):continue
        for i in range(I(1,3)):place(x+U(-4,4),y+U(-4,4))
    for j in range(23):
        angle=tau*(j+.41)/23
        if cos(angle)<-.817 or abs(sin(2*angle))<.254:continue
        if abs(cos(angle))<.092:continue
        p=offset(angle,0,35)
        for k in range(3):place(p.x+U(-3.85,3.85),p.y+U(-4.3,4.3),I(5,8) if k==1 else I(0,4))
    for i in range(56):
        x=U(-280,-174);y=choice([-1,1])*U(52,68)
        place(x,y,I(5,8))
    for sign in [1,-1]:
        for j in range(12):place(-139-j*12,sign*49,I(0,4),.974)
def peripteros():
    g=G()
    g.box(0,0,-9.6,41.07,85.01,19.61,'Plinth')
    for j in range(11):g.box(0,0,.19+j*.257,41.4-j*.634,85.3-j*.626,.426,'Lime2')
    g.box(0,0,10.21,24,66.605,15.92,'Siena')
    for sign in [-1,1]:
        for j in range(10):
            x=(j-4.5)*3.629
            column(g,x,sign*37.27,2.83,16.913,2,.924,'Marble',False,'Marble')
        for j in range(19):column(g,sign*16.338,3.737*(j-9),2.83,16.913,2,.924,'Marble',False,'Marble')
        g.box(0,sign*33.22,8.209,5.481,.58,11.816,'Copper')
    for z,ht,d,m in [(20.031,.714,.22,'Cornice'),(20.64,.627,.474,'Marble'),(21.241,.77,.344,'Porphyry'),(21.922,.671,.787,'Cornice'),(22.423,.38,.882,'Plinth')]:
        g.box(0,0,z,35.157+d,77.71+d,ht,m)
    for sign in [-1,1]:
        g.prism([(-18,22.633),(18,22.633),(0,28.023)],sign*39.177-.167,sign*39.177+.167,'Lime2')
        g.poly([(sign*18.652,-39.55,22.633),(sign*18.652,39.55,22.633),(0,39.55,28.283),(0,-39.55,28.283)],'Tile2')
        for j in range(98):
            g.beam((sign*18.652,-39.54+j*.813,22.671),(0,-39.54+j*.813,28.27),.122,'Tile4',5)
        for sign2 in [-1,1]:
            g.beam((sign*18.631,sign2*39.553,22.69),(0,sign2*39.553,28.317),.392,'Cornice',6)
            g.beam((sign*18.631,sign2*39.553,23.041),(0,sign2*39.553,28.682),.211,'Gilt',6)
    eagle(g,0,-39.418,24.397,2.362)
    return g
def monuments():
    g=peripteros().mesh('Temple of Venus and Roma')
    for x,y,yaw,sc in [(-218,0,pi/2,1),(-104,319,.14,.876),(102,-173,-pi/2,.661),(199,91,-pi/2,.737),(-320,-163,-.43,.836),(-91,-353,0,1.124),(302,305,.14,1.34)]:
        instance(g,'Peripteral temple',BATHS,(x,y,terra(x,y)+.036),yaw,(sc,)*3)
    g=G();g.box(0,0,-1.014,153,87,2.179,'Road1')
    for sign in (-1,1):
        for i in range(40):
            column(g,-73+3.737*i,39.521*sign,0,10.321,1,.517,'Cornice',False)
        g.box(0,sign*39.521,10.827,149,2.44,1.12,'Lime3')
        g.box(0,sign*39.521,11.552,149.5,2.91,.39,'Tile3')
    g.obj('Forum precinct',BATHS,(-221,0,-.806))
    g=G()
    for sign in [-1,1]:
        g.box(sign*68,0,1,54,60,8,'Stucco4')
        g.box(sign*68,0,-10,54,60,21,'Plinth')
        for side in (-1,1):
            for k in range(9):
                x=sign*68+(k-4)*4.28
                column(g,x,side*23.9,5,15,0,.72,'Cornice',False)
                g.box(x,side*22.47,12,2.113,.26,7.89,'Aperture')
            g.box(sign*68,side*23.9,20.309,39,3.8,1.68,'Cornice')
        g.box(sign*68,0,12,39,45,19,'Lime0')
        g.box(sign*68,0,21.469,41,46,1,'Cornice')
        g.cyl(sign*68,0,21.917,17.772,4.107,'Lime2',36)
        g.lathe(sign*68,0,25.9,[(0,18.2),(1.6,16.9),(5.4,12.3),(7.5,6.451),(8.2,.7)],'Verdigris',44)
        for j in range(2):
            for i in range(29):column(g,(i-14)*3.35,sign*(42+j*4),1.01,12,0,.531,'Lime4',False)
            g.box(0,sign*(42+j*4),13.662,100,2.25,1.743,'Cornice')
        g.box(0,sign*44,14.675,101,8,.643,'Tile3')
    g.box(0,0,-10,193,101,25,'Plinth')
    g.box(0,0,12,69,67,21,'Lime3')
    for sign in (-1,1):
        for i in range(-7,8):
            g.box(i*4.344,sign*33.57,14.01,2.179,.179,10.076,'Aperture')
            column(g,i*4.344-2.139,sign*33.861,6,16.079,1,.913,'Cornice',False)
    g.box(0,0,23,71,69,2,'Cornice')
    g.box(0,0,27,42,55,7,'Stucco7')
    g.box(0,0,31,44,58,1,'Tile4')
    g.obj('Baths • Oppian Hill',BATHS,(0,231,15))
    # Receding arcaded aqueduct
    g=G();arch(g,10.055,-37,14.11,3.807,.768,19.249,3,0,'Tufa',False)
    g.box(0,1.54,20.23,10.09,3.383,2.199,'Tufa')
    g.box(0,1.54,21.39,10.09,3.782,.284,'Plinth')
    g.box(0,1.54,19.15,10.07,3.724,.284,'Plinth')
    m=g.mesh('Aqua Claudia • bay')
    for i in range(-53,54):instance(m,'Aqueduct',BATHS,(i*10,-249,30.77))
    # Landmark beside the western threshold
    g=G()
    for i in range(5):g.box(0,0,i*.264-.138,12-i*.68,12-i*.68,.48,'Marble')
    g.box(0,0,4.367,7.352,7.352,7.636,'Lime2')
    g.box(0,0,8.04,8.186,8.186,.97,'Cornice')
    g.add(statue(3,'Bronze'),(0,0,8.51),0,9.28)
    for j in range(11):
        a=pi*j/10
        g.beam((-.33+2*cos(a),0,30.692+2*sin(a)),(-.33+3.55*cos(a),0,30.692+3.55*sin(a)),.313,'Gold',7,.028)
    g.obj('Colossus • robed allegory',BATHS,(-126,32,-.69),1.481)

def city():
    hills();platea();district();gardens();monuments();streetcrowd()
    capitol.precinct()
    log('The valley is ready')

def market():
    random.seed(1344)
    stalls=[]
    for i in range(7):
        g=G();m=choice(['Wine','Saffron','Sail2','Sail1','Sail3','Crimson'])
        for sign in (-1,1):
            for d in (-1.077,1.077):
                x=sign*1.859
                g.cyl(x,d,-.128,.074,2.911,'Oak',7)
                g.cyl(x,d,2.691,.084,.162,'Bronze',8)
                g.box(x,d,.124,.244,.244,.253,'Umber')
            g.beam((sign*1.861,-1.082,2.725),(sign*1.861,1.088,2.725),.072,'Oak',7)
            g.beam((-1.873,sign*1.08,2.722),(1.872,sign*1.08,2.722),.068,'Oak',6)
        g.beam((-1.991,0,3.149),(1.991,0,3.149),.081,'Oak',7)
        g.box(0,-.741,.535,3.417,.597,.923,'Oak')
        for k in range(12):
            g.box((k-5.5)*.274,-1.065,.511,.262,.074,.942,choice(['Oak','Umber']))
        for k in range(9):
            x=(k-4)*.459
            col=m if k%2==0 else 'Sail0'
            g.patch([[(x+dx,y,z-.079*cos(x*.819)) for dx in [-.229,.229]] for y,z in [(-1.32,2.39),(-1.32,2.652),(-.58,2.872),(0,3.227),(.7,2.826),(1.334,2.657),(1.334,2.39)]],col,sm=True)
        for k in range(4):
            x=(k-1.5)*.756
            g.box(x,-.758,1.058,.684,.511,.19,'Umber')
            col=choice(['Pine4','Crimson','Saffron','Cornice','Siena'])
            for l in range(7):
                g.ball(x+U(-.23,.23),U(-.885,-.613),U(1.151,1.254),.098,.091,.087,col,5,3)
        for k in range(3):
            x=2.133+U(0,.61);y=U(-1,1)
            g.lathe(x,y,0,[(0,.094),(.416,.236),(.555,.232),(.671,.128),(.738,.099),(.761,.147),(.792,.139)],choice(['Tile3','Siena','Plinth']),9)
        for j in range(2):
            actor,_,_=person(True,True,False)
            g.add(actor,(j-1,-.114,.011),U(-.46,.46))
        stalls.append(g.mesh('Market velum '+str(i)))
    for i,a in enumerate(evenly(A+30,B+30,128)[:-1]):
        if abs(sin(a*2))<.227 or (cos(a)<-.45 and abs(sin(a))<.54):continue
        if sin(a)<-.848 and cos(a)>.28:continue
        if i%7 in (2,6) or R()<.37:continue
        p=offset(a,-.761,29.469+U(-.261,.317))
        instance(choice(stalls),'Merchants',PLAZA,p,tangent(a)+pi+U(-.138,.161))
    g=G()
    for i in range(104):
        a=tau*i/104
        if abs(sin(a*2))<.172 or (cos(a)<-.45 and abs(sin(a))<.591) or R()<.482:continue
        q=offset(a,-.758,42+R()*7)
        start=len(g.v)
        g.box(0,0,.544,6.533,8.05,1.346,'Tufa',.12)
        g.box(0,0,1.241,6.73,8.21,.211,'Cornice',.085)
        g.box(0,0,1.376,6.076,7.597,.102,'Hill2')
        p=V((q.x,q.y,terra(q.x,q.y)))
        GARDENS.append((p.x,p.y,3.889,4.773,tangent(a)))
        g.transform(start,p,tangent(a))
        for k in range(3):
            ob=next(o for o in layer(TREES).objects if o.name.startswith('Cupressus'))
            v=U(.673,.943)
            instance(ob.data,'Garden',TREES,(q.x+U(-2,2),q.y+U(-2,2),p.z+1.348),tau*R(),(v,v,v))
    g.obj('Terraced planting',PLAZA)
