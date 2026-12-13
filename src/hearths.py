"""Thin woodsmoke above distant hoods. A tapered animated shell integrates the
path length across a soft column with advected turbulence in world coordinates."""
from pigments import *
from daylight import ramp
from weather import vec
from romans import crowd_keys
from siting import buildings

def plume():
    m=bpy.data.materials.new('Kitchen hearth • wind from the west')
    m.use_nodes=True;m.diffuse_color=(.839,.755,.63,.1)
    materials[m.name]=m
    t=m.node_tree;t.nodes.clear()
    geo=node(t,'ShaderNodeNewGeometry',-1330,-105)
    dp=node(t,'ShaderNodeVectorMath',-1019,-276,'Path through the column')
    dp.operation='DOT_PRODUCT'
    setv(t,dp.inputs[0],geo.outputs['Normal'])
    setv(t,dp.inputs[1],geo.outputs['Incoming'])
    face=calc(t,'ABSOLUTE',dp.outputs[1],0,-800,-205)
    face=calc(t,'POWER',face,2.38,-617,-181)
    density=node(t,'ShaderNodeAttribute',-816,-470,'Cooling and dispersion')
    density.attribute_name='Concentration'
    fade=calc(t,'MULTIPLY',face,density.outputs['Fac'],-392,-166)
    flow=vec(t,'ADD',geo.outputs['Position'],(0.,0.,0.),-1088,331)
    wind=flow.node.inputs[1]
    for f in range(-9,1012,5):
        phase=f/25
        wind.default_value=(-.848*phase,-.269*phase,-1.48*phase)
        wind.keyframe_insert(data_path='default_value',frame=f)
    texture=node(t,'ShaderNodeTexNoise',-772,385,'Rising air')
    setv(t,texture.inputs['Vector'],flow)
    texture.inputs['Scale'].default_value=.323
    texture.inputs['Detail'].default_value=4.5
    texture.inputs['Roughness'].default_value=.616
    texture.inputs['Distortion'].default_value=.499
    breakup=ramp(t,texture.outputs[0],[(.242,(.013,)*3),(.412,(.099,)*3),(.554,(.627,)*3),(.722,(.992,)*3)],-478,402)
    opacity=calc(t,'MULTIPLY',fade,breakup,-81,202)
    loss=calc(t,'SUBTRACT',1,opacity,126,-157)
    transmit=node(t,'ShaderNodeBsdfTransparent',367,-118)
    setv(t,transmit.inputs[0],loss)
    light=node(t,'ShaderNodeEmission',356,285,'Light through wood smoke')
    light.inputs[0].default_value=(1.571,1.4,1.279,1.)
    setv(t,light.inputs[1],opacity)
    joint=node(t,'ShaderNodeAddShader',632,184)
    setv(t,joint.inputs[0],transmit.outputs[0]);setv(t,joint.inputs[1],light.outputs[0])
    out=node(t,'ShaderNodeOutputMaterial',862,198)
    setv(t,out.inputs[0],joint.outputs[0])
    return m.name

def hearths():
    rng=random.Random(92034)
    u=rng.uniform
    possible=[]
    for o in buildings():
        if 'Flues' not in o.data:continue
        x,y=o.location.xy
        if not (264<math.hypot(x,y)<575):continue
        # The two elevated travelling cameras pass well clear of the smoke.
        if x>0 and -306<y<289 and x<338:continue
        # Do not rely on evaluated transforms while the scene is being built.
        group=o.data['Flues']
        for i in range(0,len(group),3):
            p=V(group[i:i+3]);p.z*=o.scale.z
            p=o.location+Matrix.Rotation(o.rotation_euler.z,3,'Z')@p
            possible.append(p)
    rng.shuffle(possible)
    chimneys=[]
    for p in possible:
        if all((q-p).length>80 for q in chimneys):chimneys.append(p)
        if len(chimneys)>=42:break
    dye=plume()
    g=G();rise=[];roll=[];weights=[]
    for n,p in enumerate(chimneys):
        height=u(14.2,28.831)
        drift=polar(u(.19,.306),height*u(.51,1.013))
        phase=u(0,tau)
        amt=u(.102,.24)
        if n%6==4:amt*=1.17
        radius=u(2.428,4.426)
        ripple=u(.75,1.25)
        rings=[]
        for i in range(26):
            v=i/25
            run=v**1.36
            wave=phase+v*9.67*ripple
            axis=p+drift*run+Z*(height*v)+V((.47*sin(wave),.79*cos(wave),.07*sin(2*wave)))*sqrt(v)
            rad=.45+radius*v**.78
            thick=amt*(1-(v*.818+.182*v*v))**1.19
            thick*=.176+.824*clamp(v*21)
            ring=[]
            for j in range(13):
                angle=tau*j/13
                gain=1+.088*sin(wave*1.713+angle*3)+.179*cos(wave*.822+angle*2)+u(-.071,.071)
                ring.append(axis+polar(angle,rad*gain,rad*u(-.074,.074)*sqrt(v)))
                weights.append(thick)
                for q,k in ((rise,wave),(roll,wave+pi*.5)):
                    q.append((.508*v*cos(k)+cos(angle)*.168*rad*sin(k)*v,
                              .78*v*sin(k)+sin(angle)*.156*rad*cos(k)*v,.134*v*sin(k)))
            rings.append(ring)
        g.patch(rings,dye,True,False,True)
    ob=g.obj('Hearths • wind over rooftops','15   Insulae')
    ob['Optical effect']=True
    ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=ob.visible_transmission=ob.visible_volume_scatter=False
    attr=ob.data.attributes.new('Concentration','FLOAT','POINT')
    attr.data.foreach_set('value',np.array(weights,dtype='f'))
    crowd_keys(ob,[rise,roll],188,0,'Warm updraft')
    s['Smoking hearths']=len(chimneys)
    log('Hearths',len(chimneys),'from',len(possible),'possible vents')
