"""Check the packed film scene and evaluated animation. Does not render or save a .blend file."""
from pathlib import Path
import bpy,sys,math,json
import numpy as np
from mathutils import Vector
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from flight import solve,TITLES,CUTS,period
from imprints import traces
from musicians import PERIOD,PARADE,DRUM_TILT,drum_placement
S=bpy.context.scene
objects=bpy.data.objects
def find(prefix):
    return [o for o in objects if o.name.startswith(prefix)]
def centroid(ob,idx,n):
    return ob.matrix_world@(sum((ob.data.vertices[i].co for i in range(idx,idx+n)),Vector((0,0,0)))/n)
def camera_animation(marks):
    # Evaluate the saved f-curves at every exposure. This avoids generating
    # images and leaves the timeline at the current position.
    def channels(ob,prop,n):
        ad=ob.animation_data
        curves=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
        return [curves.find(prop,index=i) for i in range(n)]
    position=[];orientation=[];focal=[];focus=[]
    for j,mark in enumerate(marks):
        cam=mark.camera
        loc=channels(cam,'location',3)
        rot=channels(cam,'rotation_quaternion',4)
        lens=channels(cam.data,'lens',1)[0]
        if j==4:dist=channels(cam.data,'dof.focus_distance',1)[0]
        for frame in range(CUTS[j],CUTS[j+1]):
            xyz,q,mm,d=solve(frame)[:4]
            actual=np.array([v.evaluate(frame) for v in loc])
            qq=np.array([v.evaluate(frame) for v in rot])
            tgt=np.array(q)
            position.append(float(np.linalg.norm(actual-np.array(xyz))))
            orientation.append(float(2*min(np.linalg.norm(qq-tgt),np.linalg.norm(qq+tgt))))
            focal.append(abs(lens.evaluate(frame)-mm))
            if j==4:focus.append(abs(dist.evaluate(frame)-d))
    assert len(position)==1000 and len(focus)==80
    assert max(position)<.001 and max(orientation)<.00001
    assert max(focal)<.0001 and max(focus)<.0001
    return dict(exposures=len(position),position_m=max(position),rotation_rad=max(orientation),
        lens_mm=max(focal),tracked_focus_m=max(focus))
def sculpture():
    # The sandal soles rest on the top surface of the plinth. The laurel
    # and other raised ornaments must clear the true inner arcs.
    figures=find('Marble figure  ')
    assert len(figures)==160
    meshes={ob.data for ob in figures}
    assert len(meshes)==12
    assert len({m['Subject'] for m in meshes})==12
    from garlands import placement
    a,b=placement()
    for j in range(80):
        assert a[j]!=b[j]
        for k in range(1,5):assert a[j]!=a[j-k] and b[j]!=b[j-k]
    local={}
    for me in meshes:
        xyz=np.empty(3*len(me.vertices),dtype='f')
        me.vertices.foreach_get('co',xyz)
        xyz=xyz.reshape(-1,3)
        assert np.isfinite(xyz).all() and len(xyz)>65000
        assert abs(float(xyz[:,2].min()))<.001
        local[me]=xyz.astype('d')
    clearance=999
    for ob in figures:
        x=local[ob.data]
        lo=float(ob.location.z)
        lower=lo<20
        floor=13.49 if lower else 24.69
        spring=floor+(4.113 if lower else 4.043)
        assert abs(lo-(floor+.615))<=.003
        # Radial horizontal envelope is conservative under small rotations.
        r=np.linalg.norm(x[:,0:2],axis=1)*ob.scale.x
        y=np.maximum(0,(lo+ob.scale.z*x[:,2])-spring)
        margin=float(2.083-np.hypot(r,y).max())
        assert margin>.012, (ob.name,margin)
        clearance=min(clearance,margin)
    return dict(in_bays=len(figures),unique_forms=len(meshes),vertices=sum(len(v) for v in local.values()),min_clearance_m=round(clearance,4))

def examine():
    assert not bpy.data.libraries
    info={'scene':S.get('Title'),'blender':bpy.app.version_string}
    assert (S.frame_start,S.frame_end,S.render.fps,S.render.fps_base)==(1,1000,25,1.)
    assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(1920,1080,100)
    info.update(objects=len(objects),meshes=len(bpy.data.meshes),materials=len(bpy.data.materials),
                unique_vertices=sum(len(me.vertices) for me in bpy.data.meshes),unique_polygons=sum(len(me.polygons) for me in bpy.data.meshes))
    images=[im for im in bpy.data.images if im.source=='FILE']
    assert all(im.packed_file for im in images)
    assert len(images)>=13
    assert {'Mineral deposits','Light breaks','Cumulus'}<={im.name for im in images}
    info['packed']={im.name:list(im.size) for im in images}
    assert not [m for m in bpy.data.materials if m.library]
    marks=sorted((m for m in S.timeline_markers if m.camera),key=lambda m:m.frame)
    assert [m.frame for m in marks]==CUTS[:-1]
    info['cuts']=[(m.frame,m.camera.name) for m in marks]
    info['curves']=camera_animation(marks)
    stat={'spectators':sum(len(o.data.vertices) for o in find('Seating level ')),
          'plaza':sum(len(o.data.vertices) for o in find('Platea pedestrians ')),
          'terraces':len(objects['People on the terraces'].data.vertices),
          'pulley_blocks':len(find('Traveller ')),
          'threads':int(objects['Couching and satin stitches']['Embroidery paths']),
          'moving_hems':len(find('Moving hem')),'marchers':len(find('Pompa • ')),'buildings':len([o for o in objects if o.type=='MESH' and o.data.name.startswith('Insula ')]),
          'drums':len(find('Pompa • drum')),'standards':len(find('Processional standard'))}
    print('Geometry inventory',stat,flush=True)
    for k,v in [('spectators',26947),('plaza',2039),('terraces',85),('pulley_blocks',80),('threads',3790),('moving_hems',40),('marchers',40),('buildings',2660),('drums',11),('standards',10)]:
        assert stat[k]==v,(k,stat[k])
    from siting import verify
    info['district']=verify()
    import arbor
    info['planting']=arbor.verify()
    import streetcheck
    info['street']=streetcheck.verify()
    import via_check
    info['residents']=via_check.verify()
    checks={'Dressed aqueduct spans':107,'Dressed sanctuaries':7,'Outlying groves':1500,'Outlying trees':11000,'Low copses':5000,
        'District elevations':138,'Residential terraces':1200,'Residential roof pans':235500,
        'Visitors at the arcades':830,'Landmark detail vertices':281000,'Handcarts':7,
        'Smoking hearths':16,'Garden plants':1200,'Verge plants':300,'Cross seams':360,'Canopy repairs':20,
        'Balcony visitors':100,'Perched doves':10,'Sculpture types':12}
    info['city']={k:S[k] for k in checks}
    info['city']['Trees']=S['Groves']
    info['city']['Hillside']=S['Capitol']
    assert len(objects['Watching the street from balconies'].data.vertices)==S['Balcony visitors']
    assert len(find('Handcart'))==S['Handcarts']
    assert len(find('Capitol • porch, three cellae and quadriga'))==1
    assert objects['Hearths • wind over rooftops']['Optical effect']
    print('City detail',info['city'],flush=True)
    for k,v in checks.items():assert S[k]>=v,(k,S[k],v)
    info['sculpture']=sculpture()
    gates=objects['Numbered gates  I to LXXVI']
    assert gates['Numbered entrances']==76 and gates['Unnumbered axial entrances']==4
    info['entrances']=dict(numbered=76,axial=4)
    import aircheck
    info['birds']=aircheck.check()
    info['details']=stat
    order=bpy.data.collections[PARADE]
    soles=[o for o in order.objects if o.name.startswith(('Stride ','Sandals'))]
    bodies=[o for o in order.objects if o.name.startswith('Pompa • ')]
    assert len(soles)==len(bodies)
    prints=objects['Sandal prints • individual contact times']
    contacts=traces()
    cords=objects['Velarium • double purchase lines and eyes']
    sewing=objects['Velarium • stitched seams and sewn repairs']
    textile=objects['Couching and satin stitches']
    framepoints=sorted(set([1,39,154,211,278,279,280,281,282,285,301,386,387,453,470,484,516,521,526,550,555,561,566,576,585,596,601,606,614,623,640,689,716,816,977,1000]+[f for k in CUTS[1:-1] for f in (k-1,k,k+1)]))
    footsteps=[];hits=[];positions=[];angles=[];focal=[];trajectory={}
    def keys(ob):return [round(float(k.value),6) for k in ob.data.shape_keys.key_blocks]
    for f in framepoints:
        S.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        cam=S.camera
        i=period(f)
        assert cam==marks[i].camera,(f,cam.name)
        xyz,rot,mm,*_=solve(f)
        positions.append((cam.location-xyz).length);angles.append(1-abs(rot.dot(cam.rotation_quaternion)))
        focal.append(abs(cam.data.lens-mm))
        if f in (278,279,280,281,282):trajectory[f]=cam.location.copy()
        assert keys(textile)==keys(textile.parent)
        assert keys(cords)==keys(objects['Forty sectors • sewn linen'])
        assert keys(sewing)==keys(cords)
        if 521<=f<=640:
            stamp=prints.evaluated_get(dg)
            laid=sum(1 for c in contacts if c[0]<=f)
            assert len(stamp.data.polygons)==29*laid
            for actor in bodies:
                skin=next(m.name for m in actor.data.materials if m.name.startswith('Skin'))
                delay=.634*math.sin(.76+int(skin[-1])*2.52)
                legs=min(soles,key=lambda o:(o.location.xy-actor.location.xy).length)
                assert (legs.location.xy-actor.location.xy).length<.001
                obj=legs.evaluated_get(dg)
                for side in (-1,1):
                    phase=((f+27-delay)/PERIOD+(.5 if side>0 else 0))%1
                    if not .25<=phase<=.39:continue
                    made=f-(phase-.25)*PERIOD
                    ankle=centroid(obj,len(obj.data.vertices)//2 if side>0 else 0,12)
                    x=ankle.x-.062*actor.scale.x;y=ankle.y
                    closest=min(math.hypot(x-c[1],y-c[2]) for c in contacts if abs(c[0]-made)<.001 and c[3]==side)
                    footsteps.append(closest)
            if (f-1)%5==0:
                want='R' if (f-1)%10==0 else 'L'
                for ob in find('Mallet • '+want):
                    tip=centroid(ob,len(ob.data.vertices)-96,96)
                    tip=(ob.parent.matrix_world.inverted()@tip)
                    yc,zc=drum_placement(-.379,.989)
                    d=-math.sin(DRUM_TILT)*(tip.y-yc)+math.cos(DRUM_TILT)*(tip.z-zc)
                    hits.append(abs(d-.035))
    print('Checks',len(framepoints),'camera position',max(positions),'lens',max(focal),'orientation',max(angles),flush=True)
    print('Track and foot offsets',len(footsteps),max(footsteps),'Drum contacts',len(hits),max(hits),flush=True)
    steps=[(trajectory[f]-trajectory[f-1]).length for f in range(279,283)]
    print('Passage handoff',steps,flush=True)
    assert max(positions)<.001 and max(angles)<.00001 and max(focal)<.001
    assert max(steps)/min(steps)<1.17
    assert len(footsteps)>70 and max(footsteps)<.018
    assert len(hits)>70 and max(hits)<.004
    info['checks']={'sampled_frames':framepoints,'camera_position_error_m':max(positions),'lens_error_mm':max(focal),
                    'stride_samples':len(footsteps),'sandal_error_m':max(footsteps),'mallet_samples':len(hits),'mallet_error_m':max(hits),
                    'entry_m_per_frame':steps}
    S.frame_set(1)
    return info
if __name__=='__main__':
    report=examine()
    if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+1:
        path=Path(sys.argv[sys.argv.index('--')+1])
        path.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print('Scene passed. No render requested.',flush=True)
