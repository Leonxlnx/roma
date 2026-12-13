"""Photographic grade for the stills."""
from master import *
cv.setNumThreads(1)
src=WORK/'stills'
dest=OUT/'4K'
dest.mkdir(exist_ok=True)
for path in sorted(src.glob('ROMA_*.png')):
    frame=int(path.stem.split('_')[-1])
    target=dest/('%02d - '%(shot(frame)+1)+['The valley','The arches','The passage','The arena','Gold on silk','The procession','The awning','Overhead','Rome'][shot(frame)]+'.jpg')
    if target.exists():continue
    a=read(path)
    assert a.shape==(2160,3840,3)
    img=grade(a,frame,False)
    jpg=(img*255+.5).astype('uint8')
    args=[cv.IMWRITE_JPEG_QUALITY,98,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    assert cv.imwrite(str(target),jpg,args)
    print(target,flush=True)
    del jpg,img,a

for path in sorted(src.glob('Clay_*.png')):
    target=dest/'00 - Clay study.jpg'
    if target.exists():continue
    a=read(path)
    assert a.shape==(2160,3840,3)
    v=grey(a)
    # Subdued ivory highlights with graphite shadows retain the shape of the model.
    v=np.interp(v,[0,.15,.28,.51,.73,.975,1],[.048,.094,.209,.495,.803,.985,1.]).astype('f')
    tint=v[:,:,None]*bgr(.929,.97,1)+((1-v)**3)[:,:,None]*bgr(.076,.049,.027)
    tint+=(.19*(v-blur(v,1.745)))[:,:,None]
    jpg=(sat(tint)*255+.5).astype('uint8')
    args=[cv.IMWRITE_JPEG_QUALITY,98,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    assert cv.imwrite(str(target),jpg,args)
    print(target,flush=True)
    del jpg,tint,a
