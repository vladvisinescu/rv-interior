"""Check selected source assemblies, placement and symmetrical inset rack feet.

Background Blender REVIEW.blend --python THIS -- INSPECTION.blend MANIFEST OUTPUT
Private art geometry checks only; no functional electrical or native guarantees.
"""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

inspection,manifest,output=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not output.exists()
data=json.loads(manifest.read_text());scene=bpy.context.scene;scene.frame_set(1)
selected={o['electrical_source_part']:o for o in scene.objects if 'electrical_source_part' in o}
expected=tuple(n for row in data['assemblies'] for n in row['source_parts'])
assert len(selected)==16 and set(selected)==set(expected)
def geometry(o):
    m=o.data
    return (list(tuple(v.co) for v in m.vertices),list(tuple(p.vertices) for p in m.polygons),
            list(tuple(tuple(v.uv) for v in uv.data) for uv in m.uv_layers),list(tuple(n.vector) for n in m.corner_normals))
with bpy.data.libraries.load(str(inspection.resolve()),link=False) as (available,loaded):loaded.objects=list(expected)
for name,reference in zip(expected,loaded.objects):
    assert geometry(selected[name])==geometry(reference),name
for o in loaded.objects:bpy.data.objects.remove(o,do_unlink=True)
def bounds(objects):
    pts=[o.matrix_world@Vector(v) for o in objects if o.type=='MESH' for v in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]),Vector([max(p[i] for p in pts) for i in range(3)])
med=bpy.data.objects['CC0 | medical_box | editable mount'];mlo,mhi=bounds(med.children_recursive)
boxes=[]
for row in data['assemblies']:
    root=bpy.data.objects[row['root']];lo,hi=bounds(root.children_recursive)
    assert lo.x>.85 and hi.y<mlo.y-.15
    assert lo.y>0 and lo.z>.35 and hi.z<1.25
    assert all(abs(v-.72)<.000001 for v in root.scale)
    boxes.append(dict(name=row['name'],bounds=[list(lo),list(hi)],gap_before_medkit_m=mlo.y-hi.y))
source=next(o for o in scene.objects if o.get('source_creator')=='TheoClarke');inv=source.matrix_world.inverted()
pads=[o for o in scene.objects if o.name.startswith('Rack | rubber foot pad')];assert len(pads)==6
contacts=[]
for pad in pads:
    normal=(pad.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
    p=pad.matrix_world.translation-normal*.006
    assert abs(abs(p.x)-.5)<.00001
    ok,hit,n,index=source.ray_cast(inv@Vector((p.x,p.y,3)),(inv.to_3x3()@Vector((0,0,-1))).normalized())
    assert ok;hit=source.matrix_world@hit
    assert (hit-p).length<.00001 and p.z>1.74
    contacts.append(list(p))
for p in [p for p in contacts if p[0]<0]:
    q=min((q for q in contacts if q[0]>0),key=lambda q:abs(q[1]-p[1]))
    assert abs(p[0]+q[0])<.00001 and abs(p[1]-q[1])<.00001 and abs(p[2]-q[2])<.00001
bearers=[o for o in scene.objects if o.name.startswith('Rack | support cross-bearer')];assert len(bearers)==3
feet=[o for o in scene.objects if o.name.startswith('Rack | contacting gutter foot')];assert len(feet)==6
for foot in feet:
    zmax=max(v.co.z for v in foot.data.vertices);top=foot.matrix_world@Vector((0,0,zmax))
    assert abs(abs(top.x)-.5)<.00001
    assert any(all(lo[i]-.00001<=top[i]<=hi[i]+.00001 for i in range(3)) for lo,hi in [bounds([o]) for o in bearers])
report=dict(scope='Saved Blender geometry only; no native electrical/physics/game result',
            exact_screenshot_assemblies=2,source_meshes_unchanged=16,source_uvs_normals_unchanged=True,
            placements=boxes,rack_feet_symmetric=True,rack_support_half_span_m=.50,
            solid_roof_contacts=contacts,cross_bearers=3,all_six_upper_supports_connected=True)
output.write_text(json.dumps(report,indent=2)+'\n')
print('ELECTRICAL_FIT_CHECK_PASS',json.dumps(report))
