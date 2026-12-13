"""Continuity monitor for a range in the completed exposure sequence."""
from master import *
cv.setNumThreads(1)
def check(a,b,columns,rows,size):
    slots=columns*rows
    files=list(range(a,b+1))
    chosen=np.round(np.linspace(a,b,slots)).astype(int)
    cols=[]
    points=[]
    for f in files:
        p=name(f)
        fr=cv.imread(str(p),cv.IMREAD_REDUCED_COLOR_4)
        if fr is None:raise FileNotFoundError(p)
        if f in chosen:cols.append(cv.resize(fr,(size,size*9//16),interpolation=cv.INTER_AREA))
        y=cv.cvtColor(fr,cv.COLOR_BGR2GRAY)
        if f>a:
            d=cv.absdiff(y,yprev)
            points.append((f,np.abs(np.mean(y)-np.mean(yprev)),np.mean(d),np.max(d)))
        yprev=y
    p=np.asarray(points)
    top=(p[:,2]-(np.median(p[:,2])))/(np.std(p[:,2])+1e-4)
    print(a,b,'consecutive frames. Pairwise luminance delta min, median, max',np.round(np.percentile(p[:,2],[0,50,100]),3))
    print('Abrupt brightness changes near',p[np.abs(p[:,1])>4,0].astype(int).tolist()[:14])
    print('Potential stills',p[p[:,2]<.12,0].astype(int).tolist()[:24],'check',p[top>3.7,0].astype(int).tolist()[:12])
    assert len(cols)==slots
    save(WORK/('check40' if FPS==40 else 'samples')/f'QC{a:04d}-{b:04d}.jpg',np.vstack([np.hstack(cols[k:k+columns]) for k in range(0,len(cols),columns)]).astype('f')/255)
if __name__=='__main__':check(*map(int,sys.argv[1:6]))
