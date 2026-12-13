"""One sand impression per planted sandal. Activated by the marcher's individual stride."""
from musicians import *
from pigments import node,setv,rgbmix

def traces():
    # The parade moves along negative X. At mid-stance the sandal is directly under
    # its hip and the root is advancing as fast as the leg moves backward.
    impressions=[]
    actors=[o for o in bpy.data.collections[PARADE].objects if o.name.startswith('Pompa •')]
    assert len(actors)==40
    for actor in actors:
        skin=next(m.name for m in actor.data.materials if m.name.startswith('Skin'))
        delay=.634*sin(.76+int(skin[-1])*2.52)
        width=actor.scale.x
        for sign in (-1,1):
            for f in range(-547,1002,PERIOD):
                start=f+delay+(PERIOD*.5 if sign>0 else 0)
                contact=start+PERIOD*.25
                center=21.5-(contact-1)/25*SPEED+actor.location.x
                x=center-.062*width;y=actor.location.y-sign*.107*width
                if x>40.7 or contact>1001:continue
                if (x/41.35)**2+(y/24.4)**2>.992:continue
                impressions.append((contact,x,y,sign,width))
    return sorted(impressions)

def compact(m,scale,name):
    mat=m.copy()
    mat.name=name
    materials[name]=mat
    t=mat.node_tree
    bs=t.nodes['Principled BSDF']
    base=bs.inputs['Base Color']
    current=base.links[0].from_socket
    new_color=rgbmix(t,'MULTIPLY',current,(*scale,1),1,76,571)
    setv(t,base,new_color)
    mat.cycles.emission_sampling='NONE'
    return name

def footprints():
    rng=np.random.default_rng(59134)
    marks=traces()
    m=len(marks)
    strip=compact(materials['Arena'],(.827,.807,.762),'Sand • compacted heel')
    toe=compact(materials['Arena'],(.729,.674,.588),'Sand • planted toe')
    def column(a):return np.array(a,dtype='f')[:,None]
    contact,x,y,sg,width=[column(v) for v in zip(*marks)]
    outline=np.array([(-.157,-.021),(-.142,-.047),(-.082,-.068),(-.031,-.066),(.033,-.047),(.083,-.057),(.131,-.043),(.148,-.021),(.145,.027),(.113,.051),(.046,.05),(-.019,.063),(-.096,.069),(-.149,.041)],dtype='f')
    n=len(outline)
    jitter=rng.uniform(.917,1.098,(m,n)).astype('f')
    a=sg*(-.053+rng.uniform(-.041,.051,(m,1))).astype('f')
    u=outline[None,:,0]*width*jitter
    v=outline[None,:,1]*width*jitter
    dx=u*np.cos(a)-v*np.sin(a);dy=u*np.sin(a)+v*np.cos(a)
    dz=rng.uniform(.00033,.0016,(m,1)).astype('f')
    rough=rng.uniform(.0018,.0058,(m,n)).astype('f')
    levels=[]
    for r,h in [(1.135,.01027),(.981,.0108+rough),(.744,.01059)]:
        levels.append(np.stack((x+r*dx,y+r*dy,np.zeros_like(dx)+dz+h),axis=2))
    xyz=np.stack(levels,axis=1).reshape(-1,3)
    vtx=np.arange(len(xyz),dtype=np.int32).reshape(m,3,n)
    outer=vtx[:,:2,:];nextcol=np.roll(outer,-1,axis=2)
    bands=np.stack((outer,nextcol,nextcol+n,outer+n),axis=-1).reshape(-1,4)
    indices=np.concatenate((bands.ravel(),vtx[:,2,:].ravel()))
    starts=np.concatenate((np.arange(len(bands),dtype=np.int32)*4,len(bands)*4+np.arange(m,dtype=np.int32)*n))
    mesh=bpy.data.meshes.new('Passage over the sand • planted steps')
    mesh.vertices.add(len(xyz));mesh.vertices.foreach_set('co',xyz.ravel())
    mesh.loops.add(len(indices));mesh.loops.foreach_set('vertex_index',indices)
    mesh.polygons.add(len(starts));mesh.polygons.foreach_set('loop_start',starts)
    for name in ['Arena',strip,toe]:mesh.materials.append(materials[name])
    facets=np.zeros_like(outer);facets[:,1,:]=1
    sole=rng.choice([1,1,1,2],size=m).astype(np.int32)
    mesh.polygons.foreach_set('material_index',np.concatenate((facets.ravel(),sole)))
    mesh.update(calc_edges=True)
    assert not mesh.validate(verbose=False)
    attr=mesh.attributes.new('Contact time','FLOAT','FACE')
    attr.data.foreach_set('value',np.concatenate([np.repeat(contact,2*n),contact.ravel()]))
    obj=instance(mesh,'Sandal prints • individual contact times',PARADE)
    obj['Impressions']=m
    obj['Contact times']='The life of each print begins halfway through the corresponding foot plant.'
    obj.visible_shadow=False
    # Keep the impressions stationary in world space after contact. Future prints are
    # omitted from the evaluated mesh, rather than animated forward with the walkers.
    mod=obj.modifiers.new(name='Lay down each track once',type='NODES')
    t=bpy.data.node_groups.new('Sandal contact • timeline','GeometryNodeTree')
    mod.node_group=t
    t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    src=inset(t,'NodeGroupInput',(-511,313));out=inset(t,'NodeGroupOutput',(515,316))
    stamp=inset(t,'GeometryNodeInputNamedAttribute',(-567,-9))
    stamp.data_type='FLOAT';stamp.inputs['Name'].default_value='Contact time'
    clock=inset(t,'GeometryNodeInputSceneTime',(-533,-247))
    test=inset(t,'FunctionNodeCompare',(-210,41))
    test.data_type='FLOAT';test.operation='GREATER_THAN'
    drop=inset(t,'GeometryNodeDeleteGeometry',(163,174));drop.domain='FACE';drop.mode='ALL'
    t.links.new(stamp.outputs['Attribute'],test.inputs[0])
    t.links.new(clock.outputs['Frame'],test.inputs[1])
    t.links.new(test.outputs[0],drop.inputs['Selection'])
    t.links.new(src.outputs[0],drop.inputs['Geometry']);t.links.new(drop.outputs[0],out.inputs[0])
    # Small-scale floor detail is enabled for the second half of the film.
    for f,disabled in ((1,True),(441,False),(881,True)):
        obj.hide_render=disabled
        obj.keyframe_insert('hide_render',frame=f)
    log('Prepared',m,'foot contact impressions')
    return obj,marks
