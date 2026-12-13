from velarium import *
from daylight import lighting,atmosphere
from mathutils import Quaternion
# The timebase is 25 Hz. Musical pulse 150 bpm. Frame one represents t=0.
CUTS=[1,121,201,281,441,521,641,761,881,1001]
TITLES=['Valley of the amphitheatre','Travertine','The passage','To the light','The imperial standard','On the sand','Rigging','Oculus','Rome']
def period(f):return min(8,max(i for i,t in enumerate(CUTS) if t<=f))
def solve(f,i=None):
    if i is None:i=period(f)
    u=(f-CUTS[i])/(CUTS[i+1]-CUTS[i])
    bank=0;focus=0;aperture=4.5
    def path(a,b,c):
        return V(a)*(1-u)**2+V(b)*2*u*(1-u)+V(c)*u*u
    if i==0:
        eye=path((157,-193,71),(118,-211,52),(59,-204,40))
        at=path((1,1,19),(0,0,22),(0,0,25))
        mm=34.55-3.68*u
        lit=(-129.7,23.25,8.52,.41,250-57*u,.001726,.000071)
    elif i==1:
        # looking eastward along the convex wall
        eye=path((-13,-89.7,5.24),(-5.3,-91.06,9.3),(2.7,-90.13,15.315))
        at=path((3.481,-78.557,18.42),(12.715,-77.209,22.64),(21.67,-76.383,27.29))
        mm=22.72
        lit=(-58,24.3,7.915,.302,118,.00222,.000232)
    elif i==2:
        eye=(-76.66+3.16*u+4.43*u**4,.033*sin(u*pi),19.862+.058*u)
        at=(0,0,14.61-1.11*u)
        mm=19.47-1.47*u
        lit=(-103,54.55,7.123,.081,149,.002,.000302)
    elif i==3:
        eye=path((-69.07,0,19.92),(-48.19,-.012,20.15),(-22.741,-12.58,18.1))
        pan=u*u*(3-2*u)
        at=(0,10.874*pan,13.50-4.42*sin(u*pi)-2.936*pan)
        mm=18+3.263*pan
        bank=-2.673*sin(u*pi)
        lit=(-103,54.55,7.123,.081,149,.002,.000302)
    elif i==4:
        # suspended standard on the north box. The focus stays on its embroidered laurel.
        aim=V((3.147,22.477,6.373))
        eye=path((.313,19.375,5.424),(2.393,17.832,5.977),(5.171,18.908,6.406))
        at=aim+V((.184-.343*u,0,-.021+.042*u))
        focus=(V(eye)-aim).length
        aperture=1.04
        mm=63.347
        lit=(-116,39,7.738,.152,128,.002,.000277)
    elif i==5:
        eye=path((-24.469,-5.414,1.305),(-9.633,-16.726,1.988),(9.852,-16.266,5.447))
        at=path((8.341,16.91,5.18),(6.256,19.71,4.91),(-7.176,13.672,9.521+9.344*u**4))
        at.z-=(V(eye)-at).length*.057*sin(pi*u)**2
        mm=22.769-4.77*u
        bank=2.3*sin(u*pi)
        lit=(-103,54.55,7.123,.081,149,.002,.000302)
    elif i==6:
        eye=path((64.447,-28.895,55.682),(52.377,-46.632,65.939),(13.09,-54.241,95.37))
        at=path((2.61,4.1,29.383),(-3.17,0,22.44),(-2.741,2,9.355))
        mm=22.2+1.9*u
        bank=2.72-3.9*u
        lit=(-103,54.55,7.123,.081,130,.00321,.000211)
    elif i==7:
        eye=V((0,0,142+175*u-15*u*u))
        at=V((0,0,0));bank=-28.3+38.88*u
        mm=33+.6*u
        lit=(-103,54.55,7.123,.081,297,.003,.000082)
    else:
        eye=path((116,167,81),(175,180,118),(242,192,143))
        at=path((0,0,19),(0,0,15),(0,0,12))
        mm=29.412+10.083*u
        lit=(129,16.9,8.337,.827,223+133*u,.001879,.000071)
    eye=V(eye);at=V(at)
    q=(at-eye).to_track_quat('-Z','Y') if i!=7 else Quaternion((1,0,0,0))
    q=q@Quaternion((0,0,1),radians(bank))
    return eye,q,mm,focus,aperture,lit

def bake_lens(cam,i):
    # Dense sampling prevents a two-frame ease at the ends of the moving shots.
    cut=CUTS[i]
    prior=None
    for f in range(cut-4,CUTS[i+1]+5):
        pos,q,mm,focus,aperture,lit=solve(f,i)
        if prior is not None and prior.dot(q)<0:q.negate()
        prior=q
        cam.location=pos;cam.rotation_quaternion=q;cam.data.lens=mm
        cam.keyframe_insert('location',frame=f)
        cam.keyframe_insert('rotation_quaternion',frame=f)
        cam.data.keyframe_insert('lens',frame=f)
        if focus:
            cam.data.dof.aperture_fstop=aperture;cam.data.dof.focus_distance=focus
            cam.data.dof.keyframe_insert('focus_distance',frame=f)

def animate():
    log('Blocking the edit')
    first=s.camera
    for i,cut in enumerate(CUTS[:-1]):
        title='%02d | %s'%(i+1,TITLES[i])
        if i==0:cam=first
        else:
            c=bpy.data.cameras.new(title)
            cam=instance(c,title,'00   Lens and sun')
        cam.name=title;cam.data.name=title
        cam.rotation_mode='QUATERNION'
        cam.data.clip_start=.08;cam.data.clip_end=3700
        cam.data.dof.aperture_blades=9;cam.data.dof.aperture_ratio=1.09
        cam.data.dof.use_dof=(i==4)
        marker=s.timeline_markers.new(title,frame=cut);marker.camera=cam
        bake_lens(cam,i)
        # Edge keys prevent light sweeps across shots
        for f in [cut,CUTS[i+1]-1]:
            lit=solve(f,i)[-1]
            lighting(*lit[:4]);atmosphere(lit[0],lit[1],lit[3],*lit[4:])
            l=bpy.data.objects['Sole']
            l.keyframe_insert('rotation_euler',frame=f)
            l.data.keyframe_insert('energy',frame=f);l.data.keyframe_insert('color',frame=f)
            t=s.world.node_tree
            for key,idx in [('Solar vector',1),('Background',1)]:t.nodes[key].inputs[idx].keyframe_insert('default_value',frame=f)
            t=bpy.data.node_groups['Aerial perspective']
            for key,idx in [('Distance',1),('Density',1),('Near',1),('Atmosphere',1),('Atmosphere',2),('Incidence',1)]:
                t.nodes[key].inputs[idx].keyframe_insert('default_value',frame=f)
    s.camera=first
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.353
    s.cycles.samples=12
    s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.22
    s.cycles.use_adaptive_sampling=False
    s.render.resolution_x=1920;s.render.resolution_y=1080
    s.frame_set(1)
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                reg=a.spaces.active.region_3d
                reg.view_distance=180
                a.spaces.active.clip_end=4100
                a.spaces.active.overlay.show_overlays=False
                a.spaces.active.shading.color_type='MATERIAL'
                reg.view_perspective='CAMERA'
    log('Camera rail complete')
