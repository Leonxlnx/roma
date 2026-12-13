"""Ranges, groves above the town and the fine relief of the skyline."""
from stone import *
from campagna import contours
def sprigs(g,rng,center,width,height):
    f=rng.uniform
    # The outer branch tips form a loose silhouette instead of a solid dome.
    for j in range(13):
        z=(j+.13)/13
        rot=2.4*j+f(-.295,.295)
        reach=width*(.368+.592*sin(pi*pow(z,.809)))*f(.846,1.161)
        p=center+polar(rot,reach,height*(z-.063))
        r=f(.159,.452)*width;h=f(.13,.363)*height
        m=rng.choice(('Pine2','Pine4','Pine5','Pine1') if j<6 else ('Pine3','Pine0','Pine7','Pine2','Pine2','Pine4'))
        a=[polar(rot+i*tau/5,f(.789,1.254)) for i in range(5)]
        g.patch([[tuple(p+d*r*sz+V((q*.29,0,(q+f(-.11,.115))*h))) for d in a] for q,sz in ((-.216,.531),(.31,1),(.932,.289))],m,True,True,True)
def sprays(g,rng,origin,width,height,count,shape,shadow=False):
    # The cameras resolve distant trees down to small islands of light.
    # Split the outline of each canopy with clusters of leaves and gaps.
    u=rng.uniform
    offset=u(0,tau)
    drift=polar(offset,u(.07,.22)*width)
    for k in range(count):
        a=k*2.39996323+offset+u(-.201,.209)
        t=(k+u(.01,.99))/count
        if shape==0:
            reach=.28+.599*sin(pi*t**1.17)
        elif shape==1:
            reach=.156+.811*sin(pi*t**1.44)
        else:
            reach=.31+.703*sqrt(max(0.,1-t**2))
        p=origin+polar(a,width*reach*u(.749,1.235),height*t)+drift*t
        sz=u(.137,.285)*min(width,height)
        dz=sz*u(.64,1.49)
        if shape==1:dz*=.567
        if t<.24 or shadow:palette=('Pine1','Pine2','Pine4','Pine1','Pine6','Hill4')
        else:palette=('Pine0','Pine2','Pine3','Pine4','Pine7','Pine2','Pine1')
        shade=rng.choice(palette)
        sub=rng.choice(palette)
        # One low asymmetric branch carries a ragged fan of twigs.
        e=p+polar(a,sz*.776,dz*.311)
        start=len(g.v)
        g.v.append(tuple(p-Z*dz*.435))
        g.v.append(tuple(e+Z*dz*u(.377,.973)))
        for j in range(7):
            angle=tau*j/7+a
            r=u(.631,1.241) if j%2==0 else u(.299,.694)
            g.v.append(tuple(e+polar(angle,sz*r,dz*u(-.439,.494))))
        for j in range(7):
            v=start+j+2;w=start+2+(j+1)%7
            g.face((start,w,v),shade,False)
            g.face((start+1,v,w),sub if j%3 else shade,False)

def copses():
    # Build small stands analytically, then scatter them along the actual
    # height field in a mixture of coppices and more open parkland.
    from latium import HORIZON,terra
    from romans import scatter
    from siting import Atlas,Plot,buildings,roofbox
    board=Atlas()
    for o in buildings():board.place(roofbox(o))
    rng=random.Random(3106);fringe=random.Random(61673);leaves=random.Random(62842)
    u,c=rng.uniform,rng.choice
    bank=bpy.data.collections.new('Foothills • pine, poplar and oak')
    records=[]
    for j in range(20):
        g=G()
        count=rng.randint(4,11)
        records.append(count)
        for k in range(count):
            a=2.4*k
            r=(k/count)**.631*u(6.768,10.497)
            p=polar(a,r,-1.611)
            stem=u(2.07,5.83)
            high=u(5.176,8.866)
            w=u(2.08,4.629)
            pine=(j%3==2 and k%3) or rng.random()<.166
            if pine:stem+=u(1.913,3.126);high*=.603;w*=1.24
            if not pine and (k==3 or rng.random()<.144):
                w*=.416;high*=1.67;stem*=.7
            center=p+Z*stem+polar(u(0,tau),u(.261,.832))
            g.beam(p-Z*7.486,center+Z*(high*.487),.427,'Umber',4,.121)
            def foliage(origin,h,d,az):
                shade=c([1,1,2,2,4,0,3]) if j%4 else c([0,5,4,3,7])
                rows=[]
                for z,scale in ((-.041,.37),(.261,.931),(.641,.889),(.931,.462),(.992,.131)):
                    row=[]
                    for v in range(6):
                        angle=az+v*tau/6
                        drift=polar(angle,d*scale*u(.71,1.193),h*(z+u(-.046,.044)))
                        row.append(tuple(origin+drift+V((.47*z,.143*z,0))))
                    rows.append(row)
                g.patch(rows,lambda i,t:'Pine'+str(6 if t==0 else shade if t>1 else (shade+1)%6),True,True,True)
            foliage(center,high,w,a)
            sprigs(g,fringe,center,w,high)
            sprays(g,leaves,center,w,high,leaves.randint(63,95),int(pine))
            for i in range(3):
                b=i*tau/3+u(-.46,.46)
                offset=polar(b,w*u(.444,.844),high*u(-.074,.34))
                foliage(center+offset,high*u(.46,.778),w*u(.368,.594),a+i)
        mesh=g.mesh('Tree belt • %02d'%j)
        ob=bpy.data.objects.new('Valley %02d'%j,mesh)
        bank.objects.link(ob)
    pts=[]
    total=0
    for j in range(687):
        az=u(0,tau)
        reach=u(463,886)
        if sin(az)<-.83 and rng.random()<.72:continue
        groups=rng.randint(2,7)
        for k in range(groups):
            t=az+k*u(.017,.027)
            radius=reach+u(-11,11)+sin(j+k*.68)*u(7,26)
            x=radius*cos(t);y=radius*sin(t)
            if radius<695 and board.blocked(Plot(x,y,3.56,3.56)):continue
            if radius>=695 and math.hypot(x+667,y-371)<68.37:continue
            if y<-239 and y>-262 and abs(x)<560:continue
            p=V((x,y,terra(x,y)-2.11))
            scale=u(.686,1.333)
            idx=rng.randrange(20)
            total+=records[idx]
            pts.append((p,(0,0,u(0,tau)),(scale,scale,scale*u(.891,1.068)),idx))
    scatter('Orchards and groves • tree clusters',HORIZON,bank,pts)
    s['Outlying groves']=len(pts)
    s['Outlying trees']=total
    log('Planted',total,'trees in',len(pts),'groves')
    underbrush(board)
def underbrush(board):
    from latium import HORIZON,terra
    from romans import scatter
    from siting import Plot
    bushes=bpy.data.collections.new('Understory • broom and holm oak')
    r=random.Random(7126);cover=random.Random(53198)
    u,c=r.uniform,r.choice
    for j in range(11):
        g=G()
        for k in range(r.randint(5,13)):
            angle=u(0,tau)
            shade=c(['Hill4','Pine0','Pine2','Pine3','Pine1','Hill1','Pine7','Pine4'])
            p=polar(angle,u(.27,5.492),-1.6)
            a=u(1.37,3.8);h=u(1.61,4.881)
            dirs=[polar(q*tau/6+angle,u(.692,1.341)) for q in range(6)]
            rings=[]
            for l,t in ((-.479,.673),(.589,1.),(.854,.613),(.993,.314)):
                rings.append([tuple(p+d*t*a+Z*h*(l+u(-.071,.041))) for d in dirs])
            g.patch(rings,shade,True,True,True)
            sprays(g,cover,p,a,h,cover.randint(19,31),2,k%6==0)
        msh=g.mesh('Brush • %02d'%j)
        bushes.objects.link(bpy.data.objects.new('Undergrowth %02d'%j,msh))
    pts=[]
    for j in range(1662):
        a=u(.691,3.237)
        dist=u(498,1047)
        x0=dist*cos(a);y0=dist*sin(a)
        for k in range(r.randint(3,9)):
            x=x0+u(-39,38);y=y0+u(-17,15)
            if math.hypot(x+667,y-371)<74.34:continue
            if math.hypot(x,y)<704 and board.blocked(Plot(x,y,5.46,5.46)):continue
            size=u(.563,1.261)
            pts.append(((x,y,terra(x,y)-2.11),(0,0,u(0,tau)),(size,size,size*u(.71,1.184)),r.randrange(11)))
    scatter('Wild pasture • hardy scrub',HORIZON,bushes,pts)
    s['Low copses']=len(pts)
    log('Low copses',len(pts))
