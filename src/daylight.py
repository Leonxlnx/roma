from pigments import *
def ramp(t,fac,items,x,y):
    r=node(t,'ShaderNodeValToRGB',x,y)
    r.color_ramp.interpolation='EASE'
    for j,(k,c) in enumerate(items):
        e=r.color_ramp.elements[j] if j<2 else r.color_ramp.elements.new(k)
        e.position=k;e.color=color(c)
    setv(t,r.inputs[0],fac)
    return r.outputs[0]
def sunpos(a,e):
    return V((cos(a)*cos(e),sin(a)*cos(e),sin(e)))
def sun():
    world=bpy.data.worlds.new('Latium  •  gold and azure')
    s.world=world;world.use_nodes=True;t=world.node_tree
    bg=t.nodes['Background'];bg.location=(1380,0)
    t.nodes['World Output'].location=(1640,0)
    tc=node(t,'ShaderNodeTexCoord',-1500,240)
    dr=node(t,'ShaderNodeVectorMath',-1440,64);dr.operation='SCALE'
    setv(t,dr.inputs[0],tc.outputs['Normal']);dr.inputs['Scale'].default_value=-1
    split=node(t,'ShaderNodeSeparateXYZ',-1290,246)
    setv(t,split.inputs[0],dr.outputs[0])
    base=ramp(t,split.outputs[2],[(.0,(1.39,1.71,2.04)),(.057,(.579,1.131,2.053)),(.142,(.232,.677,1.446)),(.55,(.107,.351,.802)),(.94,(.072,.219,.572))],-840,430)
    # Sky projected onto two high layers. No environment images.
    vec=node(t,'ShaderNodeVectorMath',-1100,-90);vec.operation='SCALE'
    setv(t,vec.inputs[0],dr.outputs[0])
    a=calc(t,'ADD',calc(t,'MAXIMUM',split.outputs[2],.0,-1686,-255),.068,-1470,-255)
    a=calc(t,'DIVIDE',1,a,-1280,-218);setv(t,vec.inputs['Scale'],a)
    n=node(t,'ShaderNodeTexNoise',-815,-42);setv(t,n.inputs['Vector'],vec.outputs[0])
    n.inputs['Scale'].default_value=.903;n.inputs['Roughness'].default_value=.618;n.inputs['Detail'].default_value=8;n.inputs['Distortion'].default_value=.464
    r=ramp(t,n.outputs[0],[(.452,(0,0,0)),(.537,(.184,.184,.184)),(.713,(.758,.758,.758))],-526,-10)
    r=calc(t,'MULTIPLY',r,calc(t,'MINIMUM',1,calc(t,'MULTIPLY',split.outputs[2],8,-781,673),-593,689),-181,408)
    cloudy=rgbmix(t,'MIX',base,(2.63,2.384,2.224,1),r,84,387)
    # A loose second layer of cumulus develops above the mountain ridges.
    cloud_vec=node(t,'ShaderNodeVectorMath',-911,1218,'Low cloud scale')
    cloud_vec.operation='MULTIPLY'
    setv(t,cloud_vec.inputs[0],dr.outputs[0])
    cloud_vec.inputs[1].default_value=(5.2,5.2,13.4)
    cum=node(t,'ShaderNodeTexNoise',-666,1349,'Roman sky')
    setv(t,cum.inputs['Vector'],cloud_vec.outputs[0])
    cum.inputs['Scale'].default_value=1.07
    cum.inputs['Roughness'].default_value=.624
    cum.inputs['Detail'].default_value=8.5
    cum.inputs['Distortion'].default_value=.352
    q=calc(t,'ADD',cum.outputs[0],calc(t,'MULTIPLY',n.outputs[0],.166,-605,947),-378,1241)
    strength=ramp(t,q,[(.552,(0,0,0)),(.626,(.114,)*3),(.689,(.786,)*3),(.784,(.961,)*3)],-173,1245)
    body=ramp(t,q,[(.55,(1.338,1.665,1.97)),(.633,(3.61,3.015,2.221)),(.68,(2.577,2.188,1.974)),(.737,(1.222,1.288,1.449)),(.885,(.901,1.074,1.408))],-123,963)
    wisps=cloudy
    cloudy=rgbmix(t,'MIX',cloudy,body,strength,233,989)
    from skylight import light
    cloudy=light(t,split,wisps,cloudy)
    v=node(t,'ShaderNodeVectorMath',-1050,-562,'Solar vector');v.operation='DOT_PRODUCT'
    setv(t,v.inputs[0],dr.outputs[0])
    q=calc(t,'MAXIMUM',v.outputs[1],0,-832,-519)
    halo=calc(t,'POWER',q,9,-622,-420)
    ring=calc(t,'POWER',q,187,-623,-615)
    sun=calc(t,'GREATER_THAN',q,.999946,-623,-833)
    glow=calc(t,'ADD',halo,calc(t,'MULTIPLY',ring,3,-395,-566),-164,-405)
    glow=calc(t,'ADD',glow,calc(t,'MULTIPLY',sun,60,-365,-823),82,-452)
    mult=node(t,'ShaderNodeVectorMath',348,-248);mult.operation='SCALE'
    mult.inputs[0].default_value=(2.76,1.634,.798);setv(t,mult.inputs['Scale'],glow)
    cam=rgbmix(t,'ADD',cloudy,mult.outputs[0],1,621,305)
    # Quiet sky for diffuse lighting, brighter atmosphere along sight lines
    ray=node(t,'ShaderNodeLightPath',605,-252)
    out=rgbmix(t,'MIX',(.294,.442,.681,1),cam,ray.outputs['Is Camera Ray'],1003,123)
    setv(t,bg.inputs[0],out)
    bg.inputs[1].default_value=1
    sun=bpy.data.lights.new('Sole','SUN');sun.energy=7.6;sun.angle=.019
    sun.color=(1,.792,.568)
    ob=instance(sun,'Sole','00   Lens and sun')
    lighting()
def lighting(az=-135,el=33,strength=7.6,dusk=0):
    atmosphere(az,el,dusk)
    v=sunpos(radians(az),radians(el))
    l=bpy.data.objects['Sole']
    l.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    l.data.energy=strength
    l.data.color=(1,.842-.268*dusk,.707-.382*dusk)
    w=s.world.node_tree
    w.nodes['Solar vector'].inputs[1].default_value=v
    w.nodes['Background'].inputs[1].default_value=1-.28*dusk
def setup():
    s.render.engine='CYCLES'
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=False
    s.cycles.max_bounces=2
    s.cycles.diffuse_bounces=2
    s.cycles.glossy_bounces=1
    s.cycles.transmission_bounces=2
    s.cycles.sample_clamp_indirect=4
    s.cycles.use_animated_seed=False
    s.cycles.use_light_tree=False
    s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.cycles.use_auto_tile=False
    s.render.use_persistent_data=True
    s.render.fps=25;s.frame_start=1;s.frame_end=1000
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=12
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.26
    s.eevee.taa_render_samples=16;s.eevee.use_fast_gi=True;s.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
    s.eevee.fast_gi_distance=5;s.eevee.fast_gi_ray_count=3
    s.eevee.shadow_pool_size='512'
    cam=bpy.data.cameras.new('Optics  •  36mm')
    s.camera=instance(cam,'Camera','00   Lens and sun')
    cam.clip_end=3200;cam.clip_start=.12;cam.lens=34
    cam.dof.aperture_blades=9
    sun()
def lookat(xyz,look,lens=34):
    s.camera.location=xyz
    s.camera.rotation_euler=(V(look)-V(xyz)).to_track_quat('-Z','Y').to_euler()
    s.camera.data.lens=lens
def shoot(label='test',w=896,samples=4,ee=False):
    s.render.engine='BLENDER_EEVEE' if ee else 'CYCLES'
    s.cycles.samples=s.eevee.taa_render_samples=samples
    s.render.resolution_x=w;s.render.resolution_y=int(w*9/16)
    s.render.filepath=str(ROOT/'work'/'samples'/(label+'.png'))
    log('View',label)
    bpy.ops.render.render(write_still=True)
    log('Done',label)

def aerial_perspective():
    # Optical depth evaluated per path for antialiased ropes and fluttering cloth.
    t=bpy.data.node_groups.new('Aerial perspective','ShaderNodeTree')
    t.interface.new_socket(name='Surface',in_out='INPUT',socket_type='NodeSocketShader')
    t.interface.new_socket(name='Surface',in_out='OUTPUT',socket_type='NodeSocketShader')
    src=node(t,'NodeGroupInput',-165,698);out=node(t,'NodeGroupOutput',885,418)
    cam=node(t,'ShaderNodeCameraData',-1400,307)
    path=node(t,'ShaderNodeLightPath',-250,26)
    d=cam.outputs['View Distance']
    q=calc(t,'SUBTRACT',d,175,-1170,161);q.node.name='Distance'
    q=calc(t,'MAXIMUM',q,0,-965,164)
    far=calc(t,'MULTIPLY',q,.00395,-773,165);far.node.name='Density'
    air=calc(t,'MULTIPLY',d,.000355,-850,435);air.node.name='Near'
    power=calc(t,'ADD',far,air,-546,376)
    # Cooler, translucent air above the dusty valley. The shoulder of a
    # nearby ridge stays darker than a summit several kilometres beyond it.
    point=node(t,'ShaderNodeNewGeometry',-1532,1274,'Height above street')
    split=node(t,'ShaderNodeSeparateXYZ',-1305,1244)
    setv(t,split.inputs[0],point.outputs['Position'])
    hill=calc(t,'SUBTRACT',split.outputs['Z'],67,-1052,1223)
    hill=calc(t,'MAXIMUM',hill,0,-855,1195)
    airh=calc(t,'MULTIPLY',hill,.01284,-646,1229)
    airh=calc(t,'ADD',airh,1.,-443,1205)
    airh=calc(t,'DIVIDE',.631,airh,-234,1215)
    airh=calc(t,'ADD',.369,airh,-65,1136)
    power=calc(t,'MULTIPLY',power,airh,-386,731)
    tr=calc(t,'POWER',.367879441,power,-290,395)
    fraction=calc(t,'SUBTRACT',1,tr,-101,396)
    weight=calc(t,'MULTIPLY',fraction,path.outputs['Is Camera Ray'],149,457)
    geom=node(t,'ShaderNodeNewGeometry',-961,-123)
    dt=node(t,'ShaderNodeVectorMath',-718,-334,'Incidence');dt.operation='DOT_PRODUCT'
    setv(t,dt.inputs[0],geom.outputs['Incoming'])
    cc=calc(t,'MAXIMUM',dt.outputs[1],0,-510,-302)
    gl=calc(t,'POWER',cc,6.1,-293,-366)
    aircolor=rgbmix(t,'MIX',(.702,.786,.888,1),(2.4,1.63,.88,1),gl,57,-275);aircolor.node.name='Atmosphere'
    em=node(t,'ShaderNodeEmission',298,66);setv(t,em.inputs[0],aircolor)
    blend=node(t,'ShaderNodeMixShader',616,418)
    setv(t,blend.inputs[0],weight);setv(t,blend.inputs[1],src.outputs[0]);setv(t,blend.inputs[2],em.outputs[0])
    setv(t,out.inputs[0],blend.outputs[0])
    for m in materials.values():
        u=m.node_tree
        last=u.nodes['Material Output']
        orig=last.inputs[0].links[0].from_socket
        group=node(u,'ShaderNodeGroup',936,168);group.node_tree=t
        last.location=(1201,179)
        setv(u,group.inputs[0],orig);setv(u,last.inputs[0],group.outputs[0])
def atmosphere(az,el,dusk=0,dist=159,density=.0043,air=.000351):
    if 'Aerial perspective' not in bpy.data.node_groups:return
    q=bpy.data.node_groups['Aerial perspective'].nodes
    q['Incidence'].inputs[1].default_value=-sunpos(radians(az),radians(el))
    q['Distance'].inputs[1].default_value=dist
    q['Density'].inputs[1].default_value=density
    q['Near'].inputs[1].default_value=air
    q['Atmosphere'].inputs[1].default_value=(.205+.276*dusk,.348+.067*dusk,.701-.344*dusk,1)
    if az==-129.7:
        # A cool morning haze on the wooded hills well away from the sun.
        q['Atmosphere'].inputs[1].default_value=(.168,.261,.464,1)
    q['Atmosphere'].inputs[2].default_value=(2.282+dusk,.907+.22*(1-dusk),.683-.238*dusk,1)
