"""Read the actual keyed paths and check the pedestrian centres on every frame."""
from stone import *
from mathutils.kdtree import KDTree

def curves(o):
    ad=o.animation_data
    return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves

def track(o):
    keys=o.data.shape_keys
    n=len(o.data.vertices)
    def position(k):
        a=np.empty(3*n,'f')
        k.data.foreach_get('co',a)
        return a.reshape(-1,3)[:,:2]
    def samples(fc):
        assert fc
        return np.array([fc.evaluate(f) for f in range(1,1001)],'f')[:,None]
    base=position(keys.key_blocks[0])
    x=base[None,:,0];y=base[None,:,1]
    for k in keys.key_blocks[1:]:
        delta=position(k)-base
        weight=samples(curves(keys).find(k.path_from_id('value')))
        x=x+weight*delta[:,0]
        y=y+weight*delta[:,1]
    rot=samples(curves(o).find('rotation_euler',index=2))
    c=np.cos(rot);q=np.sin(rot)
    xy=np.stack((c*x-q*y,c*y+q*x),axis=2)
    assert np.isfinite(xy).all()
    return xy

def verify():
    tracks=[track(o) for o in bpy.data.objects if o.name.startswith('Platea pedestrians ')]
    assert len(tracks)==6
    xy=np.concatenate(tracks,axis=1)
    assert xy.shape==(1000,2039,2)
    speeds=np.linalg.norm(np.diff(xy,axis=0),axis=2)*25
    assert speeds.min()>.54 and speeds.max()<1.36
    posts=[offset(a,0,18.3) for j,a in enumerate(evenly(112.4,96.1,160)[:-1]) if j%40 not in (0,1,39)]
    pillars=KDTree(len(posts))
    for j,p in enumerate(posts):pillars.insert(p,j)
    pillars.balance()
    nearest=999;stone=999
    for frame in xy:
        pts=[(x,y,0.) for x,y in frame.tolist()]
        tree=KDTree(len(pts))
        for i,p in enumerate(pts):tree.insert(p,i)
        tree.balance()
        nearest=min(nearest,min(tree.find_n(p,2)[1][2] for p in pts))
        stone=min(stone,min(pillars.find(p)[2] for p in pts))
    stat=dict(visitors=xy.shape[1],frames=len(xy),min_distance_m=round(nearest,4),
              min_post_center_m=round(stone,4),min_speed_m_s=round(float(speeds.min()),4),
              max_speed_m_s=round(float(speeds.max()),4))
    print('Street paths',stat,flush=True)
    assert nearest>.64 and stone>.789
    return stat
