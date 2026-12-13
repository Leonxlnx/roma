"""Rings of seating, podium, processional doors and the vomitoria."""
from arcades import *
SEATS='05   Cavea  •  marble tiers'
BOWL='06   Podium and arena'
ENTRY='07   Porta and cryptoporticus'
ROYAL='08   Pulvinar'
PORT='09   Upper colonnade'
A0,B0=41.55,24.6
# radius offset, base height, depth and rise, rows, aisles
tiers=[(1.25,4.26,1.03,.456,4,20),(6.95,6.61,.76,.477,8,24),(14.55,11.50,.735,.48,14,32),(27.11,22.51,.727,.58,11,40),(37.55,29.7,.657,.595,11,40)]
def bowl(a,r,z=0):return offset(a,z,r,A0,B0)
def inpose(a,r,z=0):
    return bowl(a,r,z), tangent(a,A0+r,B0+r)+pi
def sectorlist(r,n):return evenly(A0+r,B0+r,n)
def band(g,r,z,w,h,m,n=240):
    g.rim(A0+r,B0+r,z,w,h,m,n)
def parapet(g,r,z,h=.72):
    band(g,r,z,.279,h,'Cornice')
    band(g,r-.055,z+h-.082,.396,.095,'Marble')
    band(g,r-.04,z,.371,.095,'Plinth')
    band(g,r-.021,z+h-.188,.322,.032,'Porphyry')
def steps():
    random.seed(27)
    for k,(r,z,w,h,rows,n) in enumerate(tiers):
        g=G();wood=k==4
        for row in range(rows):
            d=r+w*row;c=z+h*row
            band(g,d,c-.416,w+.026,h+.411,'Umber' if wood else 'Lime1',n*6)
            band(g,d-.019,c+h-.102,w+.017,.109,'Oak' if wood else 'Marble',n*6)
            band(g,d-.01,c+h-.142,.045,.038,'Umber' if wood else 'Plinth',n*6)
        for a in sectorlist(r+w*rows*.5,n)[:-1]:
            for row in range(rows):
                d=r+w*row;c=z+h*row
                i=len(g.v)
                g.box(0,-w*.266,h*.24,1.22 if k>0 else 1.046,w*.54,h*.529,'Oak' if wood else 'Lime2')
                g.transform(i,*inpose(a,d,c))
        if k<4:
            rr,zz,*_=tiers[k+1]
            band(g,d+w,c+h-.7,rr-(d+w)+.07,.7,'Lime3')
            if k!=2:
                band(g,rr-.22,c+h-.24,.26,zz-(c+h)+.25,'Plinth')
                parapet(g,rr-.24,zz-.102,.352 if k==0 else .474)
        else:
            band(g,44.72,34.2,.81,8.05,'Tufa')
        g.obj(['I   Podium','II  Maenianum primum','III  Secundum imum','IV  Secundum summum','V   In ligneis'][k],SEATS)
    log('Cavea stepped in five orders')
def tallgates(g,central=False):
    w=6.9 if central else 4.65
    r=2.27 if central else 1.285
    spr=2.48 if central else 1.953
    h=6.64 if central else 4.05
    arch(g,w,.01,spr,r,.567 if central else .497,h,.966,0,'Cornice',True)
    for side in (-1,1):
        for i in range(8):
            x=side*r*(i+.5)/8
            height=spr+sqrt(r*r-x*x)
            g.box(x,.332,height/2,r/8-.012,.193,height,'Umber' if i in (0,7) else 'Oak',.006)
        for z in [.21,spr*.438,spr*.906,spr+.48]:
            g.box(side*r*.5,.191,z,r-.05,.113,.113,'Copper',.012)
            for i in range(1,8):
                g.ball(side*r*i/8,.125,z,.033,.024,.033,'Gilt',5,3)
        g.box(side*r*.066,.211,spr*.5,r*.12,.15,spr,'Copper')
        g.wire([(side*r*.215+.128*cos(a),.079,spr*.574+.128*sin(a)) for a in np.linspace(0,tau,22)],.023,'Bronze',7)
        g.box(side*r*.215,.102,spr*.574+.129,.107,.079,.084,'Gilt')
    ring(g,0,.148,spr,r-.151,.141,.182,'Bronze')
    if central:
        for sign in (-1,1):
            column(g,sign*2.965,-.179,.053,5.463,2,.359,'Marble',True,'Porphyry')
            g.box(sign*3.294,-.041,2.127,1.21,.893,4.243,'Plinth')
        mould(g,w+.862,5.531,[(.202,.636),(.093,.735),(.668,.539),(.11,.673),(.144,.758),(.128,.855)],'Cornice',1.125)
        g.box(0,-.55,6.187,6.517,.072,.624,'Porphyry')
        script(g,'SPQR',0,-.622,5.992,.372,'Gilt')
        for side in [-1,1]:
            laurel(g,side*1.622,-.608,6.212,.194,'Gold',0)
            g.box(side*2.755,-.108,6.993,.768,.76,.498,'Marble',.025)
            g.lathe(side*2.755,-.108,7.23,[(0,.245),(.069,.29),(.173,.113),(.269,.121),(.396,.305),(.622,.397),(.62,.34),(.435,.253)],'Bronze',14)
def podium():
    random.seed(15)
    g=G()
    # Full depth arena disc
    g.cyl(0,0,-.52,1,.53,'Arena',192);g.transform(0,sc=(A0+1.3,B0+1.3,1))
    g.obj('Sand floor',BOWL)
    g=G()
    band(g,.42,3.98,.89,.28,'Marble')
    band(g,.0,4.112,1.341,.181,'Marble')
    band(g,-.117,4.212,.415,.148,'Lime2')
    band(g,-.038,4.358,.153,.104,'Bronze')
    band(g,.052,4.779,.097,.068,'Gilt')
    g.obj('Arena lip',BOWL)
    g=G()
    for i in range(160):
        a=i*tau/160
        p,yaw=inpose(a,.114,4.34)
        q,yaw=inpose(a+tau/160,.114,4.34)
        g.cyl(*p,.036,.511,'Bronze',7)
        g.ball(p.x,p.y,4.894,.056,.056,.079,'Gold',6,4)
        g.beam(p+Z*.049,q+Z*.431,.015,'Bronze',5)
        g.beam(p+Z*.431,q+Z*.049,.015,'Bronze',5)
    g.obj('Crossed bronze arena railing',BOWL)
    g=G()
    # Gate sills integrated into the marble podium
    spans=[]
    for i in range(16):
        a=i*tau/16
        central=i%8==0
        d=3.28 if central else 2.07
        dt=d/math.hypot(A0*sin(a),B0*cos(a))
        spans.append((a-dt,a+dt))
        part=G();tallgates(part,central)
        p,yaw=inpose(a,-.42 if central else -.155,0)
        g.add(part,p,yaw)
    for i,(_,a) in enumerate(spans):
        b=spans[(i+1)%16][0]+(tau if i==15 else 0)
        n=15
        for r,z,w,h,m in [(.065,.004,1.351,4.157,'Plinth'),(-.095,0,.271,.308,'Plinth'),(-.124,.317,.312,.12,'Marble'),(-.03,.448,.209,.361,'Porphyry'),(-.074,.832,.179,.103,'Marble'),(-.072,3.569,.263,.102,'Cornice'),(-.028,3.68,.169,.261,'Porphyry'),(-.124,3.967,.41,.162,'Marble')]:
            g.rim(A0+r,B0+r,z,w,h,m,n,a,b)
        cnt=round((bowl(b,0)-bowl(a,0)).length/2.368)
        for k in range(cnt):
            f=a+(b-a)*k/cnt;l=a+(b-a)*(k+1)/cnt
            g.rim(A0,B0,.95,.191,2.589,choice(['Marble','Cornice','Marble','Lime5']),3,f+.00052,l-.00052)
            p,yaw=inpose(f,.005,0)
            g.cyl(*p,.068,3.567,'Siena',8)
            if k%3==1:
                idx=len(g.v)
                laurel(g,0,-.086,2.264,.521,'Gilt',0)
                g.box(0,-.058,2.266,.653,.067,.657,'Porphyry',.041)
                g.ball(0,-.132,2.266,.164,.081,.164,'Gold',8,5)
                g.transform(idx,*inpose((f+l)*.5,0))
    g.obj('Portae  •  sixteen gates and marble revetment',BOWL)
def trimwall(g,w,z,y,h,m):
    g.box(0,y+.045,z+h*.5,w,.09,h,m)
    for off in [z+.075,z+h-.075]:g.box(0,y,off,w,.058,.067,'Gilt')
def vomitoria():
    random.seed(9)
    r=26.25;z=18.22
    n=40
    sector=sectorlist(r,n);w=(bowl(sector[1],r)-bowl(0,r)).length
    g=G()
    arch(g,w+.087,0,1.947,1.303,.442,4.283,.847,0,'Cornice',True)
    for side in (-1,1):
        x1=side*(w*.5-.371)
        g.box(x1,.004,1.982,.423,.244,3.983,'Marble',.012)
        x=side*(w*.25+.58)
        g.box(x,-.041,1.97,w*.5-2.117,.12,2.761,'Cinnabar',.017)
        g.box(x,-.114,1.976,w*.5-2.314,.052,2.531,'Porphyry')
        for j in [-1,1]:
            g.box(x+j*(w*.25-1.228),-.16,1.971,.042,.034,2.297,'Gilt')
            g.box(x,-.16,1.971+j*1.154,w*.5-2.41,.03,.044,'Gilt')
        laurel(g,x,-.195,2.03,.761,'Embroidery',0)
        script(g,'SPQR',x,-.227,1.867,.237,'Gold')
        g.box(x1,-.04,.248,.746,.41,.491,'Plinth',.026)
    mould(g,w+.06,3.702,[(.074,.21),(.13,.25),(.221,.16),(.073,.33),(.081,.44)],'Marble')
    mesh=g.mesh('Vomitorium • red panels')
    for j in range(n):
        pos,yaw=inpose(sector[j],r,z)
        instance(mesh,'Vomitorium  '+roman(j+1),ENTRY,pos,yaw)
        if j==20:continue
        g=G()
        g.box(0,4,1.712,3.224,.27,3.721,'Aperture')
        for sign in (-1,1):g.box(sign*1.433,2.411,1.77,.27,3.201,3.558,'Tufa')
        g.box(0,2.404,3.422,3.29,3.281,.218,'Plinth')
        g.box(0,2.578,-.164,3.164,3.678,.337,'Basalt')
        g.obj('Gallery passage',ENTRY,pos,yaw)
    # Main passage facing east. Mosaic band, fresco dado, vaulted ceiling
    pos,yaw=inpose(pi,r,z)
    g=G()
    for j in range(9):
        y=1.697+j*1.721
        g.box(0,y,-.211,3.204,1.726,.431,'Mosaic0')
        for k in [-1,1]:
            g.box(k*1.067,y,.009,.357,1.722,.014,'Mosaic2')
            for u in [-1,1]:g.box(k*1.067+u*.121,y,.019,.035,1.722,.009,'Mosaic3')
            for i in range(6):
                a=k*1.067; b=y+(i-2.5)*.286
                g.poly([(a-.09,b,.026),(a,b-.107,.026),(a+.09,b,.026),(a,b+.107,.026)],'Mosaic1')
            g.box(1.47*k,y,.981,.316,1.732,1.967,'Tufa')
            for d,z0,h,m in [(1.273,.147,.289,'Plinth'),(1.296,.566,.541,'Indigo'),(1.273,.889,.078,'Siena'),(1.291,1.381,.866,'Cinnabar'),(1.278,1.827,.028,'Gilt'),(1.241,1.929,.15,'Cornice')]:
                g.box(k*(d+.048),y,z0,.096,1.723,h,m,.007)
            g.box(k*1.279,y,1.402,.048,1.323,.697,'Porphyry')
            g.box(k*1.237,y+.846,1.002,.154,.156,1.997,'Lime0',.016)
        if j%2==0:
            g.cyl(0,y,.009,.599,.011,'Mosaic1',32)
            g.cyl(0,y,.019,.552,.009,'Mosaic3',32)
            g.cyl(0,y,.028,.509,.007,'Mosaic2',32)
            for i in range(16):
                a=tau*i/16
                g.poly([(0,y,.038),(.18*cos(a-.197),y+.18*sin(a-.197),.038),(.448*cos(a),y+.448*sin(a),.038),(.18*cos(a+.197),y+.18*sin(a+.197),.038)],'Mosaic0')
        ring(g,0,y-.865,1.943,1.306,.321,1.743,'Tufa',24)
        ring(g,0,y+.771,1.943,1.204,.11,.153,'Cornice',24)
        for m in range(14):
            a=m*pi/14
            ring(g,0,y-.69,1.943,1.274,.049,1.398,'Plinth',3,lo=a+.008,hi=a+pi/14-.008)
            ring(g,0,y-.63,1.943,1.258,.039,1.27,'Tufa',3,lo=a+.031,hi=a+pi/14-.031)
    g.obj('The eastern passage • cut stone and mosaic',ENTRY,pos,yaw)
    # Bounced light entering through the opening, subtle warm lantern pools
    for j in range(4):
        x=-69.55-j*3.441
        le=bpy.data.lights.new('Reflected warm light','POINT')
        le.energy=39 if j>0 else 18;le.color=(1,.54,.243);le.shadow_soft_size=.82
        instance(le,'Reflected light  '+str(j),ENTRY,(x,.67,20.449))
def portico():
    g=G()
    r=36.55;z=29.194
    n=100;sec=sectorlist(r,n)
    for j in range(n):
        p,yaw=inpose(sec[j],r,z)
        # shafts along the highest tier
        idx=len(g.v)
        column(g,0,0,0,10.228,2,.375,'Cornice',False,'Marble' if j%5 else 'Siena')
        g.transform(idx,p,yaw)
    for d,h,rise,m in [(-.59,39.414,.253,'Cornice'),(-.711,39.661,.122,'Marble'),(-.61,39.775,.564,'Cinnabar'),(-.688,40.293,.219,'Cornice'),(-.753,40.475,.124,'Plinth'),(-.861,40.583,.29,'Marble')]:
        band(g,r+d,h,1.835,rise,m,300)
    # Roof slopes, radial rafters and eaves
    g.rimprof(A0,B0,[(35.554,40.861),(49.109,45.297),(49.109,45.95),(35.554,41.225)],'Tile1',300)
    for i in range(17):
        d=35.55+i*.78
        band(g,d,41.224+i*.2716,.083,.086,'Tile3',300)
    for j in range(600):
        a=tau*j/600
        g.beam(bowl(a,35.577,41.248),bowl(a,49.12,45.956),.087,'Tile4' if j%3 else 'Tile2',5,cap=False)
        if j%2==0:g.beam(bowl(a,36.018,40.556),bowl(a,45.16,43.525),.162,'Oak',4,smooth=False)
    g.obj('Summa cavea • portico and tegulae',PORT)
def interior():
    log('Podium and arena')
    podium()
    steps()
    vomitoria()
    portico()
    log('Interior stone complete')
