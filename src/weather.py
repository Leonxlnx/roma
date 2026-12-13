"""Individual quarry lots, iron bleed, runoff below mouldings and weathering."""
from pigments import *
from daylight import ramp
replacements={}
def scale3(t,a,b,x,y):
    v=node(t,'ShaderNodeVectorMath',x,y)
    v.operation='SCALE'
    setv(t,v.inputs[0],a)
    setv(t,v.inputs['Scale'],b)
    return v.outputs[0]
def vec(t,op,a,b,x,y):
    v=node(t,'ShaderNodeVectorMath',x,y)
    v.operation=op
    setv(t,v.inputs[0],a);setv(t,v.inputs[1],b)
    return v.outputs[0]
def palette():
    # Keep the protected interior decoration and the exterior on separate surfaces.
    original=list(materials.items())
    for i,(k,src) in enumerate(original):
        rock=k.startswith(('Lime','Cornice','Plinth','Tufa','Basalt','Chisel','Marble','Siena','Mortar'))
        city=k.startswith(('Stucco','Tile','Road','Hill'))
        alloy=k in ('Gold','Copper','Bronze','Gilt','Verdigris')
        wood=k in ('Oak','Umber')
        if not (rock or city or alloy or wood):continue
        material=src.copy()
        material.name='Open air • '+k
        materials[material.name]=material
        replacements[k]=material
        t=material.node_tree
        origin=next((nd for nd in t.nodes if nd.type=='TEX_COORD'),None)
        if not origin:continue
        main=t.nodes['Principled BSDF']
        base=main.inputs['Base Color'].links[0].from_socket
        rand=node(t,'ShaderNodeObjectInfo',-2324,330,'Quarry lot').outputs['Random']
        obj=origin.outputs['Object']
        origin.location=(-2390,549)
        # Disentangle the stone seams from linked-mesh and window repetitions.
        # The offset is unique per instance and constant for every exposure.
        incoming=[l.to_socket for l in list(obj.links)]
        geom=node(t,'ShaderNodeNewGeometry',-2280,-467,'World position').outputs['Position']
        jitter=scale3(t,(109.872,-187.491,77.37),rand,-2051,462)
        shift=vec(t,'ADD',obj,jitter,-1844,544)
        for target in incoming:setv(t,target,shift)
        if rock and k not in ('Marble','Siena'):
            lot=rgbmix(t,'MIX',(.811,.679,.507,1),(1.14,1.159,1.149,1),rand,-520,1281)
        elif k.startswith('Tile'):
            lot=rgbmix(t,'MIX',(.543,.572,.635,1),(1.281,1.353,1.218,1),rand,-520,1281)
        elif city:
            lot=rgbmix(t,'MIX',(.652,.527,.413,1),(1.201,1.191,1.132,1),rand,-520,1281)
        else:
            lot=rgbmix(t,'MIX',(.716,.761,.848,1),(1.132,1.069,1.,1),rand,-520,1281)
        base=rgbmix(t,'MULTIPLY',base,lot,(.493 if rock else .725),-268,1281)
        # The same rain washes across changes of stone type in one connected facade.
        coord=vec(t,'MULTIPLY',shift,(.115,.115,.104) if not alloy else (.45,.45,.353),-1564,996)
        ageing=tex(t,'Mineral deposits',coord,-1350,996,False)
        ch=node(t,'ShaderNodeSeparateColor',-1091,1090)
        setv(t,ch.inputs[0],ageing)
        calcium,drip,pits=ch.outputs[:3]
        if rock or city:
            faced=rgbmix(t,'MIX',(.61,.509,.397,1.),(1.379,1.405,1.353,1),calcium,-667,997)
            base=rgbmix(t,'MULTIPLY',base,faced,.563 if not k.startswith('Road') else .324,128,978)
            if not k.startswith(('Road','Hill','Tile')):
                geo=node(t,'ShaderNodeSeparateXYZ',-1787,1450);setv(t,geo.inputs[0],geom)
                # Dirt is stronger at street level and just beneath each lip.
                stations=[(0,(.994,)*3),(.019,(.751,)*3),(.061,(.283,)*3)]
                for z in [11.77,22.917,34.179,47.601]:
                    for off,d in [(-3.29,.34),(-1.59,.48),(-.363,1.),(.814,.71),(1.924,.33)]:
                        stations.append(((z+off)/52,(d,)*3))
                gain=ramp(t,calc(t,'DIVIDE',geo.outputs['Z'],52,-1556,1500),stations,-1354,1490)
                amt=calc(t,'MULTIPLY',gain,drip,-831,1540)
                tide=rgbmix(t,'MIX',(1.,1.,1.,1.),(.324,.229,.152,1.),amt,-618,1594)
                base=rgbmix(t,'MULTIPLY',base,tide,.806 if k!='Marble' else .486,392,1060)
            base=rgbmix(t,'MULTIPLY',base,(.355,.252,.155,1),calc(t,'MULTIPLY',pits,.548,-118,1585),621,1111)
            spot=node(t,'ShaderNodeBump',153,-578,'Weathered pores')
            spot.inputs['Strength'].default_value=.548
            spot.inputs['Distance'].default_value=.026 if rock else .0143
            spot.invert=True
            if main.inputs['Normal'].links:setv(t,spot.inputs['Normal'],main.inputs['Normal'].links[0].from_socket)
            setv(t,spot.inputs['Height'],pits)
            setv(t,main.inputs['Normal'],spot.outputs[0])
        if alloy:
            oxide=calc(t,'MULTIPLY',calc(t,'ADD',pits,calc(t,'MULTIPLY',drip,.577,-864,1249),-596,943),rand,-421,877)
            base=rgbmix(t,'MIX',base,(.031,.083,.061,1),oxide,-68,951)
            setv(t,main.inputs['Roughness'],calc(t,'ADD',.349,calc(t,'MULTIPLY',oxide,.468,-30,789),217,767))
        if wood:base=rgbmix(t,'MULTIPLY',base,(.426,.315,.236,1),drip,-56,955)
        if not alloy:
            # Very broad dapple projected in world coordinates, shared by
            # ground, roofs and façades. It cannot slide with the camera.
            field=vec(t,'MULTIPLY',geom,(.00258,.00226,.001),-2071,-511)
            sky=tex(t,'Light breaks',field,-1704,-455,True)
            shade=(.626,.698,.802,1.) if city else (.744,.793,.879,1.)
            base=rgbmix(t,'MULTIPLY',base,shade,sky,842,958)
        main.location=(1082,268)
        t.nodes['Material Output'].location=(1523,238)
        setv(t,main.inputs['Base Color'],base)
def expose():
    used=set()
    for c in bpy.data.collections:
        if c.name[:2] not in ('01','02','03','04','15','16','17','18','19'):continue
        for ob in c.objects:
            if ob.type!='MESH' or ob.data in used:continue
            used.add(ob.data)
            for i,mat in enumerate(ob.data.materials):
                if mat and mat.name in replacements:ob.data.materials[i]=replacements[mat.name]
    s['Weather']='Weathered material coordinates are seeded separately for each linked object. The dry pigment, water deposits and sunlight share the same world.'
    log('Open air finishes on',len(used),'distinct meshes')

def offset_forum():
    # Keep the running bond and bedding heights on the survey. Only move
    # the material-coordinate source used by the aggregate texture.
    for name,m in materials.items():
        if not name.startswith(('Forum •','Limewash •','Lime trim •','Fired brick •','Shutter •','Eaves •','Fissured bark','Pale bark','Russet bark')):continue
        t=m.node_tree
        origin=next((nd for nd in t.nodes if nd.type=='TEX_COORD'),None)
        if not origin:continue
        origin.location=(-2246,374)
        source=origin.outputs['Object']
        dst=[edge.to_socket for edge in list(source.links)]
        info=node(t,'ShaderNodeObjectInfo',-2266,118,'Lot')
        delta=scale3(t,(25.74,31.819,17.361),info.outputs['Random'],-2025,182)
        pos=vec(t,'ADD',source,delta,-1715,252)
        for pin in dst:setv(t,pin,pos)
