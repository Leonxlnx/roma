"""Tone the Cycles frames and make a fast-start web deliverable. No image or generative models."""
import sys,os,struct,json,time,subprocess as sp,math,psutil
from pathlib import Path
from finish import *
GRADED=WORK/('graded40' if FPS==40 else 'graded')
GRADED.mkdir(exist_ok=True)
if os.name=='nt':psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
def good(file):
    if not file.exists() or file.stat().st_size<16384:return False
    with file.open('rb') as s:
        if s.read(4)!=b'\x89PNG':return False
        s.seek(-8,2)
        return s.read(4)==b'IEND'
def name(f,folder=GRADED):return folder/('ROMA_%04d.png'%f)
def grade(bgr,f,grain=True):
    return stock(bgr,f,1,grain)
def process(f):
    a=temporal(f)
    img=grade(a,f)
    path=name(f)
    temp=path.with_name('temp_'+path.name)
    save(temp,img,2)
    if not good(temp):raise IOError(temp)
    os.replace(temp,path)
    return dict(frame=f,mean=round(float(img.mean()),5),clip=round(float((img>=.999).mean()),6),peak=round(float(img.max()),5))
def develop(a,b,force=False):
    for f in range(a,b):
        if not force and good(name(f)):continue
        if not good(name(f,FRAMES)) or (f+1 not in CUTS and not good(name(f+1,FRAMES))):break
        if psutil.virtual_memory().available<4.2*(1024**3) or shutil.disk_usage(GRADED).free<4*(1024**3):raise RuntimeError('Waiting for resources')
        t=time.time()
        report=process(f)
        report['seconds']=round(time.time()-t,3)
        with (GRADED/'grade.jsonl').open('a') as log:print(json.dumps(report),file=log)
        if f%10==0 or f in CUTS or f in (a,b-1):print(report,flush=True)
def stream_frames(process,a,b,progress):
    """Feed complete PNGs in order. Wall time between images never sets a video timestamp."""
    try:
        for f in range(a,b):
            image=name(f)
            while True:
                if process.poll() is not None:raise RuntimeError('The video encoder stopped early at frame '+str(f))
                if (progress.parent/'stop-encoding').exists():raise RuntimeError('Stop requested')
                if not good(image):
                    if good(name(f+2)):raise FileNotFoundError(image)
                    time.sleep(3)
                    continue
                battery=psutil.sensors_battery()
                if (battery and not battery.power_plugged and battery.percent<=40) or psutil.virtual_memory().available<12*1024**3:
                    time.sleep(10)
                    continue
                if shutil.disk_usage(progress.parent).free<3*1024**3:raise OSError('Not enough space for export')
                break
            with image.open('rb') as src:shutil.copyfileobj(src,process.stdin,256*1024)
            if f in (a,b-1) or f%25==0:
                with progress.open('a') as log:
                    print(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),f,flush=True,file=log)
        process.stdin.close()
        if process.wait():raise RuntimeError('The encoder failed to finish')
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=45)

def encode(a=1,b=TAKES[-1],quality='web',filename='ROMA.mp4',follow=False):
    n=b-a
    if n<=0:raise ValueError(n)
    if FPS==40 and (n<40*FPS or follow) and os.name=='nt':
        here=psutil.Process()
        here.cpu_affinity(here.cpu_affinity()[-2:])
    if not follow:
        for f in range(a,b):
            if not good(name(f)):raise FileNotFoundError(name(f))
    full=quality=='master'
    settings=['-threads','4','-preset','slow' if full else 'medium','-crf','12.5' if full else '15.7','-maxrate','48M' if full else '22M','-bufsize','60M' if full else '40M','-g','50','-bf','3','-profile:v','high','-level:v','4.2','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709:aq-mode=3:rc-lookahead=40']
    settings[settings.index('-g')+1]=str(2*FPS)
    if FPS==40 and not full:
        settings[settings.index('-crf')+1]='15.3'
        settings[settings.index('-maxrate')+1]='25M'
        settings[settings.index('-bufsize')+1]='50M'
    src=['-f','image2','-framerate',str(FPS),'-start_number',str(a),'-i',str(GRADED/'ROMA_%04d.png')]
    if follow:
        assert FPS==40 and 1<=a<b<=1601
        src=['-f','image2pipe','-framerate',str(FPS),'-c:v','png','-i','pipe:0']
    audio=['-ss',str((a-1)/FPS),'-t',str(n/FPS),'-i',str(WORK/'sound'/'mix.wav')]
    # Explicit matrix avoids treating sRGB graphics as SD video.
    conv='scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
    meta=['-metadata','title=ROMA | The Flavian Amphitheatre','-metadata','comment=Original Blender reconstruction. Music by Grigoriy Nuzhny, Epical Drums 05. Sound effects from Mixkit.']
    dst=(OUT if n==40*FPS else WORK)/filename
    dst2=dst.with_suffix('.partial.mp4')
    if follow:dst2=WORK/(filename+'.encoding.mp4')
    args=['ffmpeg','-hide_banner','-y','-loglevel','warning','-filter_threads','2','-threads','2']+src+audio+['-vf',conv,'-t',str(n/FPS),'-map','0:v:0','-map','1:a:0','-c:v','libx264']+settings+['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart']+meta+[str(dst2)]
    if follow:
        progress=WORK/(filename+'.progress')
        progress.write_text('')
        stream_frames(sp.Popen(args,stdin=sp.PIPE),a,b,progress)
    else:sp.run(args,check=True)
    sp.run(['ffmpeg','-v','error','-xerror','-threads','3','-i',str(dst2),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    report=json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(dst2)]))
    v=next(s for s in report['streams'] if s['codec_type']=='video')
    au=next(s for s in report['streams'] if s['codec_type']=='audio')
    assert (int(v['nb_frames']),v['avg_frame_rate'],v['width'],v['height'])==(n,str(FPS)+'/1',1920,1080),v
    assert (au['sample_rate'],au['channels'])==('48000',2) and abs(float(au['duration'])-n/FPS)<.025,au
    os.replace(dst2,dst)
    (WORK/(filename+'.json')).write_text(json.dumps(report,indent=2))
    print('Verified',dst,round(dst.stat().st_size/1e6,2),'MB',flush=True)
if __name__=='__main__':
    args=sys.argv[1:]
    if args[0]=='develop':develop(int(args[1]),int(args[2]),'force' in args)
    if args[0]=='video':encode(int(args[1]),int(args[2]),args[3],args[4],'--follow' in args)
