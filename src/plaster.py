"""A matched clay pass for the interactive model comparison. Surface shader override only."""
import bpy
def plaster():
    scene=bpy.context.scene
    clay=bpy.data.materials.new('Studio • unpainted clay')
    clay.use_nodes=True
    t=clay.node_tree
    t.nodes.clear()
    sh=t.nodes.new('ShaderNodeBsdfDiffuse')
    sh.inputs[0].default_value=(.51,.509,.489,1)
    sh.inputs[1].default_value=.724
    out=t.nodes.new('ShaderNodeOutputMaterial')
    # The same illuminated volume separates the distant hills from the city.
    air=t.nodes.new('ShaderNodeGroup');air.node_tree=bpy.data.node_groups['Aerial perspective']
    t.links.new(sh.outputs[0],air.inputs[0]);t.links.new(air.outputs[0],out.inputs[0])
    clay.cycles.emission_sampling='NONE'
    for ob in scene.objects:
        if ob.get('Optical effect',False):ob.hide_render=True
    for layer in scene.view_layers:layer.material_override=clay
    return clay
