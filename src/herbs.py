"""Low shrubs, flowers, dry verge grasses, tumbled pebbles and trailing ivy."""
from romans import *
from siting import GARDENS,Atlas,Plot,buildings,roofbox

def leaf(g,start,a,span,width,lift,col):
    # A folded lanceolate leaf, its ridge curved down at the tip.
    run=polar(a,span,lift)
    delta=polar(a+pi/2,width)
    mid=start+run*.435+Z*(span*.146)
    apex=start+run
    rib=mid+Z*(width*.47)
    g.poly([start,mid-delta,apex,rib],col)
    g.poly([start,rib,apex,mid+delta],col)

def sage(g,r,code):
    u,c=r.uniform,r.choice
    tint=['Pine1','Stone pine mature','Pine0','Cypress mature'][code%4]
    bloom=['Saffron','Stola14','Sail2','Sail0'][code%4]
    for j in range(32):
        ang=j*2.39996323
        reach=u(.066,.548)*(.51+.49*sqrt(j/32))
        h=u(.448,.916)-.54*reach
        b=polar(ang,reach*.257,-.041)
        p=polar(ang,reach*.756,h*.613)
        tip=polar(ang+u(-.071,.071),reach,h)
        g.beam(b,p,.0146,'Umber',4,.013,True,False)
        g.beam(p,tip,.011,tint,4,.006,True,False)
        for k in range(6):
            axis=ang+2.42*k
            o=mix(p,tip,(k-1.6)/5.7)
            mat=c([tint,'Stone pine shoot','Pine3',tint,'Pine7'])
            length=u(.114,.242)
            leaf(g,o,axis,length,length*.263,u(.03,.133),mat)
            leaf(g,o,axis+pi,length*.78,length*.218,u(.052,.109),tint)
        if code!=2 and r.random()<.329:
            g.beam(tip,tip+Z*.094,.024,bloom,5,.008)
            for k in range(3):g.ball(*(tip+polar(k*tau/3,.016,.027*k)),.031,.031,.023,bloom,5,3)

def verge(g,r,code):
    u,c=r.uniform,r.choice
    for j in range(r.randrange(21,46)):
        ang=j*2.39996323
        origin=polar(ang,sqrt(j/42)*.448,-.1)
        for k in range(6):
            axis=ang+k*2.18
            h=u(.169,.482)*(.86+.3*cos(ang))
            middle=origin+polar(axis,.049,h*.746)
            tip=origin+polar(axis,u(.072,.253),h)
            w=polar(axis+pi/2,u(.008,.025))
            tint=c(['Pine2','Pine4','Pine7','Pine7','Hill0','Hill1','Dry sprays'] if code else ['Pine1','Pine2','Pine4','Pine7'])
            g.poly([origin-w,middle-w,middle+w,origin+w],tint)
            g.poly([middle-w,tip,middle+w],tint)
        if j%5==1:
            end=origin+polar(ang,u(.096,.224),u(.419,.593))
            g.beam(origin,end,.006,'Hill0',3,.004,False,False)
            g.beam(end,end+polar(ang,.045,.099),.016,'Sail3',4,.006,False,False)
    for k in range(7):
        a=k*2.4
        p=polar(a,u(.246,.817),-.026)
        w=u(.037,.135)
        g.ball(*p,w,w*u(.55,1.3),w*u(.37,.811),c(['Tufa','Basalt','Road2','Plinth']),6,3)

def ivy(g,r):
    u,c=r.uniform,r.choice
    for j in range(7):
        x=u(-.567,.571)
        h=u(.37,1.364)
        line=[V((x,-.537,0)),V((x,-.314,.093)),V((x,-.079,.057)),V((x,.062,-.117)),
              V((x,.075,-.323)),V((x,-.004,-.394))]
        for k in range(5):line.append(V((x+u(-.116,.116),-.011+u(0,.086),-.394-(h-.389)*(k+1)/5)))
        g.wire(line,.012,'Pine6',4)
        for k in range(15):
            f=u(.016,len(line)-1.001)
            o=mix(line[int(f)],line[int(f)+1],f%1)
            w=u(.052,.107)
            shift=polar(u(-.541,.541),w)
            tip=o+V((u(-.132,.132),w,-u(.158,.217)))
            a=o+V((0,w*1.27,-.064))
            g.poly([o,a-shift,tip,a+shift],c(['Pine0','Stone pine mature','Pine2','Cypress shoot','Pine7']))

def gardens():
    from latium import PLAZA,terra
    rng=random.Random(7462)
    u,c=rng.uniform,rng.choice
    bank=bpy.data.collections.new('Underplanting • myrtle and summer grasses')
    for j in range(12):
        g=G()
        if j<5:sage(g,rng,j)
        elif j<9:verge(g,rng,j-5)
        else:ivy(g,rng)
        mesh=g.mesh('Understorey %02d'%j)
        ob=bpy.data.objects.new('Understorey %02d'%j,mesh)
        bank.objects.link(ob)
    pts=[]
    def add(p,rot,sc,idx):
        pts.append((p,(0,0,rot),(sc,sc,sc*u(.813,1.137)),idx))
    for x,y,_,_,angle in GARDENS:
        center=V((x,y,terra(x,y)+1.426))
        for side in range(4):
            yaw=angle+side*pi*.5
            ux=polar(yaw,1)
            uy=polar(yaw+pi/2,1)
            w,d=(2.658,3.319) if side%2==0 else (3.451,2.553)
            for k in range(10):
                if rng.random()<.116:continue
                a=w*((k+u(.275,.691))*.2-1)
                p=center+ux*a+uy*(d-u(-.237,.349))
                add(p,yaw+u(0,tau),u(.67,1.21),c([0,1,2,2,3,4,5,6,7,8]))
            if rng.random()<.622:
                edge=4.11 if side%2==0 else 3.362
                p=center+ux*u(-w*.8,w*.8)+uy*edge-Z*.071
                add(p,yaw,u(.728,1.07),rng.choice([9,10,11]))
            for k in range(10):
                if rng.random()<.29:continue
                p=center+ux*u(-w,w)+uy*(d+u(.977,1.321))
                p.z=max(terra(*p.xy)-.036,-.81)
                add(p,u(0,tau),u(.454,1.16),c([0,2,4,5,6,7,8,7,5]))
    count=len(pts)
    atlas=Atlas()
    for ob in buildings():
        if ob.location.length<202:atlas.place(roofbox(ob))
    # Where the dressed pavement gives way to unpaved earth. Keep plants
    # outside the traffic, under the pine canopies and away from crossings.
    for j in range(349):
        a=rng.random()*tau
        center=offset(a,0,u(32.7,62.2))
        if (abs(center.x)<14 or abs(center.y)<10 or
            atlas.blocked(Plot(center.x,center.y,1.16,1.16),True)):continue
        for k in range(rng.randrange(7,22)):
            p=center+polar(k*2.4,u(.071,2.847))
            p.z=max(-.815,terra(*p.xy)-.043)
            q=c([0,2,2,3,5,5,6,6,6,7,7,8,8,8])
            add(p,u(0,tau),u(.753,1.726),q)
    ob=scatter('Planted terraces and grass verges',PLAZA,bank,pts)
    ob.modifiers[0].name='Botanical group instances'
    s['Garden plants']=count;s['Verge plants']=len(pts)-count
    log(count,'planter clusters and',len(pts)-count,'wild groups along the verges')
