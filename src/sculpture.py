"""Silhouette, drapery and carved ornament."""
from stone import *
def volute(g,x,y,z,r,m):
    g.beam((x,y+.17,z),(x,y,z),r,m,22)
    g.beam((x,y,z),(x,y-.025,z),r*.84,m,22)
    pts=[]
    for i in range(42):
        a=i/41
        pts.append((x+r*(1-.88*a)*cos(a*tau*1.72+pi/2),y-.049,z+r*(1-.88*a)*sin(a*tau*1.72+pi/2)))
    g.wire(pts,r*.113,m,6)
    g.ball(x,y-.05,z,r*.22,r*.16,r*.22,m,8,4)
def acanthus(g,x,y,z,sz,m):
    for layer,count in [(0,10),(1,8)]:
        for i in range(count):
            angle=tau*(i+.48*layer)/count
            c=polar(angle,1);u=polar(angle+pi/2,1);cen=V((x,y,z))
            rows=[]
            for h,r,w in [(0,.46,.04),(.11,.49,.159),(.245,.525,.186),(.32,.566,.14),(.40,.622,.095),(.38,.70,.037),(.34,.704,.015)]:
                p=cen+(c*(r+.046*layer)+Z*(h+.226*layer))*sz
                rows.append([tuple(p+sz*(u*w*j/2+c*.044*(1-abs(j/2))*.93**layer-Z*.04*abs(j/2))) for j in range(-2,3)])
            g.patch(rows,m,sm=True)
def capital(g,x,y,z,order,r=.5,m='Cornice',detail=True):
    k=r/.5
    i=len(g.v)
    if order==0:
        pr=[(0,.448),(.035,.484),(.076,.488),(.106,.462),(.146,.466),(.172,.502),(.196,.49),(.22,.526),(.302,.624),(.347,.646),(.372,.624),(.394,.654)]
        g.lathe(0,0,0,pr,m,24)
        g.box(0,0,.49,1.39,1.39,.202,m,.014)
        g.box(0,0,.63,1.48,1.48,.085,m,.011)
    elif order==1:
        g.lathe(0,0,0,[(0,.457),(.05,.502),(.11,.478),(.19,.494),(.24,.563),(.308,.592),(.379,.567),(.417,.65),(.498,.638)],m,24)
        g.box(0,0,.475,1.28,1.12,.16,m,.018)
        g.box(0,0,.577,1.451,1.323,.06,m,.009)
        g.box(0,0,.642,1.49,1.39,.079,m,.011)
        for h in [-1,1]:
            volute(g,h*.539,-.652,.375,.222,m)
            g.beam((h*.54,-.54,.375),(h*.54,.5,.375),.192,m,12)
        for j in range(7):
            a=pi*(-.8+j*.1)
            g.ball(cos(a)*.56,sin(a)*.56,.277,.057,.061,.084,m,7,4)
    else:
        g.lathe(0,0,0,[(0,.457),(.05,.493),(.092,.478),(.149,.471),(.39,.5),(.53,.535),(.71,.61),(.798,.668),(.843,.635),(.87,.652)],m,18)
        if detail:acanthus(g,0,0,.072,1,m)
        else:g.lathe(0,0,0,[(.19,.47),(.39,.6),(.446,.552),(.459,.509),(.656,.689),(.7,.57)],m,14,False)
        for h in [-1,1]:
            g.wire([(h*.27,-.47,.397),(h*.375,-.565,.588),(h*.557,-.618,.765)],.056,m,6)
            if detail:volute(g,h*.616,-.661,.724,.129,m)
        g.box(0,0,.887,1.452,1.452,.092,m,.013)
        g.box(0,0,.968,1.54,1.54,.089,m,.011)
        if detail:g.ball(0,-.744,.849,.126,.062,.141,m,8,4)
    g.transform(i,(x,y,z),0,k)
def column(g,x,y,z,h,order=2,r=.51,m='Cornice',detail=True,shaft=None):
    if shaft is None:shaft=m
    k=r/.5
    crown=(.679 if order<2 else 1.014)*k
    g.box(x,y,z+.112*k,1.412*k,1.412*k,.224*k,m,.013*k)
    g.lathe(x,y,z,[(a*k,b*k) for a,b in [(.22,.679),(.285,.682),(.334,.624),(.362,.588),(.389,.586),(.418,.569),(.448,.594),(.484,.626),(.519,.621),(.562,.56),(.586,.544),(.633,.512)]],m,20 if detail else 14)
    start=.625*k
    if detail:
        cnt=max(3,round((h-crown-start)/.84))
        for j in range(cnt):
            w=(h-crown-start)/cnt
            radius=lambda b:r*(1.008-.113*b+.026*sin(pi*b))
            r1,r2=radius(j/cnt),radius((j+1)/cnt)
            g.lathe(x,y,z+start+j*w,[(0,r1-.009),(.012,r1),(w-.012,r2),(w,r2-.009)],shaft,20)
    else:
        g.cyl(x,y,z+start,r,h-start-crown,shaft,14,r*.9)
    capital(g,x,y,z+h-crown,order,r,m,detail)

def statue(variant=0,m='Marble',gallery=False):
    g=G();sg=(-1 if variant%2 else 1)
    # Sandalled feet
    for side in (-1,1):
        g.ball(side*.188,-.123+side*.082*sg,.072,.118,.218,.088,m)
        g.cyl(side*.18,side*.08*sg,.1,.092,.35,m,9,.128)
    # Sculpted long pleated robe with a folded edge and asymmetric hips
    pleat=[]
    for z,rx,ry,cx,cy,depth in [(.135,.429,.355,.014,-.032,.053),(.227,.427,.352,0,-.028,.051),(.58,.39,.348,0,.044,.047),(.87,.362,.297,.049,.008,.036),(1.21,.331,.27,.046,0,.043),(1.367,.343,.26,0,0,.041),(1.425,.324,.251,0,0,.018),(1.58,.365,.263,-.02,0,.035),(1.79,.46,.285,-.029,-.01,.028),(1.93,.487,.22,-.043,.005,.033),(2.03,.272,.14,-.029,.03,.018)]:
        row=[]
        for i in range(40):
            a=tau*i/40
            f=depth*(.71*sin(13*a+.47*z)+.43*sin(8*a+1.54*z))
            row.append((cx*sg+(rx+f)*cos(a),cy+(ry+f)*sin(a),z+.023*sin(a*3+z)))
        pleat.append(row)
    g.patch(pleat,m,True,True,True)
    # Cross-body folds and hanging mantle
    for i in range(0 if gallery else 6):
        w=i*.058
        pts=[(sg*x,y,z) for x,y,z in [(-.445,-.097,1.49-w),(-.315,-.214,1.37-w),(-.085,-.306,1.315-w),(.144,-.292,1.39-w*.66),(.319,-.23,1.724-w*.56),(.41,-.119,1.982-w*.35)]]
        g.wire(pts,.05,m,7)
    for i in range(0 if gallery else 3):
        g.wire([(sg*.41,-.105+i*.047,1.899),(sg*.397,-.081+i*.041,1.53),(sg*(.35+.042*i),-.078,1.152),(sg*(.406+.033*i),-.117,.744)],.092,m,8)
    # Neck, inclined face, nose, ears and curls
    g.cyl(-.041,0,1.96,.122,.247,m,12,.135)
    k=len(g.v)
    g.ball(0,-.035,2.284,.192,.204,.252,m,14,9)
    g.ball(0,-.105,2.196,.148,.144,.146,m,11,7)
    g.beam((0,-.224,2.341),(0,-.287,2.226),.022,m,10,.027)
    g.ball(0,-.279,2.221,.033,.025,.02,m,10,5)
    for a in [-1,1]:
        g.ball(.024*a,-.261,2.208,.024,.021,.017,m,10,4)
        g.ball(.089*a,-.188,2.224,.065,.041,.067,m,10,7)
        g.wire([(.019*a,-.239,2.287),(.057*a,-.247,2.299),(.113*a,-.226,2.29),(.141*a,-.198,2.284)],.009,m,6)
        g.ball(.068*a,-.231,2.282,.039,.017,.013,m,10,5)
        g.ball(.069*a,-.247,2.281,.009,.006,.009,'Plinth' if m=='Marble' else m,8,4)
        g.wire([(0,-.25,2.156),(.019*a,-.254,2.164),(.047*a,-.25,2.155),(.062*a,-.24,2.153)],.011,m,7)
    for h in (-1,1):
        g.ball(.183*h,-.024,2.271,.038,.043,.074,m,6,4)
        g.ball(.076*h,-.218,2.311,.067,.022,.021,m,8,4)
    g.ball(0,-.247,2.15,.064,.016,.012,m,8,4)
    g.ball(0,.004,2.398,.209,.204,.157,m,12,7)
    for i in range(14):
        a=i*tau/14
        g.ball(.182*cos(a),.188*sin(a),2.394+.069*sin(a+pi),.061,.066,.059,m,7,4)
    if variant in (2,3):
        g.ball(0,.147,2.341,.156,.144,.221,m,11,7)
        g.ball(-.008,.188,2.499,.148,.133,.139,m,10,6)
    for j in range(24):
        a=tau*j/24
        g.wire([(.178*cos(a+.323*b),.192*sin(a+.323*b),2.511-.141*b+.032*sin(4*b)-.032*sin(a)) for b in [0,.2,.4,.6,.8,1]],.029,m,6)
    g.transform(k,(-.04,0,.528),.22*sg,(.81,.815,.784))
    for a in [-1,1]:
        shoulder=(a*.404,.01,1.842)
        elbow=(a*.561,-.103,1.489)
        hand=(a*.268,-.359,1.313)
        if a==sg:
            elbow=(a*.646,-.101,1.655)
            hand=(a*.758,-.303,1.893)
            if variant==1:hand=(a*.763,-.415,1.614)
            if variant==2:hand=(a*.521,-.334,1.327)
            if variant==3:
                elbow=(a*.706,-.068,1.897);hand=(a*.771,-.363,2.208)
        g.beam(shoulder,elbow,.174,m,11,.112)
        g.ball(*elbow,.119,.122,.119,m,9,5)
        g.beam(elbow,hand,.106,m,10,.065)
        g.ball(*hand,.068,.064,.082,m,9,6)
        palm=(V(hand)-V(elbow)).normalized()
        for digit in range(4):
            q=V(hand)+palm*.028+X*(digit-1.5)*.021
            g.beam(q,q+palm*(.098-.008*abs(digit-1.5))-Y*.027,.019,m,7,.013)
        g.beam(V(hand)-palm*.024,V(hand)-V((a*.074,.027,-.058)),.026,m,7,.019)
        g.ball(*shoulder,.18,.202,.145,m,10,6)
    if gallery:
        from garlands import attributes,stole
        stole(g,sg,variant,m)
        attributes(g,variant,sg)
    for i in range(0 if gallery else 7):
        a=i*.015
        g.wire([(sg*.367,-.147,1.636-a),(sg*.255,-.27,1.239-a),(-sg*.041,-.342,1.073-a),(-sg*.285,-.247,1.031-a)],.014,m,6)
    g.transform(0,sc=(.861,.917,1.034))
    return g
def medallion(g,x,y,z,r,stone=False):
    a,b,c=('Cornice','Plinth','Marble') if stone else ('Gold','Copper','Gilt')
    i=len(g.v)
    g.beam((0,.09,0),(0,-.012,0),1,b,48,.99)
    g.beam((0,0,0),(0,-.055,0),.96,a,48,.95)
    g.beam((0,-.049,0),(0,-.1,0),.897,b,48,.875)
    for rad,depth,t,m in [(.965,-.059,.024,c),(.87,-.094,.018,a),(.515,-.098,.023,a),(.282,-.135,.038,c)]:
        g.wire([(rad*cos(i*tau/48),depth,rad*sin(i*tau/48)) for i in range(49)],t,m,5)
    for j in range(24):
        t=tau*j/24
        g.ball(.799*cos(t),-.105,.799*sin(t),.039,.028,.039,a,6,3)
        p=[(d*cos(t+u),y1,d*sin(t+u)) for d,u,y1 in [(.36,-.093,-.14),(.713,0,-.13),(.36,.093,-.14),(.24,0,-.18)]]
        g.poly(p,a)
    g.ball(0,-.13,0,.248,.135,.248,c,16,8)
    g.transform(i,(x,y,z),0,r)
