"""Rain and mineral deposition. All channels synthesised in metre space."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import quarry as m
from quarry import np,cv,field,fract,sat,save
cv.setNumThreads(1)
def ageing():
    m.rng=np.random.default_rng(216960)
    m.reset(2048)
    x,y=m.x,m.y
    p=fract(5,6,.64)
    xx=x+.0047*fract(7,6,.48)+.0012*field(41,32)
    yy=y+.0151*fract(6,5,.44)+.002*field(44,59)
    phase=fract(8,7,.645,.53,xx,yy)
    # Large damp regions. Hard edges at the inner margins of mineral rings.
    chalk=fract(23,5,.714,1.446,xx,yy)
    salt=.68*phase+.46*p+.41*chalk
    scale=sat(.49+salt*.233)
    rings=sat(.08/(.041+np.abs(salt-1.42)))
    mottled=sat(.43+.038*chalk-.21*scale+.19*rings+.21*sat(-salt-.275)+.19*field(1269,1982))
    # Narrow vertical tongues form where water drains along a fracture.
    channels=(field(28,3,xx,yy)*.4+field(108,7,xx,yy)*.52+field(313,22,xx,yy)*.61+field(790,129,xx,yy)*.49)
    stain=sat((.87*channels+.22*phase+.166*salt+.128*field(2048)-.25)*.831)
    # Longer rust veins following grain boundaries and crumbling edges.
    lost=sat((.51*field(267,537,px=xx,py=yy)+.67*field(721,1524,px=xx,py=yy)+.494*field(1044,591)+.329*chalk+.28*phase-1.19)*1.533)
    lost=sat(lost+.32*rings+.12*scale)
    save('Mineral deposits',[mottled,stain,lost])
    # Wide, organically intersecting cloud shadows on ground and walls
    m.reset(1024)
    base=fract(6,7,.539)
    umbra=fract(5,7,.61,1.25,px=m.x+.071*base,py=m.y+.048*field(6,8))
    alpha=cv.GaussianBlur(sat((umbra+.21*base-.36)*.825),(0,0),4.4)
    save('Light breaks',alpha)
if __name__=='__main__':ageing()
