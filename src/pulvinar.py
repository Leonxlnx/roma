from velarium import *
def eagle(g,x,y,z,k):
    idx=len(g.v)
    for sign in (-1,1):
        for j in range(13):
            b=j/12
            base=V((sign*.22,-.078,.129-b*.256))
            tip=V((sign*(2.33-1.6*b),-.088,1.08-1.438*b))
            v=V((sign*.037,0,-.064))
            mt='Gold' if j%2==0 else 'Gilt'
            p=base+(tip-base)*.6
            g.poly([base,p-v,tip,p-Y*.07],mt)
            g.poly([base,p+v,tip,p-Y*.07],mt)
        g.wire([(sign*.133,-.106,.151),(sign*.782,-.134,.479),(sign*1.126,-.118,.455),(sign*1.89,-.113,.782)],lambda j:.128-.032*j,'Gold',8)
        g.beam((sign*.104,-.041,-.174),(sign*.236,-.125,-.451),.069,'Gold',7,.046)
        for t in range(4):g.ball(sign*(.176+t*.046),-.136,-.439,.026,.067,.067,'Gilt',6,3)
    g.ball(0,-.121,.019,.268,.181,.423,'Gold',12,7)
    g.ball(.027,-.116,.451,.186,.166,.217,'Gold',11,6)
    g.ball(.126,-.139,.53,.195,.184,.146,'Gold',12,7)
    g.beam((.264,-.141,.559),(.424,-.154,.469),.086,'Gilt',8,.012)
    g.ball(.168,-.318,.554,.034,.027,.039,'Bronze',7,4)
    for t in range(5):g.beam(((t-2)*.034,0,-.192),((t-2)*.113,-.035,-.539),.046,'Bronze',6,.087)
    g.transform(idx,(x,y,z),0,k)
def festoon(g,x0,x1,y,z,drop,m='Crimson'):
    pts=[]
    for j in range(12):
        t=j/11
        row=[]
        for i in range(39):
            u=i/38
            curve=sin(u*pi)**.843
            row.append((mix(x0,x1,u),y-.034*t-.063*sin(23*t+5*curve)-.201*curve,z-.27*t-curve*(drop+.489*t)))
        pts.append(row)
    g.patch(pts,lambda a,b:'Embroidery' if b in [1,9] else m,False,False,True,True)
    g.wire(pts[0],.028,'Gilt',6)
    g.wire(pts[-1],.036,'Embroidery',6)
    for j in range(1,38,2):
        p=V(pts[-1][j]);g.beam(p,p-Z*.117,.013,'Gold',5,.032)
def loggias():
    random.seed(3008)
    for j,(a,w) in enumerate([(pi*.5,12.623),(pi*1.5,9.546)]):
        p,yaw=inpose(a,-.88,0)
        g=G();w2=w*.5
        g.box(0,3.54,4.633,w+.73,7.99,3.309,'Lime1',.037)
        for width,z,ht,dep,m in [(w+.68,3.799,.393,.661,'Plinth'),(w+.94,4.112,.294,.851,'Cornice'),(w+.643,4.966,1.448,.73,'Porphyry'),(w+.842,5.688,.145,.842,'Siena'),(w+.992,5.831,.238,1.033,'Marble'),(w+.613,6.132,.368,.706,'Green marble'),(w+.98,6.348,.15,.866,'Marble')]:
            g.box(0,.281-dep*.5,z,width,dep,ht,m,.018)
        for x in [-w*.475,-w*.251,0,w*.251,w*.475]:
            g.box(x,-.556,4.939,1.118,.303,1.422,'Siena',.065)
            medallion(g,x,-.775,4.941,.478)
        # access, balustrade
        g.box(0,3.05,6.328,w+.19,6.749,.18,'Marble',.044)
        g.box(0,4.51,6.701,w,4.032,.663,'Siena')
        g.box(0,4.491,7.021,w,4.092,.117,'Marble')
        g.box(0,1.215,6.441,3.095,4.596,.058,'Wine')
        g.box(0,.153,7.089,w,.286,.127,'Porphyry',.019)
        for x in np.linspace(-w2,w2,39):
            g.lathe(x,.165,6.376,[(0,.097),(.125,.138),(.291,.068),(.488,.072),(.608,.132),(.667,.097)],'Marble',8)
        for side in (-1,1):
            for d in [0,2.538,5.191]:
                for lx in ([w2,w*.249] if d==0 else [w2]):
                    x=lx*side
                    g.box(x,d,6.974,.827,.827,1.202,'Porphyry',.028)
                    g.box(x,d,7.55,.988,.988,.181,'Marble',.018)
                    column(g,x,d,7.621,4.312,2,.271,'Gilt',True,'Marble')
            for d in [0,5.2]:
                idx=len(g.v)
                # heavy gauze curtains tied around the outer uprights
                rows=[]
                for l in range(29):
                    t=l/28
                    dx=.687+.388*cos(t*5.1);sw=.044+.278*abs((t-.668)*2)
                    rows.append([(side*(w2-dx+(u/20-.5)*sw*2.15),d+.29+sin(u*1.46)*(.049+sw*.157),11.907-t*5.532) for u in range(21)])
                g.patch(rows,lambda a,b:'Embroidery' if a in (1,18) or b in (18,19) else 'Crimson',sm=True)
        for h,dep,th,m in [(12.006,.352,.196,'Marble'),(12.145,.441,.132,'Gold'),(12.393,.357,.412,'Indigo'),(12.662,.461,.165,'Gilt'),(12.845,.623,.251,'Cornice')]:
            g.box(0,2.633,h,w+2*dep,5.261+2*dep,th,m,.017)
        for j1 in range(3):
            limits=[-w2,-w*.249,w*.249,w2]
            l,h=limits[j1:j1+2]
            festoon(g,l,h,-.427,11.998,.572 if j1==1 else .371)
            festoon(g,l,h,-.659,7.138,.283 if j1==1 else .137,'Wine')
            g.ball(h,-.729,7.052,.114,.11,.14,'Gilt',9,5)
        for side in (-1,1):
            g.beam((side*(w2+.747),-.625,12.979),(0,-.625,15.214),.144,'Gilt',8)
            g.beam((side*(w2+.821),-.647,13.114),(0,-.647,15.337),.142,'Cornice',6)
            g.poly([(side*(w2+.836),-.687,13.043),(side*(w2+.836),6.033,13.043),(0,6.033,15.335),(0,-.687,15.335)],'Tile1')
            for i in range(28):
                g.beam((side*(w2+.836),-.663+i*.246,13.087),(0,-.663+i*.246,15.381),.049,'Tile4',6)
        g.prism([(-w2-.571,12.937),(w2+.571,12.937),(0,15.158)],-.373,5.814,'Porphyry')
        eagle(g,0,-.501,13.635,1.095)
        for side in (-1,1):
            laurel(g,side*3.007,-.435,13.535,.335,'Gold')
            sunburst(g,side*3.007,-.496,13.538,.21,'Gilt')
        script(g,'SPQR',0,-.434,12.242,.286,'Gilt')
        # Throne platform, attendants
        for sign in [-1,1]:
            g.cyl(sign*.348,2.98,7.057,.042,1.632,'Gold',8)
            g.ball(sign*.348,2.98,8.767,.089,.092,.116,'Gold',8,5)
        g.box(0,2.958,8.082,.679,.097,1.24,'Wine')
        g.box(0,2.724,7.573,.772,.673,.103,'Gold')
        for d in (1.13,3.831,5.434):
            for x in np.linspace(-w2+.872,w2-.872,16):
                if abs(x)<.79 or R()<.22:continue
                g1,_,_=person(True,False,False)
                g.add(g1,(x,d+U(-.24,.24),6.413 if d<2 else 7.09),U(-.58,.58),U(.948,1.091))
        actor,_,_=person(False,False,False)
        actor.m=['Wine' if k.startswith('Stola') else k for k in actor.m]
        g.add(actor,(0,2.68,7.629),0,1.09)
        g.obj('Imperial loggia' if not j else 'Tribunal',ROYAL,p,yaw)
        for sign in (-1,1):
            x=sign*(w*.248)
            v=embroidered(1.386,2.788,0,66+j+int(sign),'Imperial gonfalon')
            v.location=p+V((cos(yaw)*x+sin(yaw)*1.129,sin(yaw)*x-cos(yaw)*1.129,7.246))
            v.rotation_euler[2]=yaw
        mounts=G()
        for sign in [-1,1]:rod(mounts,sign*w*.248,-1.129,7.246,1.379)
        mounts.obj('Bronze arms',ROYAL,p,yaw)
