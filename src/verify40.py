"""Check the encoded 40 fps edit, including AAC sync at every cut. No rendering, uploads or new media."""
import os
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[var]='1'
from pathlib import Path
import numpy as np
from scipy import signal
import sys,subprocess as sp,psutil,json,hashlib,struct,math
from fractions import Fraction
root=Path(__file__).resolve().parents[1]
work=root/'work'
out=root/'Film'
if os.name=='nt':
    proc=psutil.Process()
    proc.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    proc.cpu_affinity(proc.cpu_affinity()[-2:])
def probe(file,*args):
    return json.loads(sp.check_output(['ffprobe','-v','error','-of','json']+list(args)+[str(file)]))
def audio(file):
    b=sp.check_output(['ffmpeg','-loglevel','error','-threads','1','-i',str(file),'-map','0:a:0','-vn','-ar','48000','-ac','2','-f','f32le','-'])
    return np.frombuffer(b,dtype='<f4').reshape(-1,2)
def containers(file):
    atoms=[]
    with file.open('rb') as s:
        while s.tell()<file.stat().st_size:
            start=s.tell()
            n,t=struct.unpack('>I4s',s.read(8))
            if n==1:n=struct.unpack('>Q',s.read(8))[0]
            if n==0:n=file.stat().st_size-start
            assert n>=8 and start+n<=file.stat().st_size
            atoms.append(t.decode('ascii'))
            s.seek(start+n)
    assert atoms.index('moov')<atoms.index('mdat')
    return atoms

def check(file,a=1,b=1601):
    assert file.is_file()
    n=b-a
    info=probe(file,'-show_streams','-show_format')
    v,aud=info['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'])==('h264',1920,1080,'yuv420p')
    assert all(v[k]=='bt709' for k in ['color_primaries','color_transfer','color_space'])
    assert v['color_range']=='tv' and v['avg_frame_rate']==v['r_frame_rate']=='40/1'
    assert int(v['nb_frames'])==n and abs(float(v['duration'])-n/40)<.00001
    assert (aud['codec_name'],aud['sample_rate'],aud['channels'])==('aac','48000',2)
    assert abs(float(aud['duration'])-n/40)<.002
    assert abs(float(info['format']['duration'])-n/40)<.002
    assert max(abs(float(s['start_time'])) for s in [v,aud])<.00001
    data=probe(file,'-select_streams','v','-show_entries','packet=pts,duration,flags,size','-show_packets')['packets']
    packets=sorted(data,key=lambda d:int(d['pts']))
    tb=Fraction(v['time_base'])
    assert len(packets)==n
    for i,packet in enumerate(packets):
        assert int(packet['pts'])*tb==Fraction(i,40)
        assert int(packet['duration'])*tb==Fraction(1,40)
        assert int(packet['size'])>0
    key=[i for i,p in enumerate(packets) if 'K' in p['flags']]
    assert key[0]==0 and max(np.diff(key+[n]))<=80
    source=audio(work/'sound'/'mix.wav')[(a-1)*1200:(b-1)*1200]
    decoded=audio(file)
    assert len(source)<=len(decoded)<len(source)+1025
    decoded=decoded[:len(source)]
    assert np.isfinite(decoded).all() and np.abs(decoded).max()<1.
    places=set([0,max(0,n-16)])|{f-a for f in [1,193,321,449,705,833,1025,1217,1409] if a<=f<b-15}
    checks=[]
    for f in sorted(places):
        j=min(f*1200,len(source)-19200)
        if j<0:continue
        ref=source[j:j+19200].mean(axis=-1)
        test=decoded[j:j+19200].mean(axis=-1)
        cc=signal.correlate(test,ref[1200:-1200],mode="valid",method="fft")
        lag=int(cc.argmax())-1200
        score=float(np.corrcoef(ref,test)[0,1])
        checks.append(dict(frame=f+a,lag_samples=lag,correlation=round(score,6)))
        assert abs(lag)<3 and score>.945,(f,a,lag,score)
    matches=np.sum(decoded*source,axis=0,dtype=np.float64)/np.sqrt((source**2).sum(axis=0,dtype=np.float64)*(decoded**2).sum(axis=0,dtype=np.float64))
    assert np.all(matches>.985),matches
    with file.open('rb') as stream: sha=hashlib.file_digest(stream,'sha256').hexdigest()
    result=dict(name=file.name,sha256=sha,bytes=file.stat().st_size,atoms=containers(file),
                seconds=n/40,fps=40,exposures=n,first=a,last=b-1,dimensions=[1920,1080],
                video='H.264 / Rec.709',pixel_format=v['pix_fmt'],video_bitrate_bps=int(v['bit_rate']),
                pts_verified=n,keyframes=key,audio_bitrate_bps=int(aud['bit_rate']),
                audio='AAC stereo 48 kHz',samples_per_frame=1200,samples=len(source),
                max_sample=float(abs(decoded).max()),section_sync=checks,correlation_stereo=matches.tolist())
    if n==1600:
        t=[json.loads(row) for row in (work/'frames40'/'times.jsonl').read_text().splitlines() if row.startswith('{')]
        g=[json.loads(row) for row in (work/'graded40'/'grade.jsonl').read_text().splitlines() if row.startswith('{')]
        assert {k['frame'] for k in t}=={k['frame'] for k in g}==set(range(1,1601))
        assert all(k['fps']==40 and k['bytes']>16384 and k['limit']<=8 for k in t)
        assert all(k['clip']<.01 and k['mean']>.02 for k in g)
        result.update(native_blender_renders=1600,graded_images=1600,start_log=t[0]['utc'],end_log=t[-1]['utc'],
                      memory_free_gib_min=min(k['free_gb'] for k in t),max_render_threads=max(k['limit'] for k in t))
    return result

if __name__=='__main__':
    args=sys.argv[1:]
    file=Path(args[0]) if args else out/'ROMA.mp4'
    data=check(file,*map(int,args[1:3]))
    target='delivery.json' if data['exposures']==1600 and file.name=='ROMA.mp4' else file.stem+'-verification.json'
    dest=work/'check40'/target
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(file.name,data['exposures'],'frames',data['seconds'],'seconds. AAC check',data['correlation_stereo'],data['section_sync'],flush=True)
