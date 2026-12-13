"""Audit the saved 40 fps edit without saving or rendering. Run from Blender in background mode."""
import sys,json,math,bpy,numpy as np
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from audit import S,find,objects,centroid
from flight import solve,TITLES,CUTS,period
from imprints import traces
from musicians import DRUM_TILT,drum_placement,PERIOD,PARADE

def original(x):
    return 1+(x-1)*.625

edit=[1+round((k-1)*1.6) for k in CUTS]
assert edit==[1,193,321,449,705,833,1025,1217,1409,1601]

def curves(obj,prop,n):
    ad=obj.animation_data
    curves=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    return [curves.find(prop,index=i) for i in range(n)]

def travel(markers):
    d=[];ang=[];focus=[];lens=[];steps=[]
    for i,mark in enumerate(markers):
        cam=mark.camera
        loc=curves(cam,'location',3)
        rot=curves(cam,'rotation_quaternion',4)
        mm=curves(cam.data,'lens',1)[0]
        if i==4:dist=curves(cam.data,'dof.focus_distance',1)[0]
        last=None
        for f in range(mark.frame,edit[i+1]):
            for offset in (-.21,0,.21):
                t=f+offset
                xyz,quat,focal,sharp=solve(original(t),i)[:4]
                x=np.array([v.evaluate(t) for v in loc])
                a=np.array([v.evaluate(t) for v in rot])
                a/=np.linalg.norm(a)
                q=np.array(quat)
                d.append(float(np.linalg.norm(x-np.array(xyz))))
                ang.append(float(2*min(np.linalg.norm(a-q),np.linalg.norm(a+q))))
                lens.append(abs(mm.evaluate(t)-focal))
                if i==4:focus.append(abs(dist.evaluate(t)-sharp))
                if offset==0:
                    if last is not None:steps.append(float(np.linalg.norm(x-last)))
                    last=x
    assert len(d)==1600*3 and len(focus)==128*3 and len(steps)==1600-9
    report=dict(exposures=1600,measurements=len(d),position_m=max(d),rotation_rad=max(ang),
        lens_mm=max(lens),focus_m=max(focus),minimum_step_m=min(steps))
    print('Camera trajectory and shutter',report,flush=True)
    assert max(d)<.013 and max(ang)<.0006 and max(lens)<.004 and max(focus)<.005
    assert min(steps)>.017
    return report

def examine():
    assert not bpy.data.libraries
    assert (S.frame_start,S.frame_end,S.render.fps,S.render.fps_base,S['Timing base'])==(1,1600,40,1.,40)
    assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(1920,1080,100)
    assert S.render.use_motion_blur and abs(S.render.motion_blur_shutter-.42)<.0001
    markers=sorted((m for m in S.timeline_markers if m.camera),key=lambda m:m.frame)
    assert [m.frame for m in markers]==edit[:-1]
    assert [m.camera.name for m in markers]==['%02d | %s'%(i+1,name) for i,name in enumerate(TITLES)]
    images=[im for im in bpy.data.images if im.source=='FILE']
    assert len(images)>=13 and all(im.packed_file for im in images)
    report=dict(filename=Path(bpy.data.filepath).name,blender=bpy.app.version_string,
        fps=40,frames=1600,cameras=[(m.frame,m.camera.name) for m in markers],packed=len(images),
        camera_errors=travel(markers),actions=len(bpy.data.actions))
    city=dict(spectators=sum(len(o.data.vertices) for o in find('Seating level ')),
              plaza=sum(len(o.data.vertices) for o in find('Platea pedestrians ')),
              figures=len(find('Marble figure  ')),sectors=len(find('Traveller ')),
              threads=int(objects['Couching and satin stitches']['Embroidery paths']),
              homes=sum(o.type=='MESH' and o.data.name.startswith('Insula ') for o in objects),
              hems=len(find('Moving hem')),musicians=len(find('Pompa • drum')))
    assert list(city.values())==[26947,2039,160,80,3790,2660,40,11],city
    report['inventory']=city
    order=bpy.data.collections[PARADE]
    soles=[o for o in order.objects if o.name.startswith(('Stride ','Sandals'))]
    bodies=[o for o in order.objects if o.name.startswith('Pompa • ')]
    assert len(bodies)==len(soles)==40
    prints=objects['Sandal prints • individual contact times']
    contacts=traces()
    attr=prints.data.attributes['Contact time']
    stamp=np.empty(len(attr.data),'f')
    attr.data.foreach_get('value',stamp)
    ticks=np.array([1+(c[0]-1)*1.6 for c in contacts])
    assert len(stamp)==29*len(ticks)
    dislocation=float(np.max(np.abs(np.concatenate([np.repeat(ticks,28),ticks])-stamp)))
    assert dislocation<.0004,dislocation
    cloth=objects['Forty sectors • sewn linen']
    cords=objects['Velarium • double purchase lines and eyes']
    sewing=objects['Velarium • stitched seams and sewn repairs']
    textile=objects['Couching and satin stitches']
    start=S.frame_current
    def keys(ob):return [round(float(k.value),6) for k in ob.data.shape_keys.key_blocks]
    times=sorted({f for a,b in zip(edit,edit[1:]) for f in [a,a+1,(a+b)//2,b-2,b-1]} |
                 set(range(446,453)) | set(range(833,1025,8)) | set(range(837,1025,17)))
    feet=[];hits=[];entry=[]
    for f in times:
        S.frame_set(f)
        t=original(f)
        assert S.camera==markers[period(t)].camera
        assert keys(textile)==keys(textile.parent)
        assert keys(cords)==keys(sewing)==keys(cloth)
        if 446<=f<=452:entry.append(S.camera.location.copy())
        if not 833<=f<=1024:continue
        dg=bpy.context.evaluated_depsgraph_get()
        assert not prints.hide_render and len(prints.evaluated_get(dg).data.polygons)==29*int((stamp[-len(ticks):]<=f).sum())
        for actor in bodies:
            skin=next(m.name for m in actor.data.materials if m.name.startswith('Skin'))
            delay=.634*math.sin(.76+int(skin[-1])*2.52)
            legs=min(soles,key=lambda o:(o.location.xy-actor.location.xy).length)
            assert (legs.location.xy-actor.location.xy).length<.001
            obj=legs.evaluated_get(dg)
            for side in (-1,1):
                phase=((t+27-delay)/PERIOD+(.5 if side>0 else 0))%1
                if not .25<=phase<=.39:continue
                made=t-(phase-.25)*PERIOD
                ankle=centroid(obj,len(obj.data.vertices)//2 if side>0 else 0,12)
                x=ankle.x-.062*actor.scale.x;y=ankle.y
                feet.append(min(math.hypot(x-c[1],y-c[2]) for c in contacts if abs(c[0]-made)<.001 and c[3]==side))
        if (f-1)%8==0:
            want='R' if (f-1)%16==0 else 'L'
            for ob in find('Mallet • '+want):
                tip=ob.parent.matrix_world.inverted()@centroid(ob,len(ob.data.vertices)-96,96)
                yc,zc=drum_placement(-.379,.989)
                d=-math.sin(DRUM_TILT)*(tip.y-yc)+math.cos(DRUM_TILT)*(tip.z-zc)
                hits.append(abs(d-.035))
    S.frame_set(start)
    steps=[(p-q).length for p,q in zip(entry,entry[1:])]
    print('Handoff',steps,'Foot strikes',len(feet),max(feet),'Drum contacts',len(hits),max(hits),flush=True)
    assert len(steps)==6 and max(steps)/min(steps)<1.20
    assert len(feet)>90 and max(feet)<.021
    assert len(hits)==24*11 and max(hits)<.004
    report.update(sampled_frames=times,sandal_offset_m=max(feet),foot_samples=len(feet),
        mallet_offset_m=max(hits),mallet_samples=len(hits),drum_frames=list(range(833,1025,8)),
        footprints=len(ticks),contact_attribute_error_frames=dislocation,entry_steps_m=steps)
    if 'Laptop' in bpy.data.filepath:
        import laptop
        laptop.validate()
        note=next(n for n in bpy.data.texts if 'Lies mich' in n.name).as_string()
        assert all(f'{x:4d}    ' in note for x in edit[:-1])
        report['viewport_verified']=True
    return report

if __name__=='__main__':
    data=examine()
    if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+1:
        dest=Path(sys.argv[sys.argv.index('--')+1])
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print('40 fps shot and motion checks passed.',flush=True)
