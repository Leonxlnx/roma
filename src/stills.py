"""Native 3840 x 2160 Cycles stills from the actual animated takes."""
from pathlib import Path
import bpy,sys,os,time,shutil,ctypes
from datetime import timedelta
from datetime import datetime,timezone
S=bpy.context.scene
ROOT=Path(__file__).resolve().parents[1]
options=sys.argv[sys.argv.index('--')+1:]
isClay='--clay' in options
if isClay:
    options.remove('--clay')
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from plaster import plaster
    plaster()
def free_gb():
    if os.name!='nt':return 999
    info=ctypes.create_string_buffer(64)
    ctypes.c_ulong.from_buffer(info).value=64
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(info)):return 999
    return ctypes.c_ulonglong.from_buffer(info,16).value/1024**3
out=ROOT/'work'/'stills'
out.mkdir(parents=True,exist_ok=True)
S.render.resolution_x=3840;S.render.resolution_y=2160;S.render.resolution_percentage=100
S.render.engine='CYCLES';S.cycles.device='CPU'
S.render.threads_mode='FIXED'
limit=int(sys.argv[sys.argv.index('-t')+1]) if '-t' in sys.argv else 0
S.render.threads=min(S.render.threads,9,limit if limit>0 else 9)
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.image_settings.color_depth='16';S.render.image_settings.compression=11
S.cycles.use_denoising=True;S.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
S.cycles.use_animated_seed=False
S.render.use_persistent_data=False
S.render.use_motion_blur=False
S.cycles.use_auto_tile=True;S.cycles.tile_size=1536
S.cycles.max_bounces=3;S.cycles.diffuse_bounces=2
S.cycles.samples=int(options[0]);S.cycles.use_adaptive_sampling=True
S.cycles.adaptive_min_samples=min(10,S.cycles.samples);S.cycles.adaptive_threshold=.0275
for m in bpy.data.materials:
    if m.node_tree:m.cycles.emission_sampling='NONE'
for i in map(int,options[1:]):
    if (out/'pause').exists():break
    if free_gb()<8 or shutil.disk_usage(out).free<6*1024**3:
        print('Paused for resources',flush=True)
        break
    path=out/(('Clay_%04d.png' if isClay else 'ROMA_%04d.png')%i)
    if path.exists():continue
    for collection in bpy.data.collections:
        if collection.name[:2] in ('11','15','16','17','18','19'):
            collection.hide_render=201<=i<=640
    S.frame_set(i)
    start=time.monotonic()
    print(datetime.now(timezone.utc),i,S.camera.name,S.cycles.samples,'samples',round(free_gb(),1),'GiB available',flush=True)
    file=out/('in_progress%04d.png'%i)
    S.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)
    os.replace(file,path)
    print(datetime.now(timezone.utc),'Saved',path,'in',timedelta(seconds=round(time.monotonic()-start)),flush=True)
