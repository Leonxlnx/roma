"""Balcony life and small-scale roof details for the houses nearest the plaza."""
from romans import *
from siting import buildings

def threshold(g,x,z,width):
    # The board remains part of the finished balcony. Its corners give the
    # position and outward facing after changes of parcel, eaves and storey.
    if not hasattr(g,'balconies'):g.balconies=[]
    g.balconies.append(len(g.v))
    g.box(x,.417,z+.236,min(.744,width*.87),.489,.021,'Oak')

def restore(g,me):
    if not hasattr(g,'balconies'):return
    marks=[]
    for i in g.balconies:
        a,b,c,d=[V(v) for v in g.v[i+4:i+8]]
        along=b-a
        marks.extend([*(sum([a,b,c,d],V((0,0,0)))*.25),atan2(along.y,along.x)])
    me['Loggias']=marks

def watchers():
    from latium import CITY
    state=random.getstate()
    random.seed(86497)
    actors=bank('Actors • shaded balconies',[0,19,0,17])
    random.setstate(state)
    rng=random.Random(93867)
    pts=[]
    for ob in buildings():
        if 'Loggias' not in ob.data:continue
        featured=ob.data.name.startswith('Insula 03 ')
        marks=tuple(ob.data['Loggias'])
        for j in range(0,len(marks),4):
            if not featured and rng.random()<.297:continue
            local=V(marks[j:j+3])
            local.z*=ob.scale.z
            rot=ob.rotation_euler.z
            p=ob.location+Matrix.Rotation(rot,3,'Z')@local
            yaw=marks[j+3]+rot+rng.uniform(-.255,.239)
            h=rng.uniform(.867,1.043)
            pts.append((p,(0,0,yaw),(h*.928,h*.86,h),rng.randrange(36)))
    ob=scatter('Watching the street from balconies',CITY,actors,pts)
    s['Balcony visitors']=len(pts)
    log(len(pts),'animated balcony onlookers')

def laundry(g,x,y,z,w,d,height):
    rng=random.Random(67631+round(w*3917+d*212))
    if w<.91 or rng.random()>.694:return
    top=z+height-.113
    def point(a):return V((x+w*a,y-d+.046,top-.161*(1-a*a)))
    g.wire([point(a) for a in np.linspace(-1.,1.,26)],.01,'Rope',5)
    n=2 if w<1.6 else 3
    for j in range(n):
        if j==1 and rng.random()<.611:continue
        a=-.79+1.57*j/n+rng.uniform(-.031,.076)
        b=min(.867,a+rng.uniform(.69,1.301)/n)
        drop=rng.uniform(.673,1.224)
        fold=rng.uniform(-.13,.14)
        rows=[]
        for k in range(10):
            t=k/9
            row=[]
            for l in range(14):
                u=l/13
                q=point(mix(a,b,u))
                q.y+=.033*cos(u*21+t*3)+.008*sin(u*37-t*3)+fold*t*t
                q.z+=.028*sin(7*u+t)*t-drop*t-.016*sin(pi*u)
                q.x+=.125*t+.022*cos(t*4+u*5)
                row.append(q)
            rows.append(row)
        shade=rng.choice(['Sail0','Sail2','Sail1','Saffron','Stola13','Stola6','Wine'])
        g.patch(rows,shade,sm=True)
        for t in (a,b):
            q=point(t)
            g.beam(q-Z*.06,q+Z*.047,.019,'Oak',5)
        g.wire(rows[-1],.008,'Stola3' if shade not in ('Saffron','Wine') else 'Sail1',4)

def dove(g,p,rng):
    # Folded tapered primaries, two bands on the coverts, bent legs and toes.
    first=len(g.v)
    coat=rng.choice(['Dove','Plinth','Lime4','Stola1'])
    g.ball(0,-.013,.129,.072,.126,.069,coat,12,8)
    g.beam((0,-.067,.135),(0,-.111,.222),.063,coat,11,.039)
    g.ball(0,-.104,.198,.045,.052,.04,'Verdigris',10,6)
    for h in (-1,1):
        g.beam((h*.023,.018,.104),(h*.021,.043,.049),.011,coat,5,.0085)
        g.beam((h*.021,.043,.049),(h*.026,-.008,.008),.006,'Tile1',5)
        for v in (-1,1):g.beam((h*.026,-.008,.008),(h*.026+v*.013,-.041,.006),.004,'Tile1',5,.0021)
        g.ball(h*.056,.015,.141,.029,.094,.05,coat,8,7)
        g.beam((h*.067,.022,.142),(h*.031,.184,.098),.032,'Basalt',8,.012)
        for j in range(2):
            a=.036+.027*j
            g.beam((h*.077,a,.177),(h*.078,a+.037,.116),.007,'Wing',4)
    for j in range(7):
        a=(j-3)*.008
        g.beam((a,.082,.132),(a*1.84,.182+.028*cos(23*a),.104),.01,'Basalt' if j%2 else coat,5,.0067)
    neck=len(g.v)
    g.ball(0,-.117,.233,.044,.049,.043,coat,13,7)
    g.beam((0,-.148,.23),(0,-.207,.218),.013,'Basalt',6,.003)
    for side in (-1,1):
        g.ball(.042*side,-.13,.24,.0059,.006,.007,'Wing',7,4)
    turn=rng.uniform(-1.36,1.36)
    g.transform(neck,(0,-.115,0),turn)
    for j in range(neck,len(g.v)):
        x,y,z=g.v[j]
        g.v[j]=(x-.115*sin(turn),y+.115*cos(turn),z)
    g.transform(first,p,rng.uniform(0,tau),rng.uniform(.884,1.091))

def ridge(g,phase,z,width,style,hood):
    rng=random.Random(344381+style*73)
    if style!=3 and rng.random()<.43:return
    def line(x):return z+.194+.032*sin(x*1.14+phase)+.024*sin(x*.433)
    sign=1 if hood is None or hood<0 else -1
    for j in range(3 if style==3 else rng.randrange(1,4)):
        x=sign*(width-.156-j*.482)
        if abs(x)>width or (hood is not None and abs(x-hood)<1.164):continue
        dove(g,(x,.0,line(x)),rng)
        g.perched=getattr(g,'perched',0)+1
