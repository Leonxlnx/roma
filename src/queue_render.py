"""Run one short-lived Blender worker at a time. Reserve at least half the laptop's logical CPUs."""
from pathlib import Path
import sys,os,subprocess as sp,statistics,time,datetime as dt,shutil,ctypes,json,struct
import psutil
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
high='--40' in sys.argv
blend=ROOT/'Film'/('ROMA 40fps.blend' if high else 'ROMA.blend')
engine=os.environ.get('BLENDER') or shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
directory=ROOT/'work'/('frames40' if high else 'frames')
directory.mkdir(parents=True,exist_ok=True)
cuts=[1,121,201,281,441,521,641,761,881,1001]
if high:cuts=[1,193,321,449,705,833,1025,1217,1409,1601]
timetable=[a for a in sys.argv[1:] if not a.startswith('--')]
deadline=dt.datetime.fromisoformat(timetable[0]).timestamp() if timetable else 0
def log(*data):
    print(dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),*data,flush=True)
threads=max(1,min(8,int(os.environ.get("ROMA_THREADS",8)),max(1,(psutil.cpu_count() or 2)//2)))
def unplugged():
    battery=psutil.sensors_battery()
    return battery is not None and not battery.power_plugged and battery.percent<=40
def supervise(args,flags):
    # Only the single child launched here may be interrupted. A temporary
    # frame stays outside the numbered sequence until its PNG is complete.
    proc=sp.Popen(args,creationflags=flags)
    while True:
        try:return proc.wait(timeout=7)
        except sp.TimeoutExpired:pass
        if proc.poll() is not None:return proc.returncode
        if psutil.virtual_memory().available<9.3*1024**3 or unplugged() or shutil.disk_usage(directory).free<7*1024**3:
            log("Leaving headroom. Waiting to retry this frame.")
            if proc.poll() is None:proc.terminate()
            proc.wait(timeout=32)
            return None
def present(f):
    p=directory/('ROMA_%04d.png'%f)
    if not p.exists() or p.stat().st_size<16384:return False
    with p.open('rb') as stream:
        h=stream.read(24)
        if len(h)<24 or not h.startswith(b'\x89PNG') or struct.unpack('>II',h[16:24])!=(1920,1080):return False
        stream.seek(-8,2)
        return stream.read(4)==b'IEND'
def elapsed():
    path=directory/'times.jsonl'
    if path.exists():return [json.loads(v) for v in path.read_text().splitlines() if v.startswith('{')]
    return []
def recommend(frame):
    stats=elapsed()
    if not deadline:return 10
    if len(stats)<4:return 6 if high else 9
    recent=statistics.median(max(.5,(k['seconds']-4.1))/k['samples'] for k in stats[-60:])
    budget=(deadline-time.time())/max(1,cuts[-1]-frame)
    return min(12 if high else 15,max(4,round((budget*.94-4.1)/recent)))
def run():
    for a,b in zip(cuts,cuts[1:]):
        attempts=0
        while True:
            missing=[i for i in range(a,b) if not present(i)]
            if not missing:break
            if (directory/'pause').exists():return log('Pause requested.')
            if psutil.virtual_memory().available<13*1024**3 or unplugged():
                log('Waiting for power or free memory.')
                if os.name=='nt':ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
                time.sleep(75)
                if os.name=='nt':ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
                continue
            if shutil.disk_usage(directory).free<8.2*1024**3:raise OSError('Insufficient disk space')
            cur=missing[0]
            samples=recommend(cur)
            if (directory/'samples.txt').exists():samples=int((directory/'samples.txt').read_text(encoding='utf-8-sig').strip())
            log('Queue',cur,b-1,samples,'paths')
            flags=(sp.CREATE_NO_WINDOW|sp.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
            args=[engine,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-t',str(threads),str(blend),'-P','src/render.py','--',str(cur),str(b),str(samples),str(directory),'1920',str(deadline)]
            ret=supervise(args,flags)
            if ret is None:
                time.sleep(30)
                continue
            log('Worker status',ret)
            if not present(cur):
                attempts+=1
                if attempts>=3:raise RuntimeError('No frame produced after three attempts')
                time.sleep(20)
            else:attempts=0
    log('All frames finished')
if __name__=='__main__':
    if os.name=='nt':ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:run()
    finally:
        if os.name=='nt':ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
