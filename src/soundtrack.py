"""The Flavian Amphitheatre. Render the 40-second stereo soundtrack from licensed recordings.
Checks originals in work/audio against the metadata in audio/receipts. No source audio is bundled in the project.
Run with .venv/Scripts/python.exe src/soundtrack.py
"""
from pathlib import Path
import os
for var in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[var]='1'
from fractions import Fraction
import hashlib, json, math, re, subprocess
import numpy as np
from scipy import signal, ndimage
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work'/'sound'
IN=ROOT/'work'/'audio'
OUT.mkdir(exist_ok=True,parents=True)
SR,FPS,DURATION=48000,40,40
N=DURATION*SR
GRID=[0.0,4.8,8.0,11.2,17.6,20.8,25.6,30.4,35.2,40.]
STOPS=['The valley','The arches','The passage','Arena reveal','Imperial standard','Ceremonial entry','The rigging','Overhead','Rome']
FILES={
 '680': ('music-680.mp3','https://mixkit.co/free-stock-music/tag/cinematic/'),
 '1267':('fx-1267.wav','https://mixkit.co/free-sound-effects/wind/'),
 '364': ('fx-364.wav','https://mixkit.co/free-sound-effects/crowd/'),
 '462': ('fx-462.wav','https://mixkit.co/free-sound-effects/crowd/'),
 '3022':('fx-3022.wav','https://mixkit.co/free-sound-effects/crowd/'),
 '1471':('fx-1471.wav','https://mixkit.co/free-sound-effects/swoosh/'),
 '1486':('fx-1486.wav','https://mixkit.co/free-sound-effects/swoosh/'),
 '2432':('fx-2432.wav','https://mixkit.co/free-sound-effects/bird/'),
}
RECEIPTS={}; CUES=[]

def stamp(t):
    return int(round(t*SR))
def amp(x):
    return np.power(10.,x/20.)
def db(x):
    return 20.*np.log10(np.maximum(1e-12,x))
def env(n,points,start=0.):
    """Cosine transitions land at absolute cue times. Values hold before and after the keys."""
    y=np.empty(n,np.float32)
    times,levels=zip(*points)
    pts=[stamp(t-start) for t in times]
    y[:max(0,pts[0])]=levels[0]
    for i,(l,r) in enumerate(zip(pts[:-1],pts[1:])):
        assert r>l,(times[i],times[i+1])
        a,b=max(0,l),min(n,r)
        if b>a:
            u=0.5-0.5*np.cos(np.float32(math.pi/(r-l))*np.arange(a-l,b-l,dtype='f'))
            y[a:b]=levels[i]+(levels[i+1]-levels[i])*u
    y[max(0,pts[-1]):]=levels[-1]
    return y
def filt(x,cutoff,kind='lowpass',order=2):
    if not cutoff:return x
    # Forward filtering preserves the onset before cut points
    sos=signal.butter(order,cutoff,btype=kind,fs=SR,output='sos')
    return signal.sosfilt(sos,x,axis=0).astype('f')
def source(take,src,seconds,rate=1.):
    file=IN/FILES[take][0]
    if take not in RECEIPTS:
        rec=json.loads((ROOT/'audio'/'receipts'/(file.name+'.json')).read_text(encoding='utf-8-sig'))
        assert hashlib.sha256(file.read_bytes()).hexdigest()==rec['sha256'],file.name
        rec['catalogue']=FILES[take][1]
        RECEIPTS[take]=rec
    with sf.SoundFile(file) as h:
        h.seek(round(h.samplerate*src))
        x=h.read(frames=round(h.samplerate*seconds*rate),always_2d=True,dtype='float32')
        ratio=Fraction(SR*1000,h.samplerate*round(rate*1000)).limit_denominator(1800)
    x=signal.resample_poly(x,ratio.numerator,ratio.denominator,axis=0,window=('kaiser',8.6))
    k=stamp(seconds)
    if abs(len(x)-k)>8:raise ValueError((take,src,seconds,k,len(x)))
    x=x[:k]
    if len(x)<k:x=np.pad(x,((0,k-len(x)),(0,0)))
    return np.ascontiguousarray(x,dtype='f')
def fade(x,head,tail):
    if head:
        n=stamp(head); x[:n]*=(.5-.5*np.cos(np.linspace(0,np.pi,n,dtype='f')))[:,None]
    if tail:
        n=stamp(tail);x[-n:]*=(.5+.5*np.cos(np.linspace(0,np.pi,n,dtype='f')))[:,None]
    return x
def enqueue(take,t,src,duration,rate,text,gain):
    CUES.append(dict(recording=take,description=text,start_s=t,end_s=round(t+duration,5),first_picture_frame=1+int(t*FPS+1e-6),source_in_s=src,source_out_s=round(src+duration*rate,6),playback_speed=rate,gain_db=gain))
def score():
    # The 150 BPM performance remains continuous. The low-passed copy follows the same clock.
    x=source('680',54.4,DURATION)
    x=filt(x,26,'highpass')
    pocket=env(N,[(0,0),(7.87,0),(8.2,.7),(8.96,.79),(9.72,.67),(10.53,.32),(11.17,0)])
    soft=filt(x,1650)
    x+=(soft-x)*pocket[:,None]
    del soft,pocket
    gain=[(0,.1),(5.4,.08),(7.85,0),(8.21,-1.7),(9.15,-3.45),(9.96,-2.36),
          (10.68,-1.1),(11.18,.12),(11.52,-.23),(16.4,-.01),(17.65,-.19),
          (20.55,-.14),(20.8,.0),(23.74,0),(24.01,-.43),(24.47,0),
          (26.1,.15),(30.0,.32),(35.2,.26),(36.65,0),(39.88,0)]
    x*=amp(env(N,gain))[:,None]
    enqueue('680',0.,54.4,DURATION,1.,'Epical Drums 05. Continuous excerpt, with a slight high-frequency roll-off inside the passage.',gain)
    return fade(x,.003,.55)

def field():
    bus=np.zeros((N,2),dtype='f')
    def mix(take,t,src,duration,gain,tag,*,rate=1.,pan=(0.,0.),hp=72,lp=6800,width=1.,room=0.,head=.055,tail=.24):
        take=str(take)
        a,b=stamp(t),stamp(t+duration)
        assert 0<=a<b<=N
        x=source(take,src,duration,rate)
        x=filt(filt(x,hp,'highpass'),lp)
        if width!=1:
            mid=(x[:,0]+x[:,1])*.5
            x[:]=mid[:,None]+(x-mid[:,None])*width
        if pan[0] or pan[1]:
            f=env(b-a,[(0,pan[0]),(duration,pan[1])])
            x[:,0]*=np.sqrt(1.-f)
            x[:,1]*=np.sqrt(1.+f)
        if isinstance(gain,(int,float)):x*=amp(gain)
        else:x*=amp(env(b-a,gain,t))[:,None]
        fade(x,head,tail)
        bus[a:b]+=x
        if room:
            # Early travertine returns. All six taps use the actual recording.
            reflected=filt(x,2300)
            for j,(delay,level) in enumerate([(.041,.185),(.073,.112),(.126,.096),(.162,.091),(.224,.082),(.32,.058)]):
                d=a+stamp(delay)
                e=min(N,d+b-a)
                if e>d:
                    s=reflected[:e-d,::-1] if j%2==0 else reflected[:e-d]
                    bus[d:e]+=s*(room*level)
        enqueue(take,t,src,duration,rate,tag,gain)
    # Valley. Elevated wind and voices become closer to the lens before the tunnel.
    mix(1267,0.,6.7,8.37,[(0,-18.75),(2.9,-16.2),(4.97,-20.3),(7.89,-21.6),(8.32,-38)],
        'Air over the tiled roofs',rate=.92,pan=(-.26,.27),hp=194,lp=4250,width=1.25,head=.071,tail=.35)
    mix(364,0.,25.7,8.52,[(0,-18.25),(3.72,-15.6),(5.2,-11.2),(7.53,-10.4),(8.24,-27.5)],
        'Street murmur rising as the arches approach',rate=.93,hp=178,lp=3120,pan=(.19,-.32),width=1.38,room=.56,head=.077,tail=.28)
    mix(2432,.084,0.,2.78,8.35,'First flock across the plaza',pan=(.6,-.54),hp=448,lp=6560,width=.97,room=.39,head=.31,tail=.55)
    mix(1471,4.284,0.,1.62,-14.5,'Air past the travertine',rate=.835,hp=134,lp=4380,pan=(-.36,.32),room=.23)
    mix(2432,5.114,.144,1.437,12.15,'Flutter above the right arcade',rate=.849,pan=(.24,.72),hp=372,lp=5010,room=.64,head=.38,tail=.228)
    # The audience stays behind stone until the threshold at frame 449.
    mix(1486,7.399,0.,5.43,[(7.40,-16.7),(8.45,-17.5),(9.68,-21.3),(11.15,-31.6)],
        'Low arcade return receding down the passage',rate=1.04,hp=48,lp=2620,width=1.04,room=.71,tail=.86)
    mix(364,7.806,12.44,6.53,[(7.81,-21.6),(9.06,-17.8),(10.35,-13.7),(11.11,-9.6),(11.92,-16.8),(14.22,-30.1)],
        'Voices behind stone and under the vault',hp=114,lp=850,width=.83,room=1.24,head=.39,tail=.65)
    mix(3022,8.35,.181,5.82,[(8.46,-30.5),(10.583,-18.8),(11.13,-13.9),(12.32,-17.2),(13.85,-23.9)],
        'Arena chant heard through the opening',rate=.879,hp=162,lp=1340,width=1.27,room=1,head=.855,tail=1.35)
    mix(462,10.539,0.,9.1,[(10.573,-22.2),(11.37,-16.9),(11.8,-15.3),(12.66,-17.1),(14.44,-20.9),
         (16.71,-22.69),(17.69,-26.2),(19.25,-31.2)],'Arena roar opening on the first brass hit',
         rate=.925,hp=168,lp=4285,width=1.6,room=.83,head=.24,tail=1.41)
    mix(364,10.83,39.14,15.88,[(10.83,-23),(11.55,-13),(13.04,-14.2),(17.33,-12.1),
         (17.84,-17.25),(20.54,-18.15),(21.05,-14.32),(25.41,-14.3),(26.53,-32.8)],
         'Lower audience and the turn over the sand',rate=.923,hp=192,lp=2970,pan=(-.17,.184),width=1.27,room=.67,head=.45,tail=.812)
    # Chant accents follow the procession. A closer breath of air at the embroidery.
    mix(3022,14.55,.007,12.51,[(14.55,-23.5),(16.7,-16.3),(17.61,-18.29),(19.92,-20.1),(20.85,-13.1),
         (21.84,-12.86),(22.91,-14.6),(24.37,-13.6),(25.41,-14.34),(25.93,-26.97)],
         'Three rises from the seated crowd',rate=.8,hp=173,lp=2650,width=1.24,room=.71,head=.42,tail=.493)
    mix(1471,16.983,0.,1.88,-16.87,'The standard enters the foreground',rate=.676,pan=(-.56,.54),hp=235,lp=5580,room=.24)
    mix(1267,17.27,1.533,3.892,[(17.27,-24.3),(17.74,-16.32),(19.91,-19.05),(20.57,-16.5),(21.1,-28)],
        'Wind in the suspended banner',rate=1.142,pan=(.28,-.33),hp=391,lp=5308,width=1.22,head=.39,tail=.412)
    # Air becomes prominent as the listener clears the canvas.
    mix(1471,24.956,0.,2.14,-13.87,'Crane past the awning',rate=.623,hp=105,lp=4775,pan=(.26,-.37),width=1.14,room=.41)
    mix(1267,25.189,12.331,14.811,[(25.19,-27.8),(26.13,-16.13),(27.36,-15.89),(30.17,-19.46),
         (31.7,-15.86),(34.59,-19.01),(36.71,-21.2),(38.17,-24.3),(39.99,-34.2)],
         'Air above linen, then the pull away',rate=.864,hp=173,lp=5843,pan=(-.355,.357),width=1.15,head=.413,tail=1.38)
    mix(2432,26.115,2.455,1.015,-3.22,'Distant bird over the perimeter',rate=1.087,hp=636,lp=4650,pan=(-.6,-.04),room=.47,head=.33,tail=.21)
    mix(462,25.378,1.45,9.785,[(25.378,-23.4),(27.39,-24.6),(29.51,-21.89),(31.96,-25.34),
         (34.98,-30.39)],'Cheering behind the awning',rate=.793,hp=187,lp=993,width=1.7,room=.667,head=.611,tail=1.275)
    mix(364,30.344,19.5,9.636,[(30.35,-21.5),(33.85,-23.67),(35.57,-21.7),(37.511,-23.7),
         (38.84,-29.68),(39.96,-42.8)],'Valley murmur returns under the last drum decay',rate=.84,hp=147,lp=1119,width=1.417,room=.08,head=1.24,tail=1.73)
    return fade(bus,.024,.48)

def k_power(x):
    # BS.1770 K weighting at 48 kHz, stereo sum
    sos=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1.,-1.69065929318241,.73248077421585],
                  [1.,-2.,1.,1.,-1.99004745483398,.99007225036621]])
    y=signal.sosfilt(sos,x,axis=0)
    return np.einsum('ij,ij->i',y,y)
def level(p):
    return float(-.691+10.*math.log10(np.maximum(np.mean(p),1.e-14)))
def loudness(x):
    e=k_power(x).reshape(-1,stamp(.1)).mean(axis=1)
    w=np.convolve(e,[.25]*4,'valid')
    floor=10**((-70.+.691)*.1)
    gate=max(floor,np.mean(w[w>floor])*.1)
    return level(w[w>gate])
def intersample_peaks(x):
    # Measure at four points/sample in chunks to cap memory.
    peaks=np.empty(N,dtype='f')
    for start in range(0,N,SR//2):
        a,b=max(0,start-42),min(N,start+SR//2+42)
        fine=signal.resample_poly(x[a:b],4,1,axis=0,window=('kaiser',8.6))
        ch=np.amax(np.abs(fine.reshape(-1,4,2)),axis=(1,2))
        peaks[start:start+SR//2]=ch[start-a:start-a+SR//2]
    return peaks
def deliver(music,fx):
    unmastered=music+fx
    pre=loudness(unmastered)
    gain=-14.53-pre
    mix=unmastered*amp(gain)
    tp=intersample_peaks(mix)
    # A stereo-linked lookahead envelope preserves the score's dynamics.
    excess=np.maximum(0.,db(tp)+1.85)
    envelope=ndimage.maximum_filter1d(excess,size=stamp(.023),origin=stamp(.006))
    envelope=ndimage.uniform_filter1d(envelope,stamp(.009))
    envelope=ndimage.uniform_filter1d(envelope,stamp(.001))
    mix*=amp(-envelope[:,None])
    tw=OUT/'mix.wav'
    sf.write(tw,mix,SR,'PCM_24')
    delta=amp((gain-envelope)[:,None])
    e1=k_power(music*delta)
    e2=k_power(fx*delta)
    el=k_power(mix)
    body=[]
    for i,(l,r) in enumerate(zip(GRID[:-1],GRID[1:])):
        s=slice(stamp(l),stamp(r))
        body.append(dict(shot=STOPS[i],start=l,end=r,mono_correlation=round(float(np.corrcoef(mix[s].T)[0,1]),3),
            score_lkfs=round(level(e1[s]),2),effects_lkfs=round(level(e2[s]),2),master_lkfs=round(level(el[s]),2)))
    info=sf.info(tw)
    assert info.channels==2 and info.samplerate==SR and info.frames==N
    assert np.isfinite(mix).all()
    ff=subprocess.run(['ffmpeg','-nostdin','-v','info','-threads','1','-filter_threads','1','-i',str(tw),'-af',
        'ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True)
    summ=ff.stderr.decode('utf-8','replace').split('Summary:')[-1].strip()
    (OUT/'ebur128.txt').write_text(summ+'\n',encoding='utf-8')
    peak=float(re.search(r'Peak:\s*([-.0-9]+)',summ)[1])
    integrated=float(re.search(r'I:\s*([-.0-9]+)',summ)[1])
    lra=float(re.search(r'LRA:\s*([-.0-9]+)',summ)[1])
    report=dict(file=tw.name,frames=info.frames,rate=SR,channels=2,format=info.subtype,duration=DURATION,
        program_lufs=integrated,program_dbtp=peak,lra_lu=lra,boost_db=round(float(gain),3),
        max_reduction_db=round(float(envelope.max()),3),limiting_fraction=round(float(np.mean(envelope>.1)),5),
        music_lufs=round(loudness(music*delta),2),effects_lufs=round(loudness(fx*delta),2),
        sections=body)
    print(json.dumps(report,indent=2))
    (OUT/'measurement.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    assert -15.01<=integrated<=-14 and peak<=-1.5
def provenance():
    cues=sorted(CUES,key=lambda x:x['start_s'])
    receipt=dict(source='Mixkit',timebase_fps=FPS,seconds=DURATION,source_metadata=RECEIPTS,cues=cues)
    (OUT/'cue-sheet.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    notes=['# Sound credits','','The film uses a continuous excerpt from [Epical Drums 05 by Grigoriy Nuzhny](https://mixkit.co/free-stock-music/tag/cinematic/), starting 54.4 seconds into the performance. The large drum and brass entrance meets frame 449 at 11.2 seconds. Recorded crowd, wing and wind cues follow the camera through the amphitheatre.','',
           'Mixkit publishes separate [music](https://mixkit.co/license/modal/musicFree/) and [sound effects](https://mixkit.co/license/modal/sfxFree/) terms. Keep the recordings in the finished film. The cue sheet identifies them for rebuilding the mix.','',
           '## Recordings','','| ID | Recording | Source |','| --- | --- | --- |']
    for k,v in RECEIPTS.items():
        notes.append(f"| {k} | {v['title']} | [Mixkit catalogue]({v['catalogue']}) |")
    notes+=['','## Cue sheet','','Times in seconds from the first film frame. The source in column gives the start in each recording.','',
        '| Film in | Film out | ID | Source in | Role |','| ---: | ---: | --- | ---: | --- |']
    for c in cues:
        notes.append(f"| {c['start_s']:.3f} | {c['end_s']:.3f} | {c['recording']} | {c['source_in_s']:.3f} | {c['description']} |")
    (OUT/'Sound credits.md').write_text('\n'.join(notes)+'\n',encoding='utf-8')
if __name__=='__main__':
    score_bus=score()
    atmosphere=field()
    deliver(score_bus,atmosphere)
    provenance()
