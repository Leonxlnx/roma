"""Cycles sequence renderer. Use with blender -b ROMA.blend -t 8 -P src/render.py -- 1 121 10 [work/frames] [width] [deadline posix]"""
from pathlib import Path
import bpy,sys,time,json,statistics,os,shutil,struct,ctypes
from datetime import datetime,timezone
S=bpy.context.scene
high=S.render.fps==40
if high:assert S.frame_end==1600 and S['Timing base']==40
ROOT=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
start,stop,spp=map(int,args[:3])
out=ROOT/(args[3] if len(args)>3 else 'work/frames');out.mkdir(parents=True,exist_ok=True)
width=int(args[4]) if len(args)>4 else 1920
deadline=float(args[5]) if len(args)>5 else 0
S.render.resolution_x=width;S.render.resolution_y=width*9//16
S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_depth='16'
S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=11
S.cycles.use_denoising=True
S.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
S.cycles.use_animated_seed=False
S.render.use_persistent_data=True
S.render.use_motion_blur=True
S.render.motion_blur_shutter=.42 if high else .353
S.render.engine='CYCLES'
S.cycles.device='CPU'
S.cycles.use_auto_tile=False
S.cycles.samples=spp
S.cycles.use_adaptive_sampling=False
S.render.threads_mode='FIXED'
S.render.threads=min(S.render.threads,10)
# Isolate interiors. The intact shell masks these sets from both the camera and the lighting.
def visibility(f):
    inner=(321<=f<=1024) if high else (201<=f<=640)
    for collection in bpy.data.collections:
        if collection.name[:2] in ('11','15','16','17','18','19'):
            collection.hide_render=inner
    for m in bpy.data.materials:
        if m.node_tree:m.cycles.emission_sampling='NONE'
def valid(file):
    if not file.exists() or file.stat().st_size<16384:return False
    with file.open('rb') as stream:
        header=stream.read(29)
        if not header.startswith(b'\x89PNG') or struct.unpack('>II',header[16:24])!=(width,width*9//16):return False
        stream.seek(-8,2);return stream.read(4)==b'IEND'
def status(*q):print(datetime.now(timezone.utc).isoformat(timespec='seconds'),*q,flush=True)
class M(ctypes.Structure):
    _fields_=[('size',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(s,ctypes.c_ulonglong) for s in ['total','avail','totalV','availV','totalPage','availPage','extra']]
def free():
    if os.name!='nt':return 999
    st=M();st.size=ctypes.sizeof(M)
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):return st.avail/(1024**3)
    return 999
def adjust_worker(ordinary):
    # This applies to this process only. The shorter queue uses at most half the
    # machine's 16 logical processors with normal priority, never elevated.
    if os.name!='nt':return False
    kernel=ctypes.windll.kernel32
    handle=ctypes.c_void_p(-1)
    if ordinary and S.render.threads>8:
        S.render.threads=min(S.render.threads,8)
        # Some CLI builds keep the command line thread count. Bound the worker
        # itself to eight logical CPUs even on those versions of Blender.
        avail=ctypes.c_size_t()
        system=ctypes.c_size_t()
        if not kernel.GetProcessAffinityMask(handle,ctypes.byref(avail),ctypes.byref(system)):return False
        candidates=[1<<k for k in range(64) if avail.value & (1<<k)]
        if len(candidates)>8:
            cpus=(candidates[1::2]+candidates[::2])[:8]
            if not kernel.SetProcessAffinityMask(handle,ctypes.c_size_t(sum(cpus))):return False
    ok=kernel.SetPriorityClass(handle,0x20 if ordinary else 0x4000)
    return bool(ok and ordinary)
def run():
    timings=[];occupancy=[]
    plan=None
    settings=out/'pace.json'
    if high and deadline and settings.is_file():
        sys.path.insert(0,str(ROOT/'src'))
        from pace import ExposurePlan
        plan=ExposurePlan(start,S.frame_end+1,deadline,spp,json.loads(settings.read_text(encoding='utf-8-sig')))
    if '-t' in sys.argv:
        S.render.threads=max(1,min(S.render.threads,int(sys.argv[sys.argv.index('-t')+1])))
    limit=S.render.threads
    ordinary=bool(deadline and limit<=8 and spp<=5 and free()>12. and adjust_worker(True))
    visibility(start)
    status('Range',start,stop,'samples',spp,'threads',S.render.threads,'free GB',round(free(),2))
    for f in range(start,stop):
        path=out/('ROMA_%04d.png'%f)
        if valid(path):continue
        if shutil.disk_usage(out).free<5*1024**3:
            raise OSError('Less than 5 GiB free')
        if (out/'pause').exists() or free()<10.:
            status('Yielding memory',free())
            break
        if plan is not None:
            config=json.loads(settings.read_text(encoding='utf-8-sig')) if settings.exists() else {}
            S.cycles.samples=plan.count(f,time.time(),config)
            if not ordinary and len(occupancy)>=7 and statistics.median(occupancy[-7:])<5.7 and free()>13:
                ordinary=adjust_worker(True)
        elif deadline and f%8==0 and len(timings)>=6:
            # Adjust the number of paths only when necessary to stay within the render window.
            pace=statistics.median(timings[-9:])
            budget=(deadline-time.time())/max(1,S.frame_end+1-f)
            if pace>budget*1.085 and S.cycles.samples<=4 and not ordinary and statistics.median(occupancy[-8:])<5.75 and free()>12.:
                ordinary=adjust_worker(True)
                timings=[]
            elif ordinary and (pace<budget*.52 or free()<10.):
                ordinary=adjust_worker(False)
                S.render.threads=limit
                timings=[]
            elif pace>budget*1.122:
                S.cycles.samples=max(4,S.cycles.samples-1)
                timings=[]
            elif pace<budget*.774 and S.cycles.samples<min(12 if high else 16,spp+3):
                S.cycles.samples+=1;timings=[]
        t0=time.monotonic()
        if (plan is None or config.get('use_samples_file',False)) and (out/'samples.txt').is_file():
            S.cycles.samples=max(2,min(32,int((out/'samples.txt').read_text(encoding='utf-8-sig').strip())))
        cpu=time.process_time()
        S.frame_set(f)
        if high:
            i=sum(f>=start_frame for start_frame in (1,193,321,449,705,833,1025,1217,1409))
            assert S.camera.name.startswith('%02d |'%i),(f,S.camera.name)
        temp=out/('writing_%04d.png'%f)
        S.render.filepath=str(temp)
        status('Start',f,S.camera.name,S.cycles.samples)
        bpy.ops.render.render(write_still=True)
        if not valid(temp):raise IOError('Invalid output '+str(temp))
        os.replace(temp,path)
        dt=time.monotonic()-t0
        if plan is not None:plan.observe(f,dt,S.cycles.samples)
        timings.append(dt)
        occupancy.append((time.process_time()-cpu)/max(.001,dt))
        item={'frame':f,'seconds':round(dt,3),'samples':S.cycles.samples,'free_gb':round(free(),2),
              'utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),'bytes':path.stat().st_size,'cores':round(occupancy[-1],2),'limit':min(8 if ordinary else 10,S.render.threads),'ordinary':ordinary}
        item.update(fps=S.render.fps,shot=S.camera.name[:2])
        with (out/'times.jsonl').open('a') as log:print(json.dumps(item),file=log)
        status('OK',f,round(dt,2),'s','available GiB',item['free_gb'])
run()
