"""Reopen the area crowds and verify clothing, seating and motion without rendering."""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from via import WALK,REST,RATES,NFORMS,IDLES
from tribune import TRIBUNE,neighbour_index,fit_shoulders

def check_cloth(actor):
    me=actor.data
    first=me['Lower faces'];end=first+me['Tunic faces']
    legs=[tuple(p.vertices) for p in me.polygons[:first]]
    fabric=[tuple(p.vertices) for p in me.polygons[first:end]]
    assert len(legs)>80 and len(fabric)>700
    buf=np.empty(3*len(me.vertices),'f')
    profiles=[]
    for key in me.shape_keys.key_blocks:
        key.data.foreach_get('co',buf)
        assert np.isfinite(buf).all()
        profiles.append(buf.reshape(-1,3).copy())
    tests=0
    for j,b in enumerate(profiles):
        prev=profiles[j-1]
        for sub,pose in enumerate([b,(b+prev)*.5]):
            pts=pose.tolist()
            bv=BVHTree.FromPolygons(pts,legs)
            cloth=BVHTree.FromPolygons(pts,fabric)
            overlaps=bv.overlap(cloth)
            assert not overlaps,(actor.name,j,sub,len(overlaps))
            tests+=1
    return tests

def check_motion(actor):
    me=actor.data
    anim=me.shape_keys.animation_data
    curves=anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
    assert len(curves)==len(me.shape_keys.key_blocks)-1
    period=actor.get('Period',actor.get('Cycle'))
    values=np.zeros(1000)
    for f in curves:
        assert len(f.keyframe_points)==4 and len(f.modifiers)==1
        assert f.modifiers[0].type=='CYCLES'
        frames=[k.co.x for k in f.keyframe_points]
        assert abs(period-(frames[-1]-frames[0]))<.00015
        assert all(k.interpolation=='LINEAR' for k in f.keyframe_points)
        assert [k.co.y for k in f.keyframe_points]==[0,1,0,0]
        v=np.fromiter((f.evaluate(j) for j in range(1,1001)),float,count=1000)
        assert np.max(v)>.4 and np.min(v)>=-.0001
        values+=v
    # The unkeyed rest pose carries any remaining weight.
    assert values.max()<=1.002,(actor.name,values.max())
    return float(max(values.max()-1.,0.))

def bank_use(obj,expected):
    modifier=next(m for m in obj.modifiers if m.type=='NODES')
    source=next(k for k in modifier.node_group.nodes if k.type=='COLLECTION_INFO')
    bank=source.inputs['Collection'].default_value
    assert modifier.show_render and bank.name==expected
    assert source.inputs['Separate Children'].default_value
    n=len(obj.data.vertices)
    ids=np.empty(n,'i')
    obj.data.attributes['actor'].data.foreach_get('value',ids)
    assert ids.min()>=0 and ids.max()<len(bank.objects)
    return list(map(int,ids))

def check_spacing(obj):
    me=obj.data
    coords=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',coords.ravel())
    turn=np.empty_like(coords)
    size=np.empty_like(coords)
    me.attributes['turn'].data.foreach_get('vector',turn.ravel())
    me.attributes['size'].data.foreach_get('vector',size.ravel())
    tree=neighbour_index(coords)
    assert size.min()>.56
    return fit_shoulders(coords,turn,size,tree,True)

def verify():
    s=bpy.context.scene
    o=bpy.data.objects
    c=bpy.data.collections
    stools=[obj for obj in o if obj.name.startswith('Merchants')]
    assert len(stools)==s['Merchant booths']==35
    assert len({obj.data for obj in stools})==s['Merchant patterns']==12
    assert all(obj.data.name.startswith('Pergula') for obj in stools)
    walk=c[WALK];rest=c[REST];guests=c[TRIBUNE]
    assert len(walk.objects)==NFORMS*len(RATES)==s['City walkers']==84
    assert len(rest.objects)==IDLES==s['City onlookers']==49
    assert len(guests.objects)==104+s['Cavea wardrobe']==236
    assert {obj['Load'] for obj in walk.objects}=={'None','Basket','Jug','Cloth'}
    assert {round(obj['Speed'],4) for obj in walk.objects}==set(RATES)
    a=[];b=[];seated=[]
    for group in [obj for obj in o if obj.name.startswith('Platea pedestrians ')]:
        a.extend(bank_use(group,WALK))
    for name in ('Watching the street from balconies','Spectators at the outer arches','People on the terraces'):
        b.extend(bank_use(o[name],REST))
    assert len(a)==2039 and len(set(a))==84
    assert len(b)==s['Building visitors']==1086 and len(set(b))==49
    pairs=0;gap=10.
    for obj in [obj for obj in o if obj.name.startswith('Seating level ')]:
        seated.extend(bank_use(obj,TRIBUNE))
        n,d=check_spacing(obj)
        pairs+=n
        gap=min(gap,d)
    assert pairs>20000 and gap>.0001
    assert len(seated)==26947 and len(set(seated))==236
    assert all(int(obj.name[:3])==i for i,obj in enumerate(guests.objects))
    detailed=[i for i in seated if i>=104]
    assert len(detailed)==s['Near spectators']
    moves={}
    models=list(guests.objects)
    for i in detailed:
        m=models[i]['Movement']
        moves[m]=moves.get(m,0)+1
    assert len(moves)==6
    tests=0;worst=0.
    for bank in (walk,rest):
        for obj in bank.objects:tests+=check_cloth(obj)
    assert tests==3472
    for actor in [*walk.objects,*rest.objects,*models[104:]]:
        worst=max(worst,check_motion(actor))
    summary=dict(stalls=35,stall_designs=12,walker_models=len(set(a)),other_resident_models=len(set(b)),
        walkers=len(a),standing=len(b),tunic_checks=tests,near_spectators=len(detailed),near_models=len(set(detailed)),
        gestures=moves,shoulder_pairs=pairs,min_shoulder_envelope_gap_m=round(gap,5),
        animation_frames=1000,max_weight_error=round(worst,6))
    print('Costume and seating check',summary,flush=True)
    return summary
