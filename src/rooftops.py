"""Independent still cameras over the residential quarter. No film markers are saved."""
from mathutils import Vector
import bpy
LENSES=(
    ((108.79,-207.411,41.926),(50.994,-67.26,27.467),35.215),
    ((127.818,-157.915,31.47),(57.658,-59.924,25.743),34.243),
    ((111.407,-150.699,27.152),(67.984,-52.683,26.124),31.235),
    ((7.587,-207.93,24.458),(-20.963,-81.759,27.321),36.833),
    ((15.769,-200.715,22.474),(-20.501,-84.102,29.86),40.127),
    ((42.281,-210.976,31.222),(32.082,-74.354,26.438),39.939)
)
def place(index):
    s=bpy.context.scene
    marker=next(m for m in s.timeline_markers if m.frame==1)
    if not s.camera.name.startswith('Via •'):
        data=bpy.data.cameras.new('Quarter • prime lens')
        ob=bpy.data.objects.new('Via • terrace',data)
        s.collection.objects.link(ob)
    else:ob=s.camera
    eye,target,lens=LENSES[index]
    ob.location=eye
    ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    data=ob.data
    data.clip_end=3700
    data.lens=lens
    data.dof.use_dof=True
    data.dof.focus_distance=(Vector(target)-Vector(eye)).length
    data.dof.aperture_fstop=2.86
    data.dof.aperture_blades=9
    marker.camera=ob
    s.camera=ob
    s.frame_set(39)
    assert s.camera==ob
    bpy.context.view_layer.update()
    return ob
if __name__=='__main__':
    import sys
    index=int(sys.argv[sys.argv.index('--')+1])
    place(index)
