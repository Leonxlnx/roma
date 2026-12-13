"""The festival procession, staged across the sand."""
from musicians import *
from drapery import hem
def procession():
    log('Preparing the pompa')
    random.seed(4587)
    root=instance(None,'The procession',PARADE)
    root.empty_display_size=.18
    bakeKeys(root,'location',[(f,(21.5-(f-1)/25*SPEED,0,.0055)) for f in range(-19,1040,25)])
    legset=[]
    delay=lambda i:.634*sin(.76+i*2.52)
    for i in range(6):
        skin='Skin'+str(i)
        ob=legs(0,skin).obj('Stride '+str(i),PARADE)
        ob.shape_key_add(name='Contact',from_mix=False)
        for j in range(1,16):
            key=ob.shape_key_add(name='Stride '+str(j),from_mix=False)
            key.data.foreach_set('co',np.array(legs(j/16,skin).v,dtype='f').ravel())
            for f in range(-27,1041,PERIOD):
                for a in [-1,0,1]:
                    key.value=1-abs(a)
                    key.keyframe_insert('value',frame=f+delay(i)+PERIOD*(j+a)/16)
        legset.append(ob)
    ranks=[(0,'horn',[-2.25,-.75,.75,2.25]),(1.924,'sign',[-3.234,0,3.234]),(3.616,'drum',[-2.29,-.774,.774,2.29]),(5.076,'horn',[-3,-1.5,0,1.5,3]),(6.88,'sign',[-3.58,3.58]),(8.42,'drum',[-3.567,3.567]),(10.084,'sign',[-3.588,3.588]),(11.822,'drum',[-3,-1.5,0,1.5,3]),(13.517,'horn',[-2.25,-.75,.75,2.25]),(15.366,'sign',[-3.183,0,3.183])]
    ranks+=[(k,'float',[-.866,.866]) for k in (6.943,8.466,10.003)]
    used=set()
    n=0
    for x,task,places in ranks:
        for y in places:
            n+=1
            g=G();k=I(0,5)
            skin='Skin'+str(k)
            robe='Crimson' if task=='sign' else ('Stola0' if n%4==0 else 'Stola13')
            trim='Embroidery' if task=='sign' else 'Wine'
            tunic(g,task,skin,robe,trim,n)
            ob=g.obj('Pompa • '+task,PARADE,(x,y,0),-pi/2)
            ob.parent=root
            if k not in used:lo=legset[k];used.add(k)
            else:lo=instance(legset[k].data,'Sandals',PARADE)
            lo.location=(x,y,0);lo.rotation_euler[2]=-pi/2;lo.parent=root
            stature=1.0 if task=='float' else 1+.032*sin(1.71*n)+.013*sin(n*6.124)
            width=.994+.041*cos(n*2.322)
            ob.scale=lo.scale=(width,width,stature)
            if task=='sign':
                v=embroidered(.902,1.412,1,I(12,65),'Processional standard')
                v.parent=ob;v.location=(0,-.418-STANDARD_REACH,3.652)
            if task=='drum':play_drum(ob,skin,n)
            mantle(ob,task,n)
            hem(ob,robe,trim,n,delay(k))
            for f in range(-27,1041,PERIOD):
                for j in range(4):
                    moment=f+delay(k)+PERIOD*j*.25
                    ob.location.z=-.019*cos(j*pi)*stature
                    ob.keyframe_insert('location',index=2,frame=moment)
                    if task!='float':
                        ob.rotation_euler.y=(.011 if task=='sign' else .016)*sin(j*pi/2+.24)
                        ob.keyframe_insert('rotation_euler',index=1,frame=moment)
                        ob.rotation_euler.z=-pi/2+.029*sin(j*pi/2-.873)
                        ob.keyframe_insert('rotation_euler',index=2,frame=moment)
    for k in set(range(6))-used:legset[k].hide_render=legset[k].hide_viewport=True
    # The festival effigy rides a carved litter
    g=G()
    for sign in (-1,1):
        g.beam((-2.37,sign*.679,1.462),(2.37,sign*.679,1.462),.067,'Gold',12)
        for d in (-1,1):
            g.ball(2.37*d,sign*.679,1.462,.092,.081,.081,'Gilt',10,6)
            g.beam((2.26*d,sign*.679,1.462),(2.31*d,sign*.679,1.462),.079,'Bronze',12)
    for z,ht,w,d,m in [(1.571,.167,2.665,1.553,'Gold'),(1.723,.193,2.487,1.473,'Wine'),(1.879,.14,2.578,1.552,'Gilt'),(2.022,.172,1.861,1.24,'Porphyry')]:
        g.box(0,0,z,w,d,ht,m,.025)
    for sign in (-1,1):
        for j in range(15):
            a=(j-7)*.158
            g.ball(a,sign*.741,1.732,.037,.023,.041,'Gilt',9,5)
            g.ball(a,sign*.749,1.732,.021,.022,.021,'Bronze',7,4)
        g.wire([((j-10)*.119,sign*.745,1.747+.056*sin(j*pi*.3)) for j in range(21)],.006,'Gold',5)
        for j in range(8):
            g.ball(sign*1.249,(j-3.5)*.177,1.734,.024,.044,.039,'Gilt',9,4)
    g.add(statue(3,'Gilt'),(0,0,2.089),-.68,.948)
    litter=g.obj('Festival litter',PARADE,(8.463,0,0));litter.parent=root
    for f in range(-27,1041,PERIOD):
        for j in range(4):
            litter.location.z=-.019*cos(j*pi)
            litter.keyframe_insert('location',index=2,frame=f+PERIOD*j*.25)
    log('Pompa assembled',n)
