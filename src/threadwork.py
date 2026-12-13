"""Link the close-up banner to geometry for threaded leaves and raised inscription."""
from needle import design,cables,map_points
from velarium import *
def floats(block):
    coord=np.empty((len(block),3),dtype=np.float32)
    block.foreach_get('co',coord.ravel())
    return coord

def tailored_banner():
    # The small hanging across the near face of the north box. The film uses a
    # 63.347 mm close-up of this piece from frame 441 through frame 520.
    banners=[o for o in bpy.data.objects if o.name.startswith('Imperial gonfalon') and o.type=='MESH']
    source=min(banners,key=lambda o:(o.location-V((3.13,22.591,7.246))).length)
    assert (source.location-V((3.13,22.591,7.246))).length<.11
    fabric=source.data
    assert len(fabric.vertices)==85*127 and len(fabric.polygons)==84*126
    assert len(fabric.shape_keys.key_blocks)==3
    field=bpy.data.images['Insigne']
    w,h=field.size[:]
    rgba=np.empty((h,w,field.channels),dtype='f')
    field.pixels.foreach_get(rgba.ravel())
    red=rgba[::-1,:,0].copy()
    del rgba
    paths=design(red)
    del red
    dots,faces,slots=cables(paths)
    names=list(dict.fromkeys(slots))
    mat_id=np.array([names.index(x) for x in slots],dtype=np.int32)
    del slots
    fabric.calc_loop_triangles()
    diagonals=np.zeros(len(fabric.polygons),dtype=bool)
    # A triangle that contains both opposite corners identifies the chosen diagonal.
    for tri in fabric.loop_triangles:
        a,b,c=tri.vertices
        if max(a,b,c)-min(a,b,c)==86:diagonals[tri.polygon_index]=True
    base=floats(fabric.shape_keys.key_blocks[0].data)
    verts=map_points(dots,base,diagonals)
    assert np.isfinite(verts).all()
    mesh=bpy.data.meshes.new('Silk • raised embroidery')
    mesh.vertices.add(len(verts));mesh.vertices.foreach_set('co',verts.ravel())
    mesh.loops.add(faces.size);mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces));mesh.polygons.foreach_set('loop_start',np.arange(len(faces),dtype=np.int32)*4)
    for name in names:mesh.materials.append(bpy.data.materials[name])
    mesh.polygons.foreach_set('material_index',mat_id)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    mesh.update(calc_edges=True)
    assert not mesh.validate(verbose=False)
    raised=instance(mesh,'Couching and satin stitches',FLAGS)
    raised.parent=source
    raised['Embroidery paths']=len(paths)
    raised['Technique']='A swept thread section follows the animated triangulated silk surface.'
    raised['Subject']='North side • SPQR'
    # Match the time, interpolation and phase of the two cloth keys by sharing the action.
    for j,key in enumerate(fabric.shape_keys.key_blocks):
        kb=raised.shape_key_add(name=key.name,from_mix=False)
        if j==0:continue
        pos=map_points(dots,floats(key.data),diagonals)
        kb.slider_min=-1.;kb.slider_max=1.
        kb.data.foreach_set('co',pos.ravel())
    shape=mesh.shape_keys
    shape.name='Couching | Wind'
    live=fabric.shape_keys.animation_data
    own=shape.animation_data_create()
    own.action=live.action
    if hasattr(live,'action_slot') and live.action_slot:own.action_slot=live.action_slot
    assert len(shape.key_blocks)==len(fabric.shape_keys.key_blocks)
    log('Raised edge trims, leaves and lettering',len(paths),'paths,',len(mesh.vertices),'vertices on',source.name)
    return raised
