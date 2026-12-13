"""Create the local cinema page, thumbnails and four full-resolution stills from the actual exposures."""
from pathlib import Path
import math,io,zipfile,html,re,os,shutil,json
from urllib.parse import unquote
from PIL import Image,ImageCms
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
src=Path(__file__).resolve().parent
root=src.parent
work=root/'work'
graded=work/'graded40'
# Time is measured from the first exposure, frame one.
chapters=(62,246,337,462,774,948,1142,1403,1519)
photos=[(62,'Kolosseum'),(462,'Arena'),(764,'Standarte'),(1575,'Abend in Rom')]
profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()

def rgb(f):
    path=graded/f'ROMA_{f:04d}.png'
    with Image.open(path) as a:
        assert a.size==(1920,1080) and a.mode=='RGB'
        return a.copy()

def jpeg(im,q=96):
    data=io.BytesIO()
    im.save(data,format='JPEG',quality=q,subsampling=0,optimize=True,progressive=True,icc_profile=profile)
    assert data.tell() < 4_780_000
    with Image.open(io.BytesIO(data.getvalue())) as jpeg:
        assert jpeg.info['icc_profile']==profile and jpeg.size==im.size and jpeg.mode=='RGB'
        score=cv.PSNR(np.asarray(jpeg),np.asarray(im))
    assert score>35,score
    return data.getvalue()

def frames(out):
    card=Image.new('RGB',(3*448,3*252))
    for i,f in enumerate(chapters):
        card.paste(rgb(f).resize((448,252),Image.Resampling.LANCZOS),(i%3*448,i//3*252))
    (out/'Scenes.jpg').write_bytes(jpeg(card,94))
    (out/'Cover.jpg').write_bytes(jpeg(rgb(chapters[0]),97))
    tmp=out/'Bilder.tmp'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_STORED) as z:
        for i,(f,name) in enumerate(photos,1):
            z.writestr(f'{i:02} {name}.jpg',jpeg(rgb(f)))
    with zipfile.ZipFile(tmp) as z:assert z.testzip() is None and len(z.namelist())==4
    tmp.replace(out/'ROMA - Bilder.zip')
    preview=root/'Review'/'Original.png'
    if preview.is_file():
        with Image.open(preview) as old:
            assert old.size==(1920,1080)
            (out/'Entwurf.jpg').write_bytes(jpeg(old.convert('RGB')))
    page(out)
    print('JPEG files and chapters verified.',flush=True)

process="""<details id="model">
<summary>Vom ersten Entwurf zum Film</summary>
<label class="slider">
  <img loading="lazy" decoding="async" src="Cover.jpg" alt="Rom mit den überarbeiteten Bäumen, Häusern und Steinflächen">
  <img loading="lazy" decoding="async" class="early" src="Entwurf.jpg" alt="Früher Entwurf des Kolosseums">
  <i aria-hidden="true"></i>
  <input id="compare" aria-label="Anteil des ersten Entwurfs" type="range" min="0" max="100" step="0.1" value="42">
</label>
<div class="key"><span>Erster Entwurf</span><span>Film</span></div>
</details>"""

def credits(out):
    lines=(out/'Credits.md').read_text(encoding='utf-8-sig').splitlines()
    tags=['<!doctype html><html lang="en"><head><meta charset="utf-8">',
          '<meta name="viewport" content="width=device-width, initial-scale=1"><title>ROMA · Credits</title>',
          '<style>body{background:#100f0e;color:#d4cbba;font:16px/1.65 system-ui,sans-serif;max-width:76ch;padding:5vh 6%;margin:auto}a{color:#efc888;text-underline-offset:.2em}h1{font:45px/1 Georgia;letter-spacing:.15em;margin-bottom:.3em}h2,h3{font:26px/1.3 Georgia;color:#f8ecd5}h2{margin-top:2em}h3{margin-top:0}li{margin:1em 0}ul{padding:0 0 0 1.15em}</style></head>',
          '<body><main><a href="Watch.html" lang="de">← Zum Film</a>']
    within=False
    for raw in lines:
        if not raw.strip():continue
        row=html.escape(raw)
        row=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',row)
        row=re.sub(r'\[([^\]]+)\]\((https?://[^ )]+)\)',r'<a href="\2" target="_blank" rel="noopener">\1</a>',row)
        if within and not row.startswith('- '):
            tags.append('</ul>');within=False
        if row.startswith('- '):
            if not within:tags.append('<ul>');within=True
            tags.append('<li>'+row[2:]+'</li>')
        elif row.startswith('#'):
            heading=row.split(' ',1)
            n=len(heading[0])
            tags.append(f'<h{n}>'+heading[1]+f'</h{n}>')
        else:tags.append('<p>'+row+'</p>')
    if within:tags.append('</ul>')
    tags.append('<a href="Watch.html" lang="de">← Zum Film</a></main></body></html>')
    (out/'Credits.html').write_text('\n'.join(tags),encoding='utf-8')

def page(out):
    assert (out/'ROMA.mp4').is_file()
    data=(src/'Watch40.html').read_text(encoding='utf-8-sig')
    if (out/'Credits.md').exists():
        credits(out)
        data=data.replace('href="Credits.md"','href="Credits.html"')
    data=data.replace('<!--PROCESS-->',process if (out/'Entwurf.jpg').is_file() else '')
    data=data.replace('__SIZE__',str(round((out/'ROMA.mp4').stat().st_size/1_000_000)))
    hq=out/'ROMA-HQ.mp4'
    if hq.is_file():
        link=f'<!--HQ--><a href="ROMA-HQ.mp4" download title="Höhere Bitrate für den Videoschnitt">MP4 in hoher Qualität · {round(hq.stat().st_size/1_000_000)} MB</a><!--END-HQ-->'
        data=data.replace('<!--HQ-LINK-->',link)
    assert '25 fps' not in data and '__SIZE__' not in data
    (out/'Watch.html').write_text(data,encoding='utf-8')

def resources(data):
    return {unquote(url) for url in re.findall(r'(?:href|src)="([^"]+)"',data) if '://' not in url and not url.startswith('#')} | {'Scenes.jpg'}

def offline(out):
    body=(out/'Watch.html').read_text(encoding='utf-8')
    assert all((out/k).is_file() for k in resources(body))
    simple=re.sub(r'<!--BLEND-->.*?<!--END-BLEND-->','',body,flags=re.S)
    simple=re.sub(r'<!--HQ-->.*?<!--END-HQ-->','',simple,flags=re.S)
    assert '.blend"' not in simple
    required=resources(simple)|{'Credits.md'}
    assert {'Scenes.jpg','Cover.jpg','Credits.html','ROMA.mp4','ROMA - Bilder.zip','ROMA source.zip'}<=required
    tmp=out/'ROMA offline.tmp'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_STORED) as z:
        z.writestr('ROMA/Watch.html',simple.encode('utf-8'))
        for name in sorted(required):z.write(out/name,'ROMA/'+name)
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
        assert {k[5:] for k in z.namelist()}==required|{'Watch.html'}
        assert z.getinfo('ROMA/ROMA.mp4').file_size==(out/'ROMA.mp4').stat().st_size
    tmp.replace(out/'ROMA offline.zip')
    print('Offline package verified.',flush=True)
