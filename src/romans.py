"""Hand-shaped 3D crowd prototypes, posing, swaying and gesturing."""
from cavea import *
CROWD='10   Spectators'
STREET='11   Forum crowd'
def crowd_keys(obj,offsets,period,phase=0,name='Breathe'):
    # One period is sampled directly, with bezier interpolation between poses
    base=obj.shape_key_add(name='Rest',from_mix=False)
    buf=np.array([v.co[:] for v in obj.data.vertices],np.float32)
    for k,motion in enumerate(offsets):
        key=obj.shape_key_add(name=name+' '+str(k+1),from_mix=False)
        key.slider_min=-1;key.slider_max=1
        key.data.foreach_set('co',(buf+np.asarray(motion,dtype='f')).astype('f').ravel())
        angle=phase+k*pi/2
        for j in range(-1,int(1001/period*4)+3):
            key.value=sin(j*pi/2+angle)
            key.keyframe_insert(data_path='value',frame=1+j*period/4)
    obj.data.shape_keys.name=obj.name+' | Motion'
def person(standing,upper,anim,walking=False,marble=False):
    g=G();idx=[];works=[]
    skin='Skin'+str(choice([0,0,1,1,2,2,3,4,5]))
    hair='Hair'+str(choice([0,0,1,1,2,3,3,4,5]))
    robe='Stola'+str(choice([0,0,2,2,3,4,5,6,7,8,9,10,11,12,13,14,15] if upper else [0,0,0,1,2,7,7,8,12,12,13,13,13,13]))
    trim='Stola'+str(choice([3,5,8,9,11,14,15] if not upper else [0,1,3,7,12,13]))
    if marble:skin=robe=trim=hair='Marble'
    pose=R()
    width=U(.921,1.083);armraised=pose>.775 and not walking; h=.842 if standing else .011
    lean=U(-.042,.125) if not standing else .028
    leanSide=U(-.054,.054)
    # Torso, wide-sleeved tunic
    rows=[]
    for z,rx,ry in [(-.033,.194,.146),(.18,.167,.126),(.448,.207,.142),(.536,.231,.139),(.592,.148,.108)]:
        rows.append([(rx*width*cos(t)+leanSide*z/.6,ry*sin(t)-lean*z/.64,h+z) for t in (tau*i/8+pi/8 for i in range(8))])
    g.patch(rows,robe,True,True,True)
    cx=leanSide;cy=-lean
    g.cyl(cx,cy,h+.535,.074,.152,skin,6,.067)
    # Head, brow, hair and top knot
    mark=len(g.v);d=h+.752
    turn=U(-.58,.58)
    g.lathe(0,0,0,[(-.122,.05),(-.052,.098),(.067,.098),(.113,.071)],skin,8,True)
    g.poly([(-.027,-.084,-.027),(0,-.139,-.043),(.022,-.084,-.027),(.003,-.097,.031)],skin)
    if R()<.965:
        g.lathe(0,0,0,[(.033,.106),(.091,.103),(.139,.061)],hair,8,True)
        g.patch([[((.107 if j else .091)*cos(a),.109*sin(a),-.063+j*.113) for a in (pi*i/5 for i in range(6))] for j in range(2)],hair,sm=True)
    if R()<.31:
        g.ball(0,.085,.081,.079,.077,.083,hair,6,3)
    if R()<.27:
        g.patch([[(r*cos(a),r*sin(a),z) for a in np.linspace(pi,2*pi,6)] for z,r in [(-.141,.053),(-.067,.109)]],hair)
    g.transform(mark,(cx,cy,d),turn,(1,1.035,1.035))
    # Cloak from one shoulder across the chest
    sign=choice([-1,1])
    if R()<.84:
        path=[(cx+sign*.161,cy+.052,h+.549),(cx+sign*.16,cy-.067,h+.551),(cx+sign*.087,cy-.146,h+.415),(-sign*.126,-.118-lean*.47,h+.166),(-sign*.159,-.075,h+.015)]
        g.patch([[(x+dx,y-.016,z+dx*.17) for dx in [-.043,.044]] for x,y,z in path],trim)
    if standing:
        g.lathe(0,0,h,[(-.492,.233),(-.29,.223),(.059,.186)],robe,8,True)
        g.cyl(0,0,h+.071,.19,.038,trim,8)
    else:
        g.beam((0,-.011,.033),(0,-.299,.021),.174,robe,8,.161)
    for a in [-1,1]:
        k=len(g.v)
        if standing:
            foot=V((a*.114,-.065+a*.047,.061))
            knee=V((a*.115,-.037,.395))
        else:
            foot=V((a*.108,-.434,-.411))
            knee=V((a*.102,-.326,.054))
        g.beam(foot,knee,.043,skin,5,.075)
        g.beam(foot+Y*.05-Z*.01,foot-Y*.145-Z*.012,.054,'Umber',6,.05)
        if not standing:g.beam(knee,knee-Z*.177,.104,robe,6,.088)
        if walking:works.append((k,len(g.v),a,'leg'))
        shoulder=V((cx+a*.196,cy,h+.487))
        angle=R()
        if armraised and (angle<.52 or a==1):
            elbow=shoulder+V((a*U(.08,.188),-.142,U(.146,.236)))
            hand=elbow+V((a*U(-.171,.147),-.084,U(.225,.318)))
            mode='high'
        elif not walking and pose>.42:
            elbow=shoulder+V((a*.056,-.125,-.205))
            hand=elbow+V((-a*.187,-.157,.151))
            mode='clap'
        elif standing:
            elbow=shoulder+V((a*.033,-.027,-.248))
            hand=elbow+V((-a*.029,-.059,-.257))
            mode='walk' if walking else 'low'
        else:
            elbow=shoulder+V((a*.017,-.067,-.251))
            hand=V((a*.113,-.335,h+.143))
            mode='low'
        k=len(g.v)
        g.beam(shoulder,elbow,.092,robe,6,.081)
        g.beam(elbow,hand,.053,skin,6,.034)
        end=hand+(hand-elbow).normalized()*.089
        g.beam(hand,end,.048,skin,5,.032)
        if anim:works.append((k,len(g.v),a,mode))
    arr=np.array(g.v,dtype='f')
    dz=np.zeros_like(arr)
    if anim:
        for k,t,a,mode in works:
            w=np.linspace(0,1,t-k,dtype='f')
            if mode=='high':
                dz[k:t,0]=a*w*U(.093,.248)
                dz[k:t,1]=w*U(.071,.19)
                dz[k:t,2]=w*U(-.124,.124)
            if mode=='clap':
                dz[k:t,0]=a*w*.072;dz[k:t,2]=w*.035
            if mode=='walk':dz[k:t,1]=a*w*.176
            if mode=='leg':dz[k:t,1]=-a*(1-np.minimum(1,arr[k:t,2]/.446))*.24
        amount=np.clip((arr[:,2]-h+.032)/.71,0,1)
        dz[:,0]+=.021*amount;dz[:,1]-=amount*U(.021,.071);dz[:,2]+=amount*U(.017,.046)
    return g,dz,armraised
def inset(t,kind,xy):
    q=t.nodes.new(kind);q.location=xy;return q
def scatter(name,cat,bank,points):
    g=bpy.data.meshes.new(name)
    g.from_pydata([q[0] for q in points],[],[])
    for i,(tag,ty,key,dt) in enumerate([('turn','FLOAT_VECTOR','vector',np.float32),('size','FLOAT_VECTOR','vector',np.float32),('actor','INT','value',np.int32)]):
        a=g.attributes.new(tag,ty,'POINT')
        a.data.foreach_set(key,np.array([q[i+1] for q in points],dtype=dt).ravel())
    g.update()
    ob=instance(g,name,cat)
    m=ob.modifiers.new(name='Instanced wardrobe and motion',type='NODES')
    t=bpy.data.node_groups.new(name,'GeometryNodeTree');m.node_group=t
    t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    src=inset(t,'NodeGroupInput',(-486,376));out=inset(t,'NodeGroupOutput',(491,320))
    q=inset(t,'GeometryNodeCollectionInfo',(-482,145));q.inputs['Collection'].default_value=bank
    q.inputs['Separate Children'].default_value=True;q.inputs['Reset Children'].default_value=True
    inst=inset(t,'GeometryNodeInstanceOnPoints',(175,306))
    inst.inputs['Pick Instance'].default_value=True
    t.links.new(src.outputs[0],inst.inputs['Points'])
    t.links.new(q.outputs['Instances'],inst.inputs['Instance'])
    for j,(tag,key,ty) in enumerate([('turn','Rotation','FLOAT_VECTOR'),('size','Scale','FLOAT_VECTOR'),('actor','Instance Index','INT')]):
        a=inset(t,'GeometryNodeInputNamedAttribute',(-217,-164+j*154));a.data_type=ty;a.inputs['Name'].default_value=tag
        t.links.new(a.outputs['Attribute'],inst.inputs[key])
    t.links.new(inst.outputs[0],out.inputs[0])
    return ob
def bank(name,counts,walk=False):
    col=bpy.data.collections.new(name)
    for k,n in enumerate(counts):
        for i in range(n):
            g,move,raised=person(k%2==1 or walk,k>=2 or walk,True,walk)
            label='%03d • Roman'%(len(col.objects))
            obj=bpy.data.objects.new(label,g.mesh(label));col.objects.link(obj)
            period=U(22,33) if walk else U(21,61) if raised else U(38,128)
            crowd_keys(obj,[move],period,R()*tau)
    return col
def crowd():
    random.seed(992)
    log('Preparing spectators')
    col=bank('Actors • cavea',[28,18,36,22])
    count=0
    for tier,(r,z,w,h,rows,n) in enumerate(tiers):
        pts=[]
        sectors=sectorlist(r+w*rows*.5,n)
        pitch=[.717,.567,.512,.514,.489][tier]
        for j in range(n):
            lo,hi=sectors[j:j+2]
            for i in range(rows):
                d=r+i*w+w*.308
                l=(bowl(hi,d)-bowl(lo,d)).length
                seats=round((l-1.42)/pitch)
                for k in range(seats):
                    if R() < [.107,.066,.049,.043,.066][tier]:continue
                    a=mix(lo,hi,(.71+(l-1.42)*(k+.5)/seats+U(-.043,.043))/l)
                    if tier==0 and abs(cos(a))<.173:continue
                    if tier==2 and i>7 and abs(a-pi)<(.025+.017*(i-7)):continue
                    if tier==1 and cos(a)**2<.016 and sin(a)>0 and i<4:continue
                    if tier==0 and abs(sin(a))<.166:continue
                    if tier==4 and i>=8 and min(abs(sin(a)),abs(cos(a)))<.02:continue
                    standing=R()<( .107 if tier<2 else .181)+.083*sin(a*8+i*.3)
                    pos,yaw=inpose(a,d+U(-.047,.048),z+(i+1)*h+.016)
                    sc=U(.887,1.091)
                    v=U(.842,.99)*sc
                    id=I(28,45) if standing else I(0,27)
                    if tier>=2 and R()<.838:id=I(82,103) if standing else I(46,81)
                    pts.append((pos,(0,0,yaw+U(-.268,.268)),(v,v,sc),id))
        scatter('Seating level '+roman(tier+1)+'   •   '+str(len(pts))+' spectators',CROWD,col,pts)
        count+=len(pts)
    s['Spectators']=count
    log(count,'spectators')
