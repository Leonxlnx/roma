"""Create the accompanying local screening page from actual film frames."""
from pathlib import Path
import cv2 as cv
import numpy as np
import shutil,json,zipfile,sys
cv.setNumThreads(1)
root=Path(__file__).resolve().parents[1]
src=root/'src'
work=root/'work'
out=root/'Film'
high='--40' in sys.argv
def screening_page():
    if high:
        import release40
        return release40.page(out)
    page=(src/'Watch.html').read_text(encoding='utf-8-sig')
    stills=sorted((out/'4K').glob('*.jpg'))
    if stills:
        with zipfile.ZipFile(out/'ROMA stills.zip','w',zipfile.ZIP_STORED) as z:
            for p in stills:z.write(p,'ROMA/'+p.name)
        with zipfile.ZipFile(out/'ROMA stills.zip') as z:assert z.testzip() is None
        page=page.replace('<!--PRINTS-->','<a class="secondary" href="ROMA%20stills.zip" download>4K stills</a>')
    if (out/'4K'/'00 - Clay study.jpg').exists() and (out/'4K'/'01 - The valley.jpg').exists():
        page=page.replace('<!--CLAY-->',"""<details id="model">
<summary>Compare the clay model with the finished scene</summary>
<label class="slider">
  <img loading="lazy" decoding="async" src="4K/01%20-%20The%20valley.jpg" alt="The Colosseum in warm sunlight">
  <img loading="lazy" decoding="async" class="clay" src="4K/00%20-%20Clay%20study.jpg" alt="The same 3D geometry with a plain clay surface">
  <i aria-hidden="true"></i>
  <input id="compare" aria-label="Amount of clay model visible" type="range" min="0" max="100" step="0.1" value="42">
</label>
<div class="key"><a href="4K/00%20-%20Clay%20study.jpg" download>Clay render</a><a href="4K/01%20-%20The%20valley.jpg" download>Color render</a></div>
</details>""")
    (out/'Watch.html').write_text(page,encoding='utf-8')
def frames():
    if high:
        import release40
        return release40.frames(out)
    lst=[]
    for f in [39,154,211,301,484,593,714,827,950]:
        a=cv.imread(str(work/'graded'/('ROMA_%04d.png'%f)))
        if a is None:raise FileNotFoundError(f)
        lst.append(cv.resize(a,(448,252),interpolation=cv.INTER_AREA))
    card=np.vstack([np.hstack(lst[i:i+3]) for i in [0,3,6]])
    cv.imwrite(str(out/'Scenes.jpg'),card,[cv.IMWRITE_JPEG_QUALITY,94])
    pic=cv.imread(str(work/'graded'/'ROMA_0039.png'))
    cv.imwrite(str(out/'Cover.jpg'),pic,[cv.IMWRITE_JPEG_QUALITY,97])
    screening_page()
def sources():
    temp=out/'ROMA source.new.zip'
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for path in sorted(src.iterdir()):
            if path.suffix not in ('.md','.py','.html','.txt'):continue
            z.write(path,'src/'+path.name)
        z.write(out/'Credits.md','Credits.md')
        for path in [work/'sound'/'cue-sheet.json',work/'sound'/'Sound credits.md']:
            z.write(path,'work/sound/'+path.name)
        cues=json.loads((work/'sound'/'cue-sheet.json').read_text(encoding='utf-8-sig'))
        if high:
            assert cues['timebase_fps']==40 and cues['seconds']==40
            assert all(k['first_picture_frame']==1+int(k['start_s']*40+1e-6) for k in cues['cues'])
        for folder in ('audio','reports'):
            for path in sorted((root/folder).rglob('*')):
                if path.suffix in ('.json','.md'):
                    z.write(path,path.relative_to(root))
        z.write(src/'Build.md','README.md')
    with zipfile.ZipFile(temp) as z:
        assert z.testzip() is None
        assert not any(n.lower().endswith(('.mp3','.wav','.flac','.mp4')) for n in z.namelist())
    temp.replace(out/'ROMA source.zip')
if __name__=='__main__':
    if 'sources' in sys.argv:sources()
    if 'frames' in sys.argv:frames()
    elif 'page' in sys.argv:screening_page()
    if high and 'offline' in sys.argv:
        import release40
        release40.offline(out)
