"""Fitted lower tunics with a light, delayed swing at the hem."""
from musicians import *
W=72
LEVELS=[
    (.535,.248,.225),(.541,.25,.225),(.549,.25,.224),(.555,.249,.223),
    (.576,.247,.221),(.582,.246,.22),(.588,.246,.219),(.607,.243,.215),
    (.648,.236,.205),(.698,.227,.189),(.751,.217,.177),(.804,.21,.169),
    (.852,.201,.161),(.885,.193,.154),(.924,.187,.151),(.947,.18,.146),
    (.961,.169,.138),(.994,.163,.136)]
theta=(tau/W)*np.arange(W)[None,:]
ac=np.cos(theta);sn=np.sin(theta)
h,rx,ry=(np.asarray(a)[:,None] for a in zip(*LEVELS))
free=np.clip((.953-h)/.407,0,1)
below=(h<.925).astype('f')
def pattern(n,phase):
    # The upper part stays inside the leather girdle. The lower part is lofted
    # over the moving thighs, with a different pull on each side of the cloth.
    a=tau*phase
    shifts=[]
    for side in (-1,1):
        _,knee,hip,_=march_pose(phase,side)
        frac=np.clip((.889-h)/(hip.z-knee.z),0,1)
        shifts.append(np.maximum(0,-knee.y*frac+.141+.014*np.exp(-((h-.784)/.072)**2)-ry))
    left,right=shifts
    lane=np.clip(.5+1.51*ac,0,1)
    lane=lane*lane*(3-2*lane)
    reach=(left*(1-lane)+right*lane)
    reach+=.121*abs(right-left)*np.clip(1-abs(ac)*2,0,1)
    front=np.maximum(0,-sn)
    weight=(.42+.58*free)
    pleat=weight*(.0081*np.cos(15*theta+n*.5+free*.81+.29*np.sin(a))+.0047*np.sin(10*theta-h*3.1+n+.82*free*np.cos(a+.54)))
    slack=.0067*free*free*np.cos(5*theta+n+2*a)
    x=(rx+pleat)*ac+.0081*free**2*np.cos(a-.62)
    shape=np.sign(sn)*np.abs(sn)**(.852-.17*free)
    y=(ry+pleat+slack+reach*below*(sn<0))*shape
    y+=.012*free**1.5*np.sin(2*a-1.11)*(sn>0)
    # A rising knee lifts the weighted gold band toward the front.
    z=h+free*(.011*np.sin(5*theta+h*4+n*.4)+.007*np.cos(9*theta+free+a)
       +.218*reach*front+.012*np.sin(a-.84)*ac)
    return np.stack((x,y,z),axis=-1).astype('f')

def hem(ob,robe,trim,n,delay):
    g=G()
    def cloth(i,j):
        if j in (0,2,4):return 'Embroidery'
        if j in (1,3):return trim
        return robe
    g.patch(pattern(n,0).tolist(),cloth,True,False,True)
    skirt=g.obj('Moving hem',PARADE)
    skirt.parent=ob
    skirt.shape_key_add(name='First contact',from_mix=False)
    for j in range(1,16):
        key=skirt.shape_key_add(name='Pleats %02d'%j,from_mix=False)
        key.data.foreach_set('co',pattern(n,j/16).ravel())
        for step in (-1,0,1,15):
            key.value=1. if step==0 else 0.
            key.keyframe_insert('value',frame=-27+delay+PERIOD*(j+step)/16)
    anim=skirt.data.shape_keys.animation_data
    curves=anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
    for fc in curves:
        fc.modifiers.new('CYCLES')
    return skirt
