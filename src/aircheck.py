"""Verify the sampled wing spans, flock timing, separation and arch clearance."""
import bpy,numpy as np
from flight import CUTS,solve
from mathutils import Vector

def check():
    birds=list(bpy.data.collections['21   Swifts'].objects)
    assert len(birds)==67
    stats=[]
    for j,k in enumerate([0,1,6,8]):
        start,stop=CUTS[k:k+2]
        group=[o for o in birds if o.name.startswith('Swifts • flight '+str(j+1))]
        assert len(group)==[23,11,16,17][j]
        tracks=[];spans=[]
        for ob in group:
            anim=ob.animation_data
            curves=anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
            channel=lambda name,axis=0:curves.find(name,index=axis)
            hidden=channel('hide_render')
            assert hidden.evaluate(start)<.5 and hidden.evaluate(stop-1)<.5 and hidden.evaluate(stop)>.5
            assert len(ob.data.shape_keys.key_blocks)==3
            extent=2*max(abs(p.co.x) for p in ob.data.vertices)*ob.scale.x
            spans.append(extent)
            tracks.append([[channel('location',i).evaluate(f) for i in range(3)] for f in range(start,stop)])
        a=np.array(tracks)
        distances=np.linalg.norm(a[:,None,:,:]-a[None,:,:,:],axis=-1)
        low=float(np.min(distances[np.triu_indices(len(group),1)]))
        assert low>.62,('Bird separation',j,low)
        assert .417<min(spans) and max(spans)<.481
        if j==1:
            clearance=(a[:,:,0]/96.)**2+(a[:,:,1]/80.)**2
            assert np.min(clearance)>1.002
            eye,rot,mm=solve(154)[:3]
            frame=[]
            for point in a[:,154-start,:]:
                local=rot.inverted()@(Vector(point)-eye)
                assert local.z<0
                x=.5-local.x*mm/(36*local.z);y=.5+local.y*mm/(20.25*local.z)
                frame.append([x,y])
            screen=np.array(frame)
            assert screen[:,0].min()>.651 and screen[:,0].max()<.917
            assert screen[:,1].min()>.13 and screen[:,1].max()<.591
        if j==2:assert np.min(a[:,:,2])>54.662
        stats.append(dict(number=len(group),frames=stop-start,closest_birds_m=round(low,4),min_span_m=round(min(spans),4),max_span_m=round(max(spans),4)))
    print('Flock clearance',stats,flush=True)
    return stats
