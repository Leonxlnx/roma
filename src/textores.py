"""Market stalls. The two shop reliefs in the Uffizi inspired the fabric rails."""
from stone import *
from via import Resident
from nundinae import amphora,basket,crate

def linen(g,p,rng,tone,border):
    # A strip folded back over its support. Both loose ends have weight and a woven edge.
    w=rng.uniform(.126,.194)
    drop=rng.uniform(.51,.89)
    first=len(g.v)
    for sg in (-1,1):
        rows=[]
        for j in range(14):
            row=[]
            for i in range(13):
                a=j/13;v=(i-6)/6
                h=-drop*(.87+.108*sg)*a+.018*cos(7*v+a)
                t=sg*(.041+.026*sin(3*a)+.019*cos(9*v+.762*a))+.046*a*a
                row.append((v*w*(.83+.18*a)+.024*a,t,h))
            rows.append(row)
        g.patch(rows,lambda i,j:border if i in (0,11) or j in (10,12) else tone,sm=True)
    g.beam((-w,0,0),(w,0,0),.057,tone,8)
    for i in range(8):
        x=w*(i-3.5)/4
        g.beam((x,.062,-drop*.961),(x+.012,.071,-drop- .057),.007,border,4)
    g.transform(first,p,rng.uniform(-.061,.043))

def pillow(g,p,rng,tone,trim,turn):
    rowset=[]
    lo=len(g.v)
    for j in range(12):
        t=j/11
        x=(t-.5)*.51
        r=.101+.061*sin(t*pi)
        loop=[]
        for i in range(16):
            a=tau*i/16
            u,v=cos(a),sin(a)
            def square(k):return math.copysign(abs(k)**.58,k)
            loop.append((x,r*.645*square(u),(.158+.047*sin(t*pi))*square(v)))
        rowset.append(loop)
    g.patch(rowset,lambda i,j:trim if j in (1,9) else tone,True,True,True)
    for j in (0,-1):
        g.wire(rowset[j]+rowset[j][:1],.012,trim,5)
        for k in range(9):
            c=.157*(k-4)*.248
            x=-.253 if not j else .253
            g.beam((x,-.013,c),(x*1.164,-.009,c-.008),.007,trim,4)
    c=cos(turn);s0=sin(turn)
    g.v[lo:]=[(p[0]+x*c-z*s0,p[1]+y,p[2]+x*s0+z*c) for x,y,z in g.v[lo:]]
    line=V((p[0]-.233*c-.147*s0,p[1],p[2]-.233*s0+.147*c))
    return line

def display(g,q,kind,rng):
    for k in range(3):
        x=(k-1)*.924+rng.uniform(-.061,.056);d=-.797
        gold='Stola8';col=rng.choice(['Wine','Stola6','Stola3','Stola15','Stola4','Stola2','Stola14'])
        if kind==0:
            # Three different heaps of folded linen and cylindrical bolts.
            if (k+q)%3==0:
                for j in range(3):
                    g.beam((x+(-.236+.239*j),d+.198,.922),(x+(-.236+.239*j),d-.185,.922),.117,[col,'Stola2','Stola6'][j],9)
                    g.beam((x+(-.236+.239*j),d-.184,.922),(x+(-.236+.239*j),d-.199,.922),.043,'Umber',9)
            else:
                for j in range(rng.randint(3,5)):
                    left=x+rng.uniform(-.047,.042)
                    dye=rng.choice(['Stola1','Stola10','Stola13',col,'Stola3'])
                    g.box(left,d,.867+.079*j,.626,.375,.081,dye,.036)
                    for sg in (-1,1):g.box(left+.183*sg,d-.189,.867+.079*j,.021,.009,.071,gold,.004)
        elif kind==1:
            amphora(g,(x,d,.813),rng.uniform(.623,.792),rng.choice(['Tile1','Tile4','Tile5']),rng.uniform(-1.,1.))
            for sg in (-1,1):
                g.lathe(x+sg*.273,d-.072,.819,[(0,.079),(.018,.074),(.051,.042),(.102,.102),(.161,.118),(.167,.096),(.071,.058)],col if k==1 else 'Tile0',10)
        elif kind==2:
            basket(g,(x,d,.813),rng.uniform(.875,.986),rng,['Saffron','Pine7','Crimson'][(k+q//4)%3])
        else:
            g.box(x,d,.845,.814,.449,.069,'Umber',.03)
            for i in range(3):
                for m in (-1,1):
                    xx=x+(i-1)*.242
                    y=d+.111*m
                    dye=rng.choice(['Stola10','Stola8','Ochre','Stola11'])
                    g.ball(xx,y,.938,.118,.098,.066,dye,10,5)
                    for l in (-1,1):
                        g.beam((xx+.048*l-.016,y-.04,.996),(xx+.048*l+.016,y+.04,.996),.007,'Stola8',4)
    # Ceramic jars at one end and a low chest at the other.
    for j in range(3):
        amphora(g,(2.353+rng.uniform(-.131,.124),(j-1)*.656,.003),rng.uniform(.968,1.311),rng.choice(['Tile0','Tile1','Tile4']),rng.uniform(-.45,.574))
    crate(g,(-2.39,.182,.008),1.037,.04,'Oak')
    if kind==0:crate(g,(-2.381,.191,.494),.912,.073,'Umber')
    else:basket(g,(-2.384,.172,.496),1.033,rng,'Tile2')
    basket(g,(-2.431,-.641,.011),1.206,rng,'Ochre')

def market(q):
    rng=random.Random(1377+q*747)
    u,c=rng.uniform,rng.choice
    kind=q%4
    g=G()
    dye=['Stola3','Stola10','Sail2','Sail3','Wine','Oxblood','Stola6','Stola1','Saffron','Stola15','Sail1','Stola9'][q]
    trim=c(['Sail0','Stola12','Sail3','Stola2'])
    edge=c(['Stola8','Stola2','Stola11','Sail3'])
    wood=c(['Oak','Oak','Umber'])
    top=u(2.611,2.896)
    ridge=top+u(.334,.563)
    for sg in (-1,1):
        for y in (-1.077,1.077):
            x=sg*1.856
            g.cyl(x,y,-.086,.072,top+.152,wood,8)
            g.cyl(x,y,top-.172,.083,.176,'Rope',10)
            g.ball(x,y,top+.026,.076,.074,.061,'Copper',9,4)
            g.box(x,y,.109,.233,.231,.218,'Plinth',.032)
            g.beam((x,y,top-.584),(x-sg*.482,y,top-.066),.037,'Umber',6)
        g.beam((sg*1.861,-1.088,top),(sg*1.861,1.089,top),.071,wood,7)
        g.beam((-1.89,sg*1.08,top),(1.893,sg*1.08,top),.064,wood,7)
        g.beam((sg*1.865,.0,top-.067),(sg*1.865,.0,ridge),.068,'Oak',6)
        for h in (-1,1):g.beam((sg*1.864,h*1.193,top-.029),(sg*1.864,0,ridge),.052,'Oak',6)
    g.beam((-2.01,0,ridge),(2.009,0,ridge),.077,'Oak',8)
    g.box(0,-.806,.716,3.376,.594,.143,'Umber',.027)
    g.box(0,-.806,.789,3.511,.63,.052,wood,.016)
    for j in range(13):
        g.box((j-6)*.257,-1.068,.392,.247,.067,.741,c(['Oak','Umber','Oak']),.005)
    for h in (.099,.682):
        g.box(0,-1.113,h,3.416,.05,.077,'Umber')
        for d in (-1.554,-.589,.617,1.557):g.beam((d,-1.133,h),(d,-1.149,h),.019,'Bronze',7)
    for z in (.436,1.045):
        g.box(0,.847,z,3.627,.465,.064,wood)
        for sign in (-1,1):g.box(sign*1.157,.882,z-.233,.061,.266,.496,wood)
    for j in range(6):
        x=(j-2.5)*.571
        if kind==0:
            for k in range(3):
                g.box(x+u(-.039,.038),.832,1.123+k*.087,.473,.389,.087,c([dye,'Wine','Sail0','Stola2','Sail3']),.035)
        else:
            if kind==1 or (j+q)%3==1:
                amphora(g,(x,.87,1.071),u(.521,(.914 if kind==1 else .755)),c(['Tile2','Tile4','Tile0','Stola11']),u(0,pi))
            elif kind==2:
                basket(g,(x,.865,1.071),.913,rng,c(['Saffron','Pine7','Stola4']))
            else:
                crate(g,(x,.856,1.072),u(.521,.686),u(-.125,.094),c(['Oak','Umber']))
    if kind==0:
        g.beam((-1.891,-.083,top-.183),(1.891,-.083,top-.183),.037,'Oak',9)
        for m in (-1,1):
            linen(g,(m*1.531,-.086,top-.163),rng,c([dye,'Stola8','Stola6']),trim)
        for j in range(3):
            loc=((j-1)*.746,-.075,top-.561-u(-.029,.033))
            col=c(['Stola10','Stola4','Stola2','Stola14','Stola8'])
            knot=pillow(g,loc,rng,col,trim,u(.251,.574))
            g.beam(knot,(knot.x,-.083,top-.172),.012,'Rope',5)
    span=2.023
    for side in (-1,1):
        rows=[]
        for j in range(17):
            t=min(1.,j/13)
            drop=max(0,(j-13)/3)
            row=[]
            for k in range(55):
                x=(k-27)*span/27
                wave=.012*sin(18*x+1.37*t+q)+.007*cos(26*x-5.31*t)
                sag=.018*cos(1.05*x)+.079*sin(pi*t)
                z=mix(ridge+.153,top+.083,t)-sag+wave*(.76-.12*t)-drop*(.271+.014*cos(x*14)+.035*sin(q+x))
                z+=.032*exp(-((t-.85)/.081)**2)
                y=side*(1.281*t+.025*drop+.039*drop*wave*31)
                row.append((x,y,z))
            rows.append(row)
        def shade(i,j):
            if j==15:return edge
            if i in (0,53):return dye
            if q%3==0:return trim if (i//6)%2 else dye
            if q%3==1:return dye if (i%9)<2 else trim
            return dye if i>5 and i<48 else trim
        g.patch(rows,shade,sm=True,inv=side<0)
        g.wire(rows[-1],.015,edge,5)
        for i in range(1,54,3):
            p=V(rows[-1][i])
            g.beam(p,p+V((.016*side,.028*side,u(-.11,-.048))),.012,c([trim,'Stola10',dye]),4,.019)
    display(g,q,kind,rng)
    for j in range(2):
        resident=Resident(1041+q*3+j,False)
        resident.mode=([0,2,1,1,0,4][(q+2*j)%6])
        fig=resident.pose(.118+.239*j)
        g.add(fig,(-.716+1.394*j,-.078,.011),u(-.39,.487),u(.893,1.021))
    return g

def vendors():
    if not materials:materials.update({m.name:m for m in bpy.data.materials})
    bank=[]
    for i in range(12):
        g=market(i)
        mesh=g.mesh('Pergula • %02d'%i)
        assert not mesh.validate(verbose=False)
        for j,mat in enumerate(mesh.materials):
            shade=materials.get('Open air • '+mat.name)
            if shade:mesh.materials[j]=shade
        bank.append(mesh)
    objs=sorted([o for o in bpy.data.objects if o.name.startswith('Merchants')],key=lambda o:o.name)
    for i,o in enumerate(objs):
        o.data=bank[(7*i+2)%12]
    s['Merchant booths']=len(objs)
    s['Merchant patterns']=len(bank)
    log('Stalls',len(objs),'in',len(bank),'patterns')
