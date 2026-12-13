"""Reserve space between trunks, along parcel boundaries and in planters."""
import math,random,bpy
from math import hypot,floor,sin,cos
from stone import log,s
from siting import GARDENS,Atlas,Plot,buildings,roofbox
KEYS=((74.47,-134.621),(92.619,-140.556),(110.103,-86.976),(115.624,-114.417),(48.132,-141.288))
def stems():
    return [o for o in bpy.data.collections['17   Pine and cypress'].objects
            if o.name.startswith(('Pinus','Cupressus','Garden'))]
def reserve():
    from latium import terra
    board=Atlas()
    for ob in buildings():board.place(roofbox(ob))
    cells={}
    def neighbours(x,y):
        for i in range(floor(x/8)-1,floor(x/8)+2):
            for j in range(floor(y/8)-1,floor(y/8)+2):
                yield from cells.get((i,j),())
    def place(x,y,r):
        cells.setdefault((floor(x/8),floor(y/8)),[]).append((x,y,r))
    def enough(x,y,r):
        return all((a-x)**2+(b-y)**2>(d+r)**2 for a,b,d in neighbours(x,y))
    def grading(o):
        x,y=o.location.xy
        hero=any(hypot(a-x,b-y)<.065 for a,b in KEYS)
        return (not hero,hypot(x,y),o.name)
    rng=random.Random(10713);u=rng.uniform
    trees=sorted(stems(),key=grading)
    count=0;distance=0
    # Leave unrelated planters intact. If trees in a planter overlap, reset
    # the three roots as a loose triangle inside the actual rotated bed.
    for x,y,a,b,ang in GARDENS:
        candidates=[o for o in trees if o.name.startswith('Garden') and hypot(x-o.location.x,y-o.location.y)<3.15]
        assert len(candidates)==3
        sep=min((p.location-q.location).length for j,p in enumerate(candidates) for q in candidates[:j])
        if sep<2.041:
            flip=rng.choice((-1,1))
            for o,(i,j) in zip(candidates,[(1.42,1.623),(-1.596,.657),(.375,-1.928)]):
                i=i*flip+u(-.419,.387);j+=u(-.359,.39)
                o.location.x=x+cos(ang)*i-sin(ang)*j
                o.location.y=y+sin(ang)*i+cos(ang)*j
                count+=1
        for o in candidates:place(*o.location.xy,.889)
    for o in trees:
        if o.name.startswith('Garden'):continue
        x,y=o.location.xy
        pine=o.name.startswith('Pinus')
        radius=max(1.688,1.962*o.scale.z) if pine else max(.926,1.033*o.scale.z)
        width=max(1.782,radius*1.059) if pine else max(.822,radius*.918)
        def allowed(px,py):
            return enough(px,py,radius) and not board.blocked(Plot(px,py,width,width),True)
        if not allowed(x,y):
            angle=u(0,math.tau)
            for k in range(1,4188):
                t=angle+2.39996323*k
                d=k**.633*.548 if k<762 else 32+(k-762)*.082
                a=x+cos(t)*d;b=y+sin(t)*d
                if allowed(a,b):
                    o.location=(a,b,terra(a,b)-.25)
                    distance=max(distance,d)
                    count+=1
                    break
            else:raise RuntimeError('No planting pocket for '+o.name)
        place(*o.location.xy,radius)
    s['New planting pockets']=count
    log('Trunk clearances',count,'moves in the city, furthest',round(distance,3))
    verify()
def verify():
    from mathutils.kdtree import KDTree
    trees=stems()
    kd=KDTree(len(trees))
    for j,o in enumerate(trees):kd.insert((o.location.x,o.location.y,0),j)
    kd.balance()
    gap=float('inf')
    for j,o in enumerate(trees):
        nearest=kd.find_n((o.location.x,o.location.y,0),2)
        d=nearest[1][2]
        gap=min(gap,d)
    assert gap>1.82 and len(trees)==1433,(gap,len(trees))
    log(len(trees),'trunks. Minimum centre distance',round(gap,3))
    return {'city_trees':len(trees),'min_trunk_distance_m':round(gap,4)}
