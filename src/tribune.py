"""An inner crowd with curved hems, articulated applause and individual gestures.
The near seats are chosen in the building's coordinates, once, for the entire edit.
"""
from via import *
TRIBUNE='Cavea • onlookers'
RANGES=(34,20,45,33)

def hands(g,sg,elbow,wrist,openhand,clap,skin,cover=False):
    e=V(elbow);w=V(wrist)
    direction=(w-e).normalized()
    if openhand:direction=(direction*.361+Z*.714-Y*.083).normalized()
    if clap:direction=(Z*.614-Y*.736+X*.028*sg).normalized()
    if cover:direction=(-X*.933*sg-Y*.059+Z*.238).normalized()
    lateral=(X if openhand else Y if not clap else -Z)
    lateral=(lateral-direction.dot(lateral)*direction).normalized()
    normal=direction.cross(lateral).normalized()
    base=w+direction*.037
    rings=[]
    for t,b,h in [(-.016,.031,.023),(.017,.041,.025),(.06,.046,.023),(.087,.043,.019)]:
        row=[]
        for i in range(8):
            a=tau*i/8
            row.append(tuple(w+t*direction+(b*cos(a))*lateral+(h*sin(a))*normal))
        rings.append(row)
    g.patch(rings,skin,True,True,True)
    for k in range(4):
        r=k-1.5
        a=w+direction*.079+lateral*.021*r
        b=a+direction*(.035-.004*abs(r))+lateral*(.008*r if openhand else .001*r)
        c=b+direction*(.031-.006*abs(r))-normal*.011+lateral*(.005*r if openhand else .001*r)
        g.wire([a,b,c],lambda i:[.012,.011,.008][i],skin,5,True)
    g.beam(base-lateral*.029*sg,base+direction*.052-lateral*.063*sg,.017,skin,6,.011)

def lap(g,spec,n,a):
    # The radial back of each seat is +Y. The shaded undersurface of the
    # drapery runs just above the marble tread, behind the line of knees.
    skin=spec.skin;robe=spec.robe
    for side in (-1,1):
        ankle=V((side*.102,-.381-.028*sin(n*.79+side),-.378))
        knee=V((side*.103,-.369,.074))
        tube(g,ankle,knee,[(0,.033,.036),(.31,.044,.047),(.68,.056,.063),(1,.054,.06)],skin)
        tube(g,ankle,knee,[(.09,.043,.044),(.166,.044,.047)],'Umber')
        boots(g,ankle,.012,skin)
    low=(-.257 if spec.long else -.092)+.024*cos(.741*n)
    rings=[]
    for j,(front,behind,z1,z2,r) in enumerate([
        (-.476,-.264,low,low,.213),(-.477,-.266,low+.014,low+.014,.211),
        (-.48,-.265,low+.041,low+.041,.215),(-.481,-.264,.051,.003,.218),
        (-.471,-.209,.123,.012,.22),(-.411,-.073,.176,.007,.217),
        (-.343,.068,.186,.004,.217),(-.262,.136,.174,.008,.214),
        (-.177,.14,.192,.088,.19),(-.154,.13,.197,.183,.18)]):
        row=[]
        for i in range(28):
            u=i*tau/28
            t=.5+.5*math.copysign(abs(sin(u))**.761,sin(u))
            wrinkle=.011*cos(9*u+.461*j+.731*n)+.006*sin(13*u+.43*n-.021*a)
            x=(r*spec.wide+wrinkle)*math.copysign(abs(cos(u))**.86,cos(u))
            y=mix(front,behind,t)+wrinkle*sin(u)
            z=mix(z1,z2,t)+wrinkle*(1-t)+.008*(1-t)*sin(2.181*u+n)
            row.append((x,y,z))
        rings.append(row)
    def tint(i,j):return spec.trim if j==1 or (i in (17,24) and n%4==0) else robe
    g.patch(rings,tint,True,False,True)

def arm_pose(n,mode,sg,a,up,origin,lean,sway):
    shoulder=V(origin)
    raised=mode in (3,4) and (mode==4 or sg==(1 if n%2 else -1))
    covering=mode==2 and sg>0
    pulse=.5+.5*cos(a)
    if mode==1:
        target=V((sg*(.027+.131*pulse**.7),-.362-.068*lean,1.227+.053*cos(a+.23)+.048*sg))
    elif raised:
        target=V((sg*(.211+.047*sin(n+a)-.056*cos(a+.67*sg)),-.227+.047*sin(a+sg),1.81+.057*cos(a+sg)))
    elif covering:
        target=V((sg*.089,-lean-.161,1.654+.012*sin(a)))
    elif mode==5 and sg<0:
        target=V((-.128+.096*sin(a),-.346,1.264+.158*cos(a-.452)))
    elif sg==(-1 if n%3==1 else 1) and n%5 in (1,2,4):
        # Rest a hand at the waist or on the folds of a sash.
        crossing=(n%5==1 or n%4==0)
        target=V((sg*(.022 if crossing else .091),-lean-.234-.023*sin(a),1.142+.051*cos(n*.473)+.038*sin(a)))
    elif up:
        target=V((sg*.223,-.172-.046*sin(a+sg),.866+.028*cos(a)))
    else:
        target=V((sg*(.125+.019*sin(n*.479)),-.289-.028*cos(a+sg),1.043+.016*cos(a)))
    target.x+=sway
    toward=target-shoulder
    length=min(.533,toward.length)
    u=toward.normalized();target=shoulder+u*length
    bend=V((sg*.171,.231 if raised else .108,-.836))
    if covering:bend=V((.417,-.416,-.466))
    if raised:bend=V((sg*.35,.357,-.236))
    v=(bend-u*(bend.dot(u))).normalized()
    elbow=(target+shoulder)*.5+v*sqrt(max(.00014,.271**2-.25*length**2))
    elbow.x=clamp(sg*elbow.x,.217,.254)*sg
    return elbow,target,raised,covering

class Citizen:
    def __init__(self,id,up,upper):
        self.up=up
        self.n=n=id+1514
        rng=random.Random(13716+n*409)
        self.spec=spec=Resident(n,False)
        if not upper:
            spec.robe='Stola'+str(rng.choice((0,0,0,2,7,7,7,12,12,13,13,13,13,13)))
            spec.drape='Stola'+str(rng.choice((0,0,0,2,8,7,12,13,13,13,12,2,5)))
            spec.trim='Stola'+str(rng.choice((3,4,5,8,8,9,10,14,15)))
        else:
            spec.robe='Stola'+str(rng.choice(DYES))
        spec.over=rng.random()<(.48 if upper else .72)
        spec.wide=rng.uniform(.927,1.011)
        self.look=rng.uniform(-.326,.309)
        if spec.sty==2 and n%5 in (1,3):spec.sty=0
        veil=(spec.drape if n%3!=1 else spec.trim)
        if spec.sty==2 and upper and n%2==0:
            veil='Stola'+str(BOLD[(n//2)%len(BOLD)])
        spec.head=likeness(n,spec.skin,spec.hair,spec.long,spec.sty,veil)
        # Some raised voices, many watching the procession in silence.
        choices=(0,0,0,0,0,1,1,1,2,3,4,5) if up else (0,0,0,0,0,0,0,0,1,1,1,2,3,5,5)
        self.mode=rng.choice(choices)
        if spec.sty==3 and self.mode==2:self.mode=0
        self.period=rng.uniform(11,21) if self.mode==1 else rng.uniform(27,58) if self.mode in (3,4,5) else rng.uniform(64,132)
        self.start=rng.uniform(0.,self.period)
        self.height=rng.uniform(.972,1.021)
        self.tilt=rng.uniform(-.055,.058)
        self.twist=rng.uniform(-.127,.135)
        self.bow=rng.uniform(-.026,.15)
    def pose(self,phase):
        spec=self.spec;skin=spec.skin;robe=spec.robe
        up=self.up;n=self.n;a=tau*phase
        sway=.014*sin(n*.317)+.009*cos(a+.761)
        lean=(.029 if up else .073)+.024*cos(a)+.041*sin(n)
        bob=.031+.006*cos(a+.2)
        g=G();leg={}
        if not up:lap(g,spec,n,a)
        start=len(g.v)
        for sg in (-1,1):
            leg[sg]=step(phase,sg,0,n,spec.wide,bob,sway)
            if up:calf(g,skin,leg[sg])
        coat(g,n,leg,spec.wide,spec.low,bob,sway,lean,a,robe,spec.trim,torso=not up)
        if spec.over:mantle(g,n,spec.wide,bob,sway,lean,a,spec.drape,spec.trim,up and spec.long)
        g.cyl(sway,-lean,1.413+bob,.068,.151,skin,9,.063)
        neck=len(g.v)
        g.add(spec.head,(sway,-lean-.012,1.598+bob),self.look+.112*sin(a+.215))
        pitch=self.bow+.057*sin(a+.39)+(.09 if self.mode not in (2,4) else -.021)
        g.v[neck:]=[(x,y-(z-1.566-bob)*pitch,z+(y+lean)*pitch) for x,y,z in g.v[neck:]]
        for sg in (-1,1):
            origin=V((sway+sg*.18*spec.wide,-lean,1.364+bob))
            el,wrist,wave,cover=arm_pose(n,self.mode,sg,a,up,origin,lean,sway)
            def sleeve(i,j):return spec.trim if j==3 and n%3!=1 else robe
            tube(g,origin,el,[(-.07,.072,.077),(.148,.089,.092),(.396,.081,.082),(.743,.079,.078),(.809,.081,.08),(.926,.076,.079)],sleeve)
            g.ball(*origin,.086,.092,.084,robe,7,4)
            g.ball(*el,.053,.055,.057,skin,7,4)
            tube(g,el,wrist,[(0,.049,.054),(.236,.057,.058),(.686,.043,.042),(.932,.031,.027),(1,.03,.028)],skin)
            if n%7==3:tube(g,el,wrist,[(.767,.045,.045),(.817,.045,.045)],'Bronze',7)
            hands(g,sg,el,wrist,wave,not wave and self.mode==1,skin,cover)
        # Rotation starts gradually above the waist, leaving both feet
        # undisturbed. Shoulder carriage varies even in the resting poses.
        xyz=np.asarray(g.v[start:],dtype='d')
        t=np.clip((xyz[:,2]-.958)/.314,0.,1.)
        tilt=self.tilt+.016*cos(a-.26)
        turn=t*(self.twist+.032*sin(a+n))
        cs=np.cos(turn);sn=np.sin(turn)
        x=xyz[:,0]-sway
        y=xyz[:,1]+lean
        xyz[:,0]=x*cs-y*sn+sway+tilt*t*(xyz[:,2]-.963)
        xyz[:,1]=x*sn+y*cs-lean
        xyz[:,2]-=t*tilt*x
        g.v[start:]=xyz.tolist()
        if not up:g.transform(start,(0,0,-.791))
        else:g.transform(start,(0,0,-.012))
        g.transform(0,sc=(.894,1.,self.height))
        return g

def prototype(bank,num,up,upper):
    spec=Citizen(num,up,upper)
    count=12 if spec.mode in (1,3,4,5) else 7
    first=spec.pose(0.)
    name='%03d • Cavea • '%(104+num)+('Standing' if up else 'Seated')
    body=first.mesh(name)
    assert not body.validate(verbose=False)
    actor=bpy.data.objects.new(name,body)
    bank.objects.link(actor)
    actor['Movement']=('Listening','Applause','Shading eyes','Waving','Cheering','Talking')[spec.mode]
    actor['Standing']=up
    actor['Cycle']=spec.period
    actor['Clothing']=spec.spec.robe
    actor['Headwear']=spec.spec.sty
    actor.shape_key_add(name='Rest',from_mix=False)
    for i in range(1,count):
        form=spec.pose(i/count)
        assert form.f==first.f and form.m==first.m
        xyz=np.asarray(form.v,dtype='f')
        assert np.isfinite(xyz).all() and xyz[:,2].max()<2.157
        assert xyz[:,2].min()>(-.03 if up else -.489)
        key=actor.shape_key_add(name='Beat %02d'%i,from_mix=False)
        key.data.foreach_set('co',xyz.ravel())
        for shift in (-1,0,1,count-1):
            key.value=1. if shift==0 else 0.
            key.keyframe_insert('value',frame=spec.start-spec.period+spec.period*(i+shift)/count)
    anim=body.shape_keys.animation_data
    curves=anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
    for f in curves:
        for pt in f.keyframe_points:pt.interpolation='LINEAR'
        f.modifiers.new('CYCLES')
    return actor

def screen_size(coords,standing):
    from flight import solve
    # Nominal height at 4K. Account for the height difference between a
    # seated visitor and one standing to cheer. The choice is fixed for
    # every shot so a person cannot change appearance as the camera moves.
    seats=coords.copy()
    seats[:,2]+=np.where(standing,.891,.451)
    priority=np.zeros(len(seats))
    keyframes=list(range(262,440,8))+list(range(521,641,7))+list(range(641,883,12))
    for f in keyframes+[440,640,760,880]:
        eye,rot,mm,*_=solve(f)
        points=(seats-np.asarray(eye))@np.asarray(rot.to_matrix())
        distance=-points[:,2]
        visible=(distance>.333)&(np.abs(points[:,0])<18*distance/mm+1.)&(np.abs(points[:,1])<10.125*distance/mm+1.11)
        film=3840.*mm/36
        height=film*np.where(standing,1.701,1.053)/np.maximum(.331,distance)
        priority=np.maximum(priority,np.where(visible,height,0.))
    return priority

def neighbour_index(coords):
    from mathutils.kdtree import KDTree
    tree=KDTree(len(coords))
    for i,point in enumerate(coords):tree.insert(point,i)
    tree.balance()
    return tree

def fit_shoulders(coords,turn,size,tree,measure=False):
    # Horizontal section of the upper chest. This is a conservative spacing
    # test at the shoulders. Sleeves may touch and waving hands cross in depth.
    total=0;worst=100.
    delta=np.zeros(len(coords))
    for i,p in enumerate(coords):
        for _,k,d in tree.find_range(p,.78):
            if k<=i or abs(p[2]-coords[k,2])>.002:continue
            total+=1
            azimuth=atan2(float(coords[k,1]-p[1]),float(coords[k,0]-p[0]))
            def extent(idx):
                a=turn[idx,2]-azimuth
                return math.hypot(.26*size[idx,0]*cos(a),.156*size[idx,1]*sin(a))
            a=extent(i);b=extent(k)
            gap=d-(a+b)
            worst=min(worst,gap)
            if gap<.005:
                # The narrow part of an ellipse increases more slowly. Reserve
                # a small margin to compensate for the angle of the torso.
                drop=(.006-gap)*.535
                delta[i]=max(delta[i],drop/a)
                delta[k]=max(delta[k],drop/b)
    if measure:return int(total),float(worst)
    size[:,0]*=np.clip(1.-delta,.81,1.)
    return int(np.count_nonzero(delta))

def fit_row(obj,tree,coords):
    me=obj.data
    turn=np.empty_like(coords)
    size=np.empty_like(coords)
    me.attributes['turn'].data.foreach_get('vector',turn.ravel())
    me.attributes['size'].data.foreach_get('vector',size.ravel())
    original=size.copy()
    for _ in range(3):
        changes=fit_shoulders(coords,turn,size,tree)
        if changes==0:break
    assert (size[:,0]/original[:,0]).min()>.70
    pairs,gap=fit_shoulders(coords,turn,size,tree,True)
    assert gap>.0001,(obj.name,gap)
    me.attributes['size'].data.foreach_set('vector',size.ravel())
    me.update()
    log('Shoulder survey',obj.name,pairs,round(gap,5),int((size[:,0]!=original[:,0]).sum()),'adjusted')

def group_score(candidate,near,style):
    # Avoid repeated silhouettes in adjacent rows and repeated cheering loops
    # in the nearest clusters. A large group can still share uniform togas.
    motion,hair,dye=style[candidate]
    total=0.
    for d,ident in near:
        if ident==candidate:
            total+=max(0.,3.72-d)*11
        elif d<1.6:
            m,h,r=style[ident]
            total+=max(0.,1.6-d)*((2.3 if hair>0 and hair==h else 0)+
                (1.51 if motion!='Listening' and motion==m else 0)+(.53 if dye==r else 0))
    return total

def settle_distant_arms(old):
    # The long-shot figures use one positive and one negative shape. Limit
    # the lateral extension of open hands at both ends of that interval.
    for ob in old.objects:
        me=ob.data
        keys=me.shape_keys.key_blocks
        assert len(keys)==2
        a=np.empty((len(me.vertices),3),'f');b=np.empty_like(a)
        keys[0].data.foreach_get('co',a.ravel());keys[1].data.foreach_get('co',b.ravel())
        def settle(points):
            x=points[:,0]
            m=np.abs(x)
            points[:,0]=np.sign(x)*(np.minimum(m,.218)+.099*np.tanh(np.maximum(0.,m-.218)/.116))
            return points
        low=settle(2*a-b)
        high=settle(b)
        centre=(low+high)*.5
        me.vertices.foreach_set('co',centre.ravel())
        keys[0].data.foreach_set('co',centre.ravel())
        keys[1].data.foreach_set('co',high.ravel())
        me.update()

def reserve_seats():
    if not materials:materials.update({m.name:m for m in bpy.data.materials})
    assert TRIBUNE not in bpy.data.collections
    old=bpy.data.collections['Actors • cavea']
    guests=bpy.data.collections.new(TRIBUNE)
    assert len(old.objects)==104
    settle_distant_arms(old)
    for o in sorted(old.objects,key=lambda o:o.name):
        assert o.name[:3]==str(len(guests.objects)).zfill(3)
        guests.objects.link(o)
    for i,count in enumerate(RANGES):
        for j in range(count):
            prototype(guests,sum(RANGES[:i])+j,i%2==1,i>1)
        log('Cavea costume series',i+1,len(guests.objects)-104,'models')
    style={i:(o['Movement'],o['Headwear'],o['Clothing']) for i,o in enumerate(guests.objects) if i>=104}
    area=[];priority=[]
    for o in sorted([a for a in bpy.data.objects if a.name.startswith('Seating level ')],key=lambda o:o.name):
        me=o.data
        coords=np.empty((len(me.vertices),3),'f')
        me.vertices.foreach_get('co',coords.ravel())
        ids=np.empty(len(coords),'i')
        me.attributes['actor'].data.foreach_get('value',ids)
        cats=np.searchsorted([28,46,82],ids,side='right')
        score=screen_size(coords,(cats%2)==1)
        priority.extend(score)
        area.append((o,ids,cats,score,coords))
    assert len(priority)==26947
    # Use finer figures where individual gestures are readable at normal
    # projection. Keep the distant tiers light in the working file.
    threshold=float(max(49.,np.partition(priority,-6510)[-6510]))
    rng=random.Random(8221)
    total=0;motions={}
    for o,ids,cats,score,coords in area:
        tree=neighbour_index(coords)
        fit_row(o,tree,coords)
        marked=0
        for i,k in enumerate(cats):
            if score[i]<threshold:continue
            base=104+sum(RANGES[:k])
            pool=rng.sample(range(base,base+RANGES[k]),11)
            near=[(d,int(ids[j])) for _,j,d in tree.find_range(coords[i],3.72) if j<i and ids[j]>=104]
            idx=min(pool,key=lambda i:group_score(i,near,style))
            ids[i]=idx
            marked+=1
            label=guests.objects[idx]['Movement']
            motions[label]=motions.get(label,0)+1
        replace_bank(o,guests,ids)
        total+=marked
        log(o.name,'near spectators',marked)
    assert 1800<=total<6520 and len(motions)==6
    s['Near spectators']=total
    s['Cavea wardrobe']=sum(RANGES)
    s['Attendance']='26,947 fixed positions. '+str(total)+' seats have the more detailed articulated hands, clothes and gestures.'
    s.frame_set(s.frame_current)
    bpy.context.view_layer.update()
    log('Seats',total,'threshold',round(threshold,2),'pixels. Gestures',motions)
