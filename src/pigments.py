from stone import *
def node(t,ty,x,y,name=''):
    q=t.nodes.new(ty);q.location=(x,y)
    if name:q.name=name;q.label=name
    return q
def setv(t,slot,val):
    if isinstance(val,bpy.types.NodeSocket):t.links.new(val,slot)
    else:slot.default_value=val
def calc(t,op,a,b,x,y):
    q=node(t,'ShaderNodeMath',x,y);q.operation=op
    setv(t,q.inputs[0],a);setv(t,q.inputs[1],b)
    return q.outputs[0]
def rgbmix(t,op,c,d,f,x,y):
    q=node(t,'ShaderNodeMixRGB',x,y);q.blend_type=op
    for v,val in zip(q.inputs,(f,c,d)):setv(t,v,val)
    return q.outputs[0]
def tex(t,map,coord,x,y,plane=False):
    image=bpy.data.images.get(map)
    if not image:
        image=bpy.data.images.load(str(ROOT/'work'/'maps'/(map+'.png')))
        image.name=map
        image.colorspace_settings.name='Non-Color'
        image.pack()
    q=node(t,'ShaderNodeTexImage',x,y,map)
    if not plane:q.projection='BOX';q.projection_blend=.16
    q.image=image;setv(t,q.inputs['Vector'],coord)
    return q.outputs[0]
def color(c):
    if isinstance(c,str):return tuple((int(c[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    return tuple(c[:3])+(1,)
def material(key,c,rough=.7,metal=0,map=None,size=4,bump=0,transmit=0,plane=False,patina=False):
    mat=bpy.data.materials.new(key)
    materials[key]=mat
    c=color(c);mat.diffuse_color=c;mat.roughness=rough;mat.metallic=metal
    mat.use_nodes=True;t=mat.node_tree
    bs=t.nodes.get('Principled BSDF');out=t.nodes.get('Material Output')
    bs.location=(350,200);out.location=(870,200);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    bs.inputs['Specular IOR Level'].default_value=.31
    if map:
        tc=node(t,'ShaderNodeTexCoord',-1240,250)
        vec=node(t,'ShaderNodeVectorMath',-1040,270);vec.operation='MULTIPLY'
        setv(t,vec.inputs[0],tc.outputs['Object'])
        vec.inputs[1].default_value=tuple(1/q for q in size) if isinstance(size,tuple) else (1/size,)*3
        v=vec.outputs[0]
        field=tex(t,map,v,-790,250,plane)
        c=rgbmix(t,'MULTIPLY',c,field,1,-390,270)
        if key=='Arena':
            sc=node(t,'ShaderNodeVectorMath',-948,-477);sc.operation='SCALE'
            setv(t,sc.inputs[0],tc.outputs['Object'])
            sc.inputs['Scale'].default_value=1/94
            foot=tex(t,'Scuffs',sc.outputs[0],-638,-482,True)
            c=rgbmix(t,'MULTIPLY',c,foot,1,-156,466)
        if patina:
            p=node(t,'ShaderNodeNewGeometry',-1080,655)
            n=node(t,'ShaderNodeTexNoise',-810,655)
            setv(t,n.inputs['Vector'],p.outputs['Position'])
            n.inputs['Scale'].default_value=.68;n.inputs['Detail'].default_value=3.0
            ramp=node(t,'ShaderNodeValToRGB',-520,660)
            ramp.color_ramp.elements[0].position=.25;ramp.color_ramp.elements[0].color=(.49,.386,.30,1)
            ramp.color_ramp.elements[1].position=.63
            setv(t,ramp.inputs[0],n.outputs[0])
            c=rgbmix(t,'MULTIPLY',c,ramp.outputs[0],.72,-100,280)
        if bump:
            h=tex(t,'Tufa relief',v,-786,-145) if map=='Travertino' else field
            b=node(t,'ShaderNodeBump',-90,-80);b.inputs['Strength'].default_value=.46
            b.inputs['Distance'].default_value=bump
            setv(t,b.inputs['Height'],h);setv(t,bs.inputs['Normal'],b.outputs[0])
            if key=='Arena':
                b2=node(t,'ShaderNodeBump',147,-266)
                b2.inputs['Distance'].default_value=.092;b2.inputs['Strength'].default_value=.814
                setv(t,b2.inputs['Height'],foot);setv(t,b2.inputs['Normal'],b.outputs[0]);setv(t,bs.inputs['Normal'],b2.outputs[0])
    setv(t,bs.inputs['Base Color'],c)
    if transmit:
        l=node(t,'ShaderNodeBsdfTranslucent',280,475);setv(t,l.inputs[0],c)
        u=node(t,'ShaderNodeMixShader',645,330);u.inputs[0].default_value=transmit
        setv(t,u.inputs[1],bs.outputs[0]);setv(t,u.inputs[2],l.outputs[0]);setv(t,out.inputs[0],u.outputs[0])
    return mat
def swatches():
    for k,c in enumerate(['F4E2C3','E9D7BB','F5E9CD','E9D3BA','DDC9AC','F8E9CC']):
        material('Lime'+str(k),c,.72,0,'Travertino',5.3,.014,patina=True)
    material('Cornice','F3E2C9',.64,0,'Travertino',3.65,.009,patina=True)
    material('Plinth','C6AE94',.77,0,'Travertino',3.81,.018,patina=True)
    material('Marble','F9F1DF',.36,0,'Carrara',3.2,.0014)
    material('Green marble','405450',.31,0,'Carrara',1.85,.002)
    material('Porphyry','773B36',.35,0,'Carrara',1.7,.002)
    material('Siena','DFB479',.41,0,'Carrara',1.43,.0016)
    material('Tufa','BB9980',.85,0,'Travertino',4.72,.016,patina=True)
    material('Basalt','695D55',.73,0,'Travertino',2.45,.019)
    material('Chisel','584139',.85,0,'Travertino',1.3,.006)
    material('Mortar','AC927B',.9,0,'Travertino',5,.02)
    material('Aperture','231C1B',.9)
    material('Oak','8D5431',.62,0,'Cedar',(2.25,2.25,5.5),.004)
    material('Umber','4C281B',.73,0,'Cedar',3.5,.008)
    material('Rope','886144',.98,0,'Linum',.86,.003)
    material('Rigging','553825',.89)
    material('Gold','FFBE56',.29,.82,'Aes',1.15,.0012)
    material('Gilt','FFCD77',.37,.53,'Aes',1.4,.001)
    material('Bronze','AC793F',.38,.69,'Aes',1.07,.006)
    material('Copper','725033',.46,.63,'Aes',.89,.002)
    material('Verdigris','426259',.49,.48,'Aes',1.23,.004)
    material('Iron','343237',.51,.59,'Aes',1.56,.004)
    material('Cinnabar','A7271B',.67,0,'Travertino',4.2,.005)
    material('Indigo','20343B',.68,0,'Carrara',3.1,.003)
    material('Crimson','AC1420',.8,0,'Linum',2.3,.002,.16)
    material('Wine','711724',.8,0,'Linum',2.1,.002,.16)
    material('Saffron','E78E40',.82,0,'Linum',3.6,.002,.23)
    material('Oxblood','5B1112',.9,0,'Linum',2.6,.003)
    material('Embroidery','FBBD5C',.46,.39,'Linum',1.8,.001,.1)
    for k,c in enumerate(['FDE9C4','F4D4A8','F2DEBE','E0C499']):
        material('Sail'+str(k),c,.85,0,'Linum',3.7,.002,.36)
    material('Selvedge','AA774E',.89,0,'Linum',2,.001,.19)
    for k,c in enumerate(['D9C6AE','C1AD99','C9B6A1','DEC9AB','B7A593']):
        material('Road'+str(k),c,.75,0,'Travertino',4.2,.019,plane=True,patina=True)
    for k,c in enumerate(['F6DEB3','782C22','2B3938','C39358']):
        material('Mosaic'+str(k),c,.43,0,'Tesserae',2.88,.006,plane=True)
    material('Arena','FFE0A6',.97,0,'Pozzolana',5.87,.024,plane=True)
    material('Ochre','B4895D',.9,0,'Pozzolana',11,.022,plane=True)
    material('Dust','AF8865',.89,0,'Pozzolana',15,.02,plane=True)
    for k,c in enumerate(['D78964','AC5232','97482F','B85634','BE7045','CD6136']):
        material('Tile'+str(k),c,.79,0,'Travertino',5,.014)
    for k,c in enumerate(['F2D5A9','C78056','DDA26D','D09363','E9CFAC','F0DCB9','C49876','EFD1A3']):
        material('Stucco'+str(k),c,.83,0,'Travertino',6,.016)
    for k,c in enumerate(['435331','424C29','516035','59683A','606C36','3A4523','263620','7A8548']):
        material('Pine'+str(k),c,.9)
    for k,c in enumerate(['A59A66','837547','87794E','707147','464B32']):
        material('Hill'+str(k),c,.98,0,'Travertino',64,.36)
    for k,c in enumerate(['F2EADA','AC9D8F','CFBEA3','98523E','AF3221','65352B','557578','E6DDD0','F2D597','4A4341','B2916D','CA8A54','E1D2BF','F4F0E7','725364','9D6C5B']):
        material('Stola'+str(k),c,.92)
    for k,c in enumerate(['C98865','B97750','D29971','975939','E0AB79','78462F']):
        material('Skin'+str(k),c,.76)
    for k,c in enumerate(['251B19','39241C','4A2D1C','1A1515','A0988A','744838']):
        material('Hair'+str(k),c,.94)
    material('Wing','2E2B29',.78)
    material('Dove','D1C9B9',.79)
def lime():return 'Lime'+str(choice([0,0,1,1,1,2,3,4,5]))
def brocade():
    mat=material('Aurum on silk','A61513',.69)
    t=mat.node_tree;bs=t.nodes['Principled BSDF']
    uv=node(t,'ShaderNodeTexCoord',-1250,382)
    f=tex(t,'Insigne',uv.outputs['UV'],-993,357,True)
    ch=node(t,'ShaderNodeSeparateColor',-678,355)
    setv(t,ch.inputs[0],f)
    leaf=ch.outputs[0];weft=ch.outputs[1];h=ch.outputs[2]
    base=rgbmix(t,'MIX',color('960E18'),color('FFCB62'),leaf,-417,412)
    dye=rgbmix(t,'MULTIPLY',base,weft,1,-166,399)
    setv(t,bs.inputs[0],dye)
    setv(t,bs.inputs['Metallic'],calc(t,'MULTIPLY',leaf,.629,-209,125))
    setv(t,bs.inputs['Roughness'],calc(t,'SUBTRACT',.72,calc(t,'MULTIPLY',leaf,.356,-407,-56),-167,-93))
    bs.inputs['Sheen Weight'].default_value=.136
    bs.inputs['Sheen Tint'].default_value=(.82,.256,.14,1)
    b=node(t,'ShaderNodeBump',38,-217);b.inputs['Strength'].default_value=.694;b.inputs['Distance'].default_value=.00337
    setv(t,b.inputs['Height'],h);setv(t,bs.inputs['Normal'],b.outputs[0])
