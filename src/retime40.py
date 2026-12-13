"""Convert the authored 25 Hz timing into a new native 40 fps .blend. Never save over the original."""
from pathlib import Path
import bpy,sys,numpy as np,math,json,os
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from flight import CUTS,solve,period
s=bpy.context.scene
fps=40
ratio=fps/25.
def dst(x):return 1.+(x-1.)*ratio
def src(y):return 1.+(y-1.)/ratio
edit=[int(round(dst(a))) for a in CUTS]
assert edit==[1,193,321,449,705,833,1025,1217,1409,1601]
assert (s.render.fps,s.frame_end,s.frame_start)==(25,1000,1)
assert not bpy.data.libraries
title='ROMA 40fps.blend'
laptop='laptop' in bpy.data.filepath.lower()
if laptop:title='ROMA 40fps - Laptop.blend'
file=root/'Film'/title
assert not file.exists(),file
world=s.world.node_tree
lamp=bpy.data.objects['Sole']
optics=[i.camera for i in sorted(s.timeline_markers,key=lambda m:m.frame)]
assert len(optics)==9
lighting={ob.animation_data.action for ob in (world,lamp,lamp.data,bpy.data.node_groups['Aerial perspective'])}
nkeys=0;ncurves=0;holds=0
maxerr=0.
actions=list(bpy.data.actions)
print('Converting',len(actions),'animation actions, cut times',edit,flush=True)
for action in actions:
    for layer in action.layers:
        for track in layer.strips:
            for bag in track.channelbags:
                for curve in bag.fcurves:
                    assert not len(curve.sampled_points)
                    assert all(mod.type=='CYCLES' for mod in curve.modifiers)
                    pts=curve.keyframe_points
                    if not len(pts):continue
                    before=np.array([curve.evaluate(f) for f in (1,39,120,121,281,517,600,760,901,1000)])
                    nkeys+=len(pts);ncurves+=1
                    # Keep incoming and outgoing tangents in the same time units.
                    for k in pts:
                        x0=k.co.x;left=k.handle_left.x;right=k.handle_right.x
                        k.co.x=dst(x0)
                        k.handle_left.x=dst(left)
                        k.handle_right.x=dst(right)
                        if action in lighting and x0+1 in CUTS[1:-1]:
                            k.interpolation='CONSTANT'
                            holds+=1
                    curve.update()
                    after=np.array([curve.evaluate(dst(f)) for f in (1,39,120,121,281,517,600,760,901,1000)])
                    e=float(abs(after-before).max())
                    if e>.002:print('Check action',action.name,curve.data_path,e,flush=True)
                    maxerr=max(e,maxerr)
print('Rescaled',ncurves,'curves',nkeys,'keys',holds,'light holds. Max deviation',maxerr,flush=True)
for mark in s.timeline_markers:mark.frame=round(dst(mark.frame))
attr=bpy.data.objects['Sandal prints • individual contact times'].data.attributes['Contact time']
stamp=np.empty(len(attr.data),'f')
attr.data.foreach_get('value',stamp)
attr.data.foreach_set('value',(1+(stamp-1)*ratio).astype('f'))
for ob in bpy.data.objects:
    if ob.name.startswith('Via • ') and 'Period' in ob:ob['Period']=ob['Period']*ratio
    if 'Cycle' in ob and 'Movement' in ob:ob['Cycle']=ob['Cycle']*ratio
s.frame_start=1;s.frame_end=1600
s.render.fps=fps;s.render.fps_base=1.
s.render.frame_map_old=100;s.render.frame_map_new=100
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.42
s.render.resolution_percentage=100;s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.filepath='//frames40/ROMA_'
s['Frame rate']='40 fps  •  1600 frames  •  40 seconds'
s['Procession']='40 participants, 11 drummers, 10 standards. Alternating strikes every 8 frames.'
s['Timing']='One exposure every 25 milliseconds. All nine original cuts and the musical pulse are preserved.'
s['Timing base']=40
for note in bpy.data.texts:
    if 'Lies mich' in note.name:
        txt=note.as_string()
        note.clear()
        txt=txt.replace('ROMA.blend','ROMA 40fps.blend').replace('aus der Vorschau','aus dem Film')
        txt=txt.replace('Bildnummern.', 'Bildnummern bei 40 fps.')
        head,body=txt.split('   1    Die Stadt am Morgen',1)
        tail=body.split('Rom am Abend',1)[1]
        labels=['Die Stadt am Morgen','Die Fassade','Der Durchgang','Die Arena','Die Standarte',
                'Die Musiker','Das Sonnensegel','Draufsicht','Rom am Abend']
        cells=[f'{num:4d}    {label}' for num,label in zip(edit,labels)]
        grid='\n'.join(cells[i].ljust(33)+cells[i+1] for i in range(0,8,2))+'\n'+cells[-1]
        note.write(head+grid+tail)
assert len(actions)>100 and nkeys>10000 and holds>25
assert s.render.fps==40 and not s.render.use_simplify
for f in [1,192,193,320,321,448,449,704,705,832,833,1024,1025,1216,1217,1408,1409,1600]:
    s.frame_set(f)
    i=period(src(f));cam=optics[i]
    pos,q,mm,*_=solve(src(f))
    assert s.camera==cam,(f,cam,s.camera)
    err=(cam.location-pos).length
    assert err<.011 and abs(cam.data.lens-mm)<.012,(f,err,cam.data.lens-mm)
s.frame_set(62 if laptop else 1)
tmp=file.with_name('pending-'+title)
bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True)
os.replace(tmp,file)
data=dict(fps=fps,frames=s.frame_end,duration=40,cuts=edit[:-1],actions=len(actions),curves=ncurves,keyframes=nkeys,hold_keys=holds,max_error=maxerr)
(root/'work'/('retime-laptop.json' if laptop else 'retime.json')).write_text(json.dumps(data,indent=2))
print('Saved 40 fps project',file,data,flush=True)
