"""Citizens of the valley. The street uses four speeds, articulated legs and draped clothes.
The figures on balconies, stairs and in the galleries stand and gesture in place.
"""
from stone import *

RATES=(.716,.867,1.008,1.154)
NFORMS=21
IDLES=49
WALK='Civitas • streets'
REST='Civitas • arcades and loggias'
DYES=[0,0,0,0,1,2,2,2,3,4,5,6,6,7,7,8,9,10,11,12,12,13,13,14,15]
PALE=[0,2,7,8,12,13]
BOLD=[3,4,5,6,9,10,11,14,15]

def tube(g,a,b,sections,color,n=8):
    a=V(a);b=V(b);d=(b-a).normalized()
    # Protect the positions of corresponding vertices as a limb swings.
    e=V((1,.013,.025));v=d.cross(e).normalized();u=v.cross(d)
    rings=[]
    for t,rx,ry in sections:
        p=a.lerp(b,t)
        rings.append([tuple(p+u*(rx*cos(i*tau/n))+v*(ry*sin(i*tau/n))) for i in range(n)])
    g.patch(rings,color,True,True,True)

def likeness(n,skin,hair,long,style,shawl):
    # The visitors are seen in long shots. Keep a legible jaw, brow, hairline
    # and nose in the silhouette, down to a face only a few pixels high.
    g=G();rows=[]
    rng=random.Random(14413+n*611)
    u=rng.uniform
    width=u(.925,1.043)
    jaw=u(.81,1.118) if not long else u(.824,.99)
    nose=u(.012,.026)
    brow=u(-.005,.004)
    half=u(.029,.037)
    for z,rx,ry,cy in [(-.115,.025,.037,-.048),(-.109,.04,.05,-.043),
            (-.093,.055,.066,-.03),(-.075,.067,.078,-.021),(-.056,.073,.085,-.013),
            (-.035,.078,.091,-.008),(-.016,.082,.099,-.003),(.0,.082,.097,.003),
            (.013,.084,.098,.002),(.024,.085,.103,.002),(.051,.086,.102,.008),
            (.084,.081,.094,.009),(.112,.063,.078,.013),(.134,.033,.047,.016)]:
        row=[]
        for i in range(24):
            a=i*tau/24
            x=rx*cos(a)*(1+(jaw-1)*clamp((-z-.04)/.065))
            y=cy+ry*sin(a)
            if sin(a)<0:
                x0=abs(x)
                y+=.008*exp(-((x0-half)/.022)**2-((z-.004)/.013)**2)
                y-=.0061*exp(-((x0-.047)/.025)**2-((z+.021)/.015)**2)
                y-=nose*exp(-(x/.014)**2-((z+.028)/.027)**2)
                y-=.005*exp(-(x/.029)**2-((z+.061)/.014)**2)
                y-=.0051*exp(-((x0-half)/.034)**2-((z-.024)/.008)**2)
            row.append((x,y,z))
        rows.append(row)
    g.patch(rows,skin,True,True,True)
    g.ball(0,-.099-nose*.61,-.031,.013,.012,.013,skin,7,4)
    line=u(-.003,.003)
    g.wire([(-.021,-.098,-.062+line),(-.006,-.104,-.061),(.006,-.104,-.061),(.021,-.098,-.062+line)],.0026,'Chisel',5)
    for sg in (-1,1):
        g.ball(.084*sg,.003,-.014,.016,.018,.028,skin,7,4)
        g.ball(.086*sg,.004,-.027,.011,.014,.017,skin,7,3)
        g.ball(.015*sg,-.102,-.035,.009,.011,.008,skin,6,3)
        g.wire([(.013*sg,-.103,.021+brow),(.035*sg,-.098,.023),
                (.051*sg,-.086,.024-brow),(.063*sg,-.069,.018-brow)],lambda i:[.003,.0056,.0048,.002][i],hair,5,True)
        g.ball(half*sg,-.085,.003,.01,.0045,.0045,'Hair0',6,3)
        if long and n%3==1:
            g.ball(.091*sg,-.005,-.05,.011,.011,.016,'Gold',6,4)
        if not long and n%4 in (0,1):
            g.wire([(.079*sg,.014,.026),(.082*sg,-.019,-.041),(.063*sg,-.046,-.084),
                (.028*sg,-.079,-.108),(0,-.079,-.118)],lambda j:(.008,.012,.023,.027,.029)[j],hair,7,True)
    if n%17!=1 or long:
        g.ball(0,.021,.082,.099,.106,.075,hair,12,6)
        for k in range(15):
            a=tau*(k+.43)/15
            r=u(.022,.035)
            g.ball(.081*cos(a),.008+.09*sin(a),.041-.032*sin(a)+.01*sin(3*a+n),r,r+.002,u(.03,.042),hair,6,3)
    g.ball(0,.065,.028 if not long else -.014,.09,.069,.081 if not long else .12,hair,10,5)
    if long and style!=2:
        bun=.042+.065*cos(4.18*n)
        g.ball(0,.109,bun,.06,.067,.074,hair,9,5)
        for j in range(2):
            g.wire([((.061+.006*j)*cos(a),.138+.017*sin(a*3+pi*j),bun+.061*sin(a)) for a in [tau*i/18 for i in range(19)]],.011,hair,5)
        if n%4!=3:
            g.beam((-.071,.145,bun+.049),(.069,.123,bun+.014),.006,'Gilt',5)
            g.ball(-.071,.145,bun+.049,.011,.011,.011,'Gilt',6,3)
    if style==2:
        # A long veil, open at the face. The woven border follows the cheeks.
        rows=[]
        for z,rx,ry,c in [(-.27,.218,.193,.06),(-.255,.217,.191,.057),(-.24,.21,.173,.054),
                          (-.19,.176,.153,.032),(-.083,.126,.14,.012),(.007,.123,.143,.006),
                          (.074,.121,.148,.002),(.132,.1,.144,.006),(.163,.067,.108,.012),(.181,.004,.094,.008)]:
            row=[]
            for j in range(25):
                a=-.905+(pi+1.81)*j/24
                f=.0081*cos(7*a+.63*n+3*z)+.004*sin(12*a+9*z+n)
                h=z+clamp((-z-.176)/.079)*(.011*sin(3*a+.16*n)+.016*cos(8*a+n))
                row.append(((rx+f)*cos(a),c+(ry+f)*sin(a),h))
            rows.append(row)
        hem='Stola8' if n%5 else 'Stola3'
        g.patch(rows,lambda i,j:hem if j==1 or i in (0,23) else shawl,False,False,True)
        for side in (0,-1):g.wire([r[side] for r in rows],.0058,hem,5)
    if style==3:
        g.lathe(0,.008,0,[(.076,.204),(.087,.23),(.103,.178),(.119,.122),(.164,.102),(.219,.037)],'Stola10',18)
        g.cyl(0,.008,.113,.126,.022,'Stola5',16,.118)
    if style==1:
        g.lathe(0,.012,0,[(.053,.118),(.077,.125),(.145,.106),(.181,.073),(.194,.034)],shawl,14)
        g.cyl(0,.012,.06,.122,.019,'Stola2',14)
    g.transform(0,sc=(width,u(.968,1.037),u(.952,1.039)))
    return g

def boots(g,ankle,pitch,skin):
    start=len(g.v)
    g.ball(0,-.047,-.023,.056,.127,.042,skin,8,4)
    g.ball(0,-.104,-.041,.059,.074,.022,skin,8,4)
    rings=[]
    for z,r in [(-.084,.976),(-.062,1.)]:
        rings.append([(.066*r*cos(a),-.051+.135*r*sin(a),z) for a in [i*tau/10 for i in range(10)]])
    g.patch(rings,'Umber',True,True,True)
    for y in (-.039,-.107):
        g.wire([(.064*cos(a),y,-.056+.079*sin(a)) for a in [pi*j/6 for j in range(7)]],.011,'Copper',5)
    C=cos(pitch);S=sin(pitch)
    g.v[start:]=[(x+ankle.x,y*C-z*S+ankle.y,z*C+y*S+ankle.z) for x,y,z in g.v[start:]]

def step(phase,sg,length,n,wide,bob,sway):
    # Stance and swing share a tangent. The sole stays flat for half a cycle.
    if length:
        u=(phase+(.5 if sg>0 else 0))%1.
        if u<.5:
            y=length*(2*u-.5);lift=0.;pitch=0.
        else:
            t=2*u-1
            y=length*(.5-t*t*(3-2*t)+sin(tau*t)/tau)
            lift=.104*sin(pi*t)**1.384
            pitch=.319*sin(tau*t)*sin(pi*t)**.876
        ankle=V((.098*sg,y,.081+lift))
    else:
        ankle=V((.116*sg+.021*sin(n),sg*.097*cos(n*2.7),.081))
        pitch=0
    hip=V((.089*sg*wide+sway,sg*.014*sin(tau*phase) if length else 0.,.891+bob))
    line=hip-ankle
    flex=sqrt(max(.0004,.428**2-line.length_squared/4))
    knee=(hip+ankle)*.5+V((0,-line.z,line.y)).normalized()*flex
    return ankle,knee,hip,pitch

def calf(g,sk,pose):
    ankle,knee,hip,pitch=pose
    tube(g,ankle,knee,[(0,.035,.04),(.24,.041,.046),(.61,.057,.066),(.77,.054,.062),(1,.053,.061)],sk)
    tube(g,knee,hip,[(0,.056,.061),(.38,.075,.08),(.486,.075,.078)],sk)
    g.ball(*knee,.055,.062,.062,sk,7,4)
    tube(g,ankle,knee,[(.077,.044,.046),(.136,.045,.049)],'Umber')
    boots(g,ankle,pitch,sk)

def coat(g,n,leg,wide,low,bob,sway,lean,a,robe,trim,torso=False):
    rings=[];tint=trim if n%5!=4 else robe
    # Fit the outline of each side of the garment over the flexed knee.
    W=40
    hem=[(low,.254,.19),(low+.012,.251,.186),(low+.038,.25,.185),
         (mix(low,.799,.286),.248,.177),(mix(low,.829,.426),.239,.177),
         (mix(low,.839,.547),.237,.172),(mix(low,.839,.717),.229,.171),
         (.814,.216,.164),(.857,.201,.158),(.931,.178,.134),(.971,.174,.132),
         (.983,.172,.131),(.995,.196,.146),(1.016,.203,.159),
         (1.044,.189,.147),(1.068,.193,.151),(1.121,.177,.138),
         (1.193,.183,.141),(1.298,.206,.149),(1.355,.217,.151),
         (1.394,.209,.143),(1.433,.161,.129),(1.445,.129,.114),
         (1.461,.093,.094),(1.472,.075,.078)]
    for j,(z,r,d) in enumerate(hem):
        if torso and j<9:continue
        row=[]
        loose=clamp((.935-z)/(.935-low))
        ends=[];kicks=[]
        for sg in (-1,1):
            ankle,knee,hip,_=leg[sg]
            if z>=knee.z:
                t=clamp((z-knee.z)/(hip.z-knee.z));v=mix(knee.y,hip.y,t)
            else:
                t=clamp((z-ankle.z)/(knee.z-ankle.z));v=mix(ankle.y,knee.y,t)
            ends.append(v)
            kicks.append(max(0.,ankle.z-.095))
        for i in range(W):
            u=i*tau/W;cs=cos(u);sn=sin(u)
            crease=u+.127*cos(n+z*4.29+u*2.3)+.027*sin(a+n+3*u)
            pleat=(.0142*cos(11*crease+z*2.51+n)+.01*sin(7*crease-z*3.71+.36*a+n*.49)+.005*cos(16*u+n))*(.517+.519*loose)
            if z>=1.:
                pleat+=.009*cos(47*z+5*cs+n)*exp(-((z-1.11)/.106)**2)
                pleat*=.967 if z<1.416 else .41
            if j in (9,10,11):pleat*=.24
            weight=clamp(.5+1.413*cs);weight=weight*weight*(3-2*weight)
            reach=mix(*ends,weight)
            side=max(0.,reach if sn>0 else -reach)
            boot=clamp((.332-z)/.139)
            kick=mix(*kicks,weight)
            drape=max(0.,side+.187-d) if z<.87 else 0.
            drape+=boot*(.011+kick*.67)*abs(sn)
            runout=.016*loose*(.56+cos(4*u-.97*a))
            x=(r*wide+pleat+.007*loose)*cs+sway*(1-.38*loose)
            y=(d+pleat+drape+runout)*math.copysign(abs(sn)**(.89-.28*loose),sn)-lean*clamp((z-.81)/.645)
            h=z+bob*(1-.3*loose)+loose*(.012*sin(3*u+n)+.014*cos(5*u+.842*a)+.174*side)
            h+=boot*kick*(.836+.288*max(0.,-sn))
            if j>=18:
                h-=(.013+.011*(n%3))*clamp((j-18)/6)*max(0.,-sn)**4
                h-=.024*abs(cs)*exp(-((j-21)/1.9)**2)
            if 11<j<21:h+=.0095*sin(5*u+n+j*.24)+.011*cs
            row.append((x,y,h))
        rings.append(row)
    def shade(x,y):
        if torso:y+=9
        if y==1:return tint
        if y in (9,10):return 'Umber' if n%3 else trim
        if y>=13 and y<22 and n%3 and x in (25,34,5,14):return trim
        if y in (22,23):return tint if n%4 else robe
        return robe
    g.patch(rings,shade,True,False,True)
    g.face(range(len(g.v)-W,len(g.v)),robe)
    if not torso and n%3==0:
        # The free end of the belt rides over the same moving pleats as the knee.
        points=[V(rings[j][32])-Y*.022 for j in (10,9,8,7)]
        g.ball(*points[0],.032,.019,.027,'Bronze',7,4)
        g.wire(points,.014,trim,5,True)

def mantle(g,n,wide,bob,sway,lean,a,base,trim,long):
    # The upper and lower edges take different paths around the torso.
    # A shoulder fold gathers by the brooch. The back hangs freely.
    rows=[]
    for j in range(19):
        t=[0.,.023,.047,.097,.171,.245,.281,.322,.371,.416,.492,.565,.64,.706,.795,.874,.919,.966,1.][j]
        row=[]
        for i in range(28):
            u=tau*i/28;x=cos(u);y=sin(u)
            front=max(0.,-y);back=max(0.,y)
            edge=.178*x+.081+(.114*front)-.087*back
            top=min(1.492,1.422+.068*x-.124*front+.052*back)
            bottom=(.843 if long else 1.048)+edge+.041*cos(3*u+n)
            h=mix(min(bottom,top-.118),top,t)+.018*sin(6*u-t*4.43+n)*(1-t)-.039*front*sin(pi*t)
            fold=.021*cos(8*pi*t+1.356*x-.7*sin(3*u))+.0093*sin(7*u+3*t+n)
            stretch=.012*sin(a+1.74*u)*(1-t)
            rx=.277-.071*t**3+.024*(1-t)-.034*x*t
            ry=.19-.009*t+.017*(1-t)
            x0=(rx*wide+fold+.014*back)*x+sway
            y0=(ry+fold+stretch+.062*back*(1-t)+.017*front)*y-lean*clamp((h-.858)/.589)
            row.append((x0,y0,h+bob))
        rows.append(row)
    def dye(i,j):return trim if j in (1,16) and n%3!=1 else base
    g.patch(rows,dye,True,False,True)
    g.ball(sway+.158*wide,-.184-lean,1.339+bob,.029,.025,.035,'Gilt' if n%3 else 'Copper',7,4)

def handload(g,p,n,style,shawl):
    x,y,z=p
    if style==1:
        # Wicker grip, three woven bands and small fruit above the rim.
        g.wire([(x+.127*cos(t),y,z-.162+.159*sin(t)) for t in (j*pi/10 for j in range(11))],.012,'Rope',6)
        g.lathe(x,y,z,[(h,r) for h,r in [(-.299,.086),(-.244,.114),(-.172,.132),(-.158,.133)]],'Stola10',12)
        for h,r in ((-.252,.111),(-.213,.126),(-.176,.136)):
            g.cyl(x,y,z+h,r,.009,'Rope',12)
        for i in range(6):
            a=i*tau/6
            g.ball(x+.071*cos(a),y+.073*sin(a),z-.155,.04,.038,.033,'Tile1' if (n+i)%3 else 'Stola11',6,3)
    elif style==2:
        x-=.075
        g.lathe(x,y,z,[(-.252,.063),(-.219,.098),(-.12,.113),(-.057,.082),(-.023,.041),
                       (.039,.038),(.051,.052),(.072,.048),(.072,.033),(.052,.031)],'Tile2',14)
        for u in (-1,1):
            g.wire([(x+u*r,y,z+h) for r,h in ((.035,.039),(.079,.032),(.121,-.023),(.108,-.079),(.099,-.117))],.014,'Tile2',6)
        g.cyl(x,y,z-.124,.114,.021,'Stola2',14)
    elif style==3:
        # Three lengths of folded cloth, carried against the chest.
        for j in range(3):
            g.box(x-.04,y-.026,z+.041+.052*j,.411-.043*j,.153,.058,[shawl,'Stola13','Stola3'][j],.018)

class Resident:
    def __init__(self,n,walking,rate=0):
        self.n=n;self.walking=walking
        rng=random.Random(9203+n*117+int(walking))
        self.low=rng.uniform(.193,.257) if n%7 in (1,3,6) else rng.uniform(.449,.536) if n%3 else rng.uniform(.284,.423)
        self.long=self.low<.275
        self.wide=rng.uniform(.919,1.085)
        self.lean=rng.uniform(.011,.079)
        self.period=rng.uniform(24.34,28.01) if walking else rng.uniform(46.05,106.373)
        self.shift=rng.uniform(0.,self.period)
        self.rate=rate
        self.hair='Hair'+str(rng.choice((0,0,1,1,1,2,2,3,3,3,3,4,5)))
        self.skin='Skin'+str(rng.choice((0,0,1,1,2,2,3,4,5)))
        color=rng.choice(DYES if n%4 else PALE)
        self.robe='Stola'+str(color)
        self.trim='Stola'+str(rng.choice(BOLD if color in PALE else PALE))
        self.drape='Stola'+str(rng.choice(BOLD if n%5 and color in PALE else PALE))
        self.over=n%7 in (1,2,3,5) or rng.random()<.217
        self.sty=(2 if self.long and n%3 else 3 if n%13==2 else 1 if n%8==4 else 0)
        self.carry=(1 if n%13 in (0,7) else 2 if n%13==6 else 3 if n%17==9 else 0) if walking else 0
        self.look=rng.uniform(-.347,.347) if walking else rng.uniform(-.568,.568)
        self.head=likeness(n,self.skin,self.hair,self.long,self.sty,self.drape)
        self.height=rng.uniform(.977,1.023)
        self.pace=self.rate*self.period/50 if walking else 0
        self.gait=rng.uniform(.134,.183)
        self.mode=rng.choice((0,0,1,1,2,3,4)) if not walking else 0
    def pose(self,phase):
        n=self.n;skin=self.skin;robe=self.robe
        w=self.wide
        a=tau*phase
        if self.walking:
            bob=-.013-.019*cos(a*2)
            sway=.018*sin(a)
            lean=self.lean+.009*sin(2*a+.13)
        else:
            bob=.031+.005*sin(a)
            sway=.04*cos(n*.913)+.012*sin(a)
            lean=self.lean+.021*cos(a)
        g=G();leg={}
        for sg in (-1,1):
            leg[sg]=step(phase,sg,self.pace,n,w,bob,sway)
            calf(g,skin,leg[sg])
        g.lower_end=len(g.f)
        coat(g,n,leg,w,self.low,bob,sway,lean,a,robe,self.trim)
        g.cloth_end=len(g.f)
        if self.over:
            mantle(g,n,w,bob,sway,lean,a,self.drape,self.trim,self.long or n%3==1)
        g.cyl(sway,-lean,1.395+bob,.071,.151,skin,8,.061)
        neck=len(g.v)
        g.add(self.head,(sway,-lean-.012,1.598+bob),self.look+(.062 if self.walking else .177)*sin(a+.615))
        pitch=.073*sin(.708*n)+.039*sin(a+.761)+.044
        g.v[neck:]=[(x,y-(z-1.566-bob)*pitch,z+(y+lean)*pitch) for x,y,z in g.v[neck:]]
        for sg in (-1,1):
            shoulder=V((sway+sg*.187*w,-lean,1.353+bob))
            if self.walking:
                # The arm opposite the leading leg travels forward.
                swing=sg*self.gait*cos(a-.18)
                elbow=V((sway+sg*.269*w,-lean*.42+.477*swing,1.118+bob))
                hand=V((sway+sg*.247*w,-.127+swing,.906+bob+.076*abs(swing)))
                if self.carry and (sg>0 or self.carry==3):
                    elbow=V((sway+sg*.273,-.114,1.089+bob))
                    dx=.116 if self.carry==3 else .095
                    hand=V((sway+sg*dx,-.338+.011*sin(2*a),1.132+bob))
                    if sg>0:handload(g,hand,n,self.carry,self.drape)
                elif self.over and sg<0 and n%4==0:
                    elbow=V((sway-.263,-.112,1.087+bob))
                    hand=V((sway-.112,-.23-lean,1.233+bob))
            else:
                elbow=V((sway+sg*.266*w,-.078+.025*sin(a),1.101+bob))
                hand=V((sway+sg*.212*w,-.154+.019*cos(a),.854+bob))
                if self.mode==1 or (self.mode==3 and sg<0):
                    elbow.y=-.129
                    hand=V((sway+sg*.061,-.277+.024*cos(a),1.083+bob+.062*sin(a)))
                if self.mode==2 and sg>0:
                    elbow=V((sway+.283,-.178,1.42+bob+.046*sin(a)))
                    hand=V((sway+.036,-lean-.164,1.653+bob+.012*sin(a)))
                if self.mode==3 and sg>0:
                    elbow=V((sway+.301,-.14,1.543+bob))
                    hand=V((sway+.226+.111*sin(2*a),-.193,1.778+bob+.045*cos(a)))
                if self.mode==4:
                    elbow.y=-.161
                    hand=V((sway+sg*(.073+.064*sin(a)), -.267,1.272+bob+.079*cos(a+.328*sg)))
            # The cuff flares and has an inset woven stripe.
            def sleeve(i,j):return self.trim if j==3 and n%3 else robe
            tube(g,shoulder,elbow,[(-.109,.072,.076),(.133,.088,.093),(.43,.079,.084),(.794,.081,.082),
                                 (.903,.079,.079),(.96,.078,.081)],sleeve)
            g.ball(*shoulder,.083,.086,.084,robe,8,4)
            g.ball(*elbow,.053,.056,.055,skin,7,3)
            tube(g,elbow,hand,[(0,.05,.052),(.27,.055,.057),(.89,.031,.034),(1,.034,.036)],skin)
            if n%4==1:tube(g,elbow,hand,[(.722,.043,.046),(.802,.042,.044)],'Gilt',7)
            g.ball(*hand,.042,.035,.051,skin,7,4)
            direct=(hand-elbow).normalized()
            for k in range(4):
                f=hand+V((sg*(k-1.5)*.016,-.016,0))+direct*.028
                g.beam(f,f+direct*(.048-.005*abs(k-1.5)),.011,skin,5,.008)
            g.beam(hand+V((-sg*.029,-.014,.016)),hand+V((-sg*.041,-.021,-.024)),.016,skin,5)
        g.transform(0,sc=(1.,1.,self.height))
        return g

def model(bank,spec,index):
    count=16 if spec.walking else 8
    first=spec.pose(0.)
    name=('Stride' if spec.walking else 'Guest')+' %03d'%index
    body=first.mesh('Via • '+name)
    assert not body.validate(verbose=False)
    actor=bpy.data.objects.new('Via • '+name,body)
    bank.objects.link(actor)
    actor['Speed']=spec.rate;actor['Period']=spec.period
    actor['Load']=['None','Basket','Jug','Cloth'][spec.carry]
    actor['Hem']=spec.low
    body['Lower faces']=first.lower_end
    body['Tunic faces']=first.cloth_end-first.lower_end
    actor.shape_key_add(name='First contact' if spec.walking else 'Idle',from_mix=False)
    low=20.;high=-20.
    for j in range(1,count):
        shape=spec.pose(j/count)
        assert len(shape.v)==len(first.v) and shape.m==first.m and shape.f==first.f
        key=actor.shape_key_add(name=('Step ' if spec.walking else 'Gesture ')+str(j),from_mix=False)
        buf=np.asarray(shape.v,dtype='f')
        assert np.isfinite(buf).all()
        low=min(low,float(buf[:,2].min()));high=max(high,float(buf[:,2].max()))
        key.data.foreach_set('co',buf.ravel())
        for move in (-1,0,1,count-1):
            key.value=1. if move==0 else 0.
            key.keyframe_insert('value',frame=spec.shift-spec.period+spec.period*(j+move)/count)
    assert -.014<=low<.002 and 1.635<high<1.997,(name,low,high)
    keys=body.shape_keys
    keys.name='Via • '+name+' • motion'
    anim=keys.animation_data
    curves=anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
    for f in curves:
        for pt in f.keyframe_points:pt.interpolation='LINEAR'
        f.modifiers.new('CYCLES')
    return actor

def replace_bank(node,bank,indices):
    modifier=next(m for m in node.modifiers if m.type=='NODES')
    source=next(k for k in modifier.node_group.nodes if k.type=='COLLECTION_INFO')
    source.inputs['Collection'].default_value=bank
    assert len(indices)==len(node.data.vertices)
    node.data.attributes['actor'].data.foreach_set('value',np.asarray(indices,dtype='i'))
    node.data.update()

def dress_city():
    from routes import BANDS
    if not materials:materials.update({m.name:m for m in bpy.data.materials})
    for name,value in list(materials.items()):
        if name.startswith('Open air • '):materials.setdefault(name[11:],value)
    assert WALK not in bpy.data.collections and REST not in bpy.data.collections
    walking=bpy.data.collections.new(WALK);idle=bpy.data.collections.new(REST)
    for k,speed in enumerate(RATES):
        for j in range(NFORMS):
            idx=j+k*NFORMS
            model(walking,Resident(idx,True,speed),idx)
        log('Walking cycle',k+1,'of',len(RATES))
    for j in range(IDLES):model(idle,Resident(817+j,False),j)
    rng=random.Random(60019)
    allrates=[];walkidx=[];standidx=[]
    for j,(lo,hi,vel) in enumerate(BANDS,1):
        flow=bpy.data.objects['Platea pedestrians '+str(j)]
        cloud=flow.data
        indices=[]
        spin=vel/((94.4+78.1+lo+hi)*.5)
        for k,vert in enumerate(cloud.vertices):
            p=vert.co;x,y=p.x,p.y
            size=cloud.attributes['size'].data[k].vector.z
            # Infer the radius of the actual ellipse through this person's centre.
            a=lo;b=hi
            for _ in range(12):
                r=.5*(a+b)
                if (x/(94.4+r))**2+(y/(78.1+r))**2>1.:a=r
                else:b=r
            t=atan2(y/(78.1+r),x/(94.4+r))
            groundspeed=abs(spin)*math.hypot((94.4+r)*sin(t),(78.1+r)*cos(t))
            rate=groundspeed/size
            band=min(range(len(RATES)),key=lambda i:abs(rate-RATES[i]))
            idx=band*NFORMS+rng.randrange(NFORMS)
            for _ in range(8):
                if idx not in indices[-10:]:break
                idx=band*NFORMS+rng.randrange(NFORMS)
            indices.append(idx)
            allrates.append(abs(groundspeed-RATES[band]*size))
        walkidx.extend(indices)
        replace_bank(flow,walking,indices)
    for name in ('Watching the street from balconies','Spectators at the outer arches','People on the terraces'):
        obj=bpy.data.objects[name]
        indices=[]
        for _ in obj.data.vertices:
            idx=rng.randrange(IDLES)
            for _ in range(6):
                if idx not in indices[-9:]:break
                idx=rng.randrange(IDLES)
            indices.append(idx)
        standidx.extend(indices)
        replace_bank(obj,idle,indices)
    # These three temporary libraries were built solely for the route and
    # scatter calculations earlier in this clean build. After reassigning
    # the point clouds, exclude their 105 unused stand-ins from both saves.
    retired=0
    for name in ('Actors • avenue','Actors • shaded balconies','Actors • arcades'):
        bucket=bpy.data.collections.get(name)
        if not bucket or bucket.users:continue
        originals=list(bucket.objects)
        bpy.data.collections.remove(bucket)
        for obj in originals:
            if obj.users:continue
            me=obj.data
            bpy.data.objects.remove(obj)
            if me.users==0:bpy.data.meshes.remove(me)
            retired+=1
    log('Temporary figures released',retired)
    assert len(walkidx)==2039 and len(standidx)==1086
    assert len(set(walkidx))==len(walking.objects) and len(set(standidx))==len(idle.objects)
    s['City walkers']=len(walking.objects)
    s['City onlookers']=len(idle.objects)
    s['Building visitors']=len(standidx)
    s['Street clothes']='Moving pleated tunics, brooched mantles, veils, travelling hats, hand baskets and bundles.'
    log('Walker speed residual at the first keyframe, mean and maximum',np.mean(allrates),max(allrates))
    log(len(walkidx),'walking,',len(standidx),'standing,',len(walking.objects)+len(idle.objects),'original figures')
    s.frame_set(s.frame_current)
    bpy.context.view_layer.update()
