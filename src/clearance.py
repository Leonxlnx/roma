"""Confirm clearance of fitted tunics against the moving limbs, drum and poles."""
from pathlib import Path
import bpy,sys,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
from collections import Counter
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from musicians import PERIOD,PARADE
S=bpy.context.scene
order=bpy.data.collections[PARADE]
soles=[o for o in order.objects if o.name.startswith(('Stride ','Sandals'))]
bodies=[o for o in order.objects if o.name.startswith('Pompa • ')]
pieces=[]
def raw(mesh):
    arr=np.empty(len(mesh.vertices)*3,dtype='f')
    mesh.vertices.foreach_get('co',arr)
    return arr.reshape((-1,3))
def tree(xyz,faces):
    return BVHTree.FromPolygons(xyz.tolist(),faces,all_triangles=False)
def transform(xyz,m4):
    a=np.asarray(m4,dtype='f')
    return xyz@a[:3,:3].T+a[:3,3]
for body in bodies:
    leg=min(soles,key=lambda o:(o.location.xy-body.location.xy).length)
    skirt=next(o for o in body.children if o.name.startswith('Moving hem'))
    assert len(skirt.data.shape_keys.key_blocks)==16
    legidx=[tuple(f.vertices) for f in leg.data.polygons if f.center.z>.24]
    clothidx=[tuple(f.vertices) for f in skirt.data.polygons]
    relevant=[]
    if body.name.startswith(('Pompa • sign','Pompa • drum')):
        nam=['Oak','Bronze','Copper','Gold','Gilt','Rope','Sail1']
        for face in body.data.polygons:
            p=face.center
            if (min(body.data.vertices[i].co.z for i in face.vertices)<1.07 and p.y<-.172 and body.data.materials[face.material_index].name in nam):
                relevant.append(tuple(face.vertices))
    rig=tree(raw(body.data),relevant) if relevant else None
    pieces.append((skirt,leg,legidx,clothidx,rig,relevant))
reports=[]
def check(f):
    S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for skirt,leg,legidx,clothidx,rig,relevant in pieces:
        xyz=raw(skirt.evaluated_get(dg).data)
        cover=tree(xyz,clothidx)
        frame=skirt.matrix_world.inverted()@leg.matrix_world
        limb=transform(raw(leg.evaluated_get(dg).data),frame)
        legtree=tree(limb,legidx)
        for mode,other,faces in [('legs',legtree,legidx),('rig',rig,relevant)]:
            if other is None:continue
            bad=cover.overlap(other)
            if bad:
                pts=xyz[np.asarray([clothidx[i] for i,j in bad]).ravel()]
                zmin,zmax=pts[:,2].min(),pts[:,2].max()
                reports.append([f,skirt.parent.name,mode,len(bad),round(float(zmin),3),round(float(zmax),3),np.around(np.mean(pts,axis=0),3).tolist()])
print('Measuring',len(pieces),'people over',PERIOD,'frames',flush=True)
for f in range(590,590+PERIOD):check(f)
print('Contact summary',len(reports),Counter((r[1].split('.')[0],r[2]) for r in reports),flush=True)
for item in reports[:10]:print(item,flush=True)
for kind in ['legs','rig']:
    if any(v[2]==kind for v in reports):
        print(kind,'Peak',max([v for v in reports if v[2]==kind],key=lambda v:v[3]))
assert not reports,'Cloth contacts detected. Check the motion of the knees or the accessories.'
S.frame_set(1)
print('Checked',len(pieces)*PERIOD,'poses',flush=True)
