"""Map the original sky integration to the morning travel in angular coordinates."""
from pigments import *
def light(t,socket,base,other):
    parts=socket.outputs
    az=calc(t,'ARCTAN2',parts['Y'],parts['X'],-935,2462)
    u=calc(t,'ADD',calc(t,'MULTIPLY',az,1/radians(115),-716,2450),-61/115,-496,2458)
    alt=calc(t,'ARCSINE',parts['Z'],0,-926,2104)
    v=calc(t,'ADD',calc(t,'MULTIPLY',alt,1/radians(21.5625),-687,2102),1/21.5625,-474,2138)
    for f in (-15,1,39,80,120,139):
        drift=(f-39)*.00001022
        u.node.inputs[1].default_value=-61/115+drift
        u.node.inputs[1].keyframe_insert('default_value',frame=f)
    vector=node(t,'ShaderNodeCombineXYZ',-244,2323)
    setv(t,vector.inputs[0],u);setv(t,vector.inputs[1],v)
    val=tex(t,'Cumulus',vector.outputs[0],-18,2316,True)
    val.node.extension='CLIP'
    rgba=node(t,'ShaderNodeSeparateColor',262,2324,'Sunlight • sky • extinction')
    setv(t,rgba.inputs[0],val)
    direct,fill,mask=rgba.outputs[:3]
    haze=calc(t,'SUBTRACT',1.,mask,515,1956)
    bg=rgbmix(t,'MULTIPLY',base,(.563,.837,1.162,1.),.907,385,1466)
    sky=rgbmix(t,'MULTIPLY',bg,haze,1.,782,1942)
    cool=rgbmix(t,'ADD',sky,(1.632,2.021,2.67,1.),fill,994,2020)
    gauze=rgbmix(t,'ADD',cool,(3.974,2.858,1.851,1.),direct,1205,2081)
    final=rgbmix(t,'MIX',other,gauze,1.,1505,1444)
    final.node.label='Dawn'
    for f,x in ((-10,1.),(120,1.),(121,0.),(1001,0.)):
        factor=final.node.inputs[0];factor.default_value=x;factor.keyframe_insert('default_value',frame=f)
    return final
