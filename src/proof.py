import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flight import *
from daylight import shoot
opts=sys.argv[sys.argv.index('--')+1:]
if not s.timeline_markers:animate()
def inspect():
    for m in bpy.data.materials:
        if m.use_nodes:m.cycles.emission_sampling='NONE'
    for f in map(int,opts[3:]):
        s.frame_set(f)
        log(s.camera.name,s.camera.location[:])
        s.render.use_motion_blur=False
        shoot(opts[0]+'_%04d'%f,int(opts[1]),int(opts[2]))
inspect()
