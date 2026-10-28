"""Save the user's accepted exterior with the shovel and all its mounts removed.

Background Blender INPUT.blend --python THIS -- FRESH_OUTPUT
Preserves a byte-identical approval snapshot as well as the editable review.
"""
from pathlib import Path
import hashlib
import json
import shutil
import sys

import bpy

out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not out.exists();out.mkdir(parents=True)
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
input_file=bpy.data.filepath
def signature(o):
    return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],
        [tuple(p.vertices) for p in o.data.polygons],
        [[tuple(v.uv) for v in uv.data] for uv in o.data.uv_layers],
        [tuple(n.vector) for n in o.data.corner_normals],
        [tuple(row) for row in o.matrix_world])).encode()).hexdigest()
remove=[o for o in scene.objects if o.name.startswith('Camp shovel |')]
assert len(remove)==17
names=sorted(o.name for o in remove)
protected={o.name:signature(o) for o in scene.objects if o.type=='MESH' and o not in remove}
for o in remove:bpy.data.objects.remove(o,do_unlink=True)
assert not any(o.name.startswith('Camp shovel |') for o in scene.objects)
for name,digest in protected.items():assert signature(bpy.data.objects[name])==digest,name
scene.name='T2 | Accepted exterior without shovel | review v13'
scene['visual_design_status']='User accepted the exterior except the shovel; shovel and its mounting hardware removed.'
scene['latest_direction']='Remove shovel only; preserve all other exterior details.'
scene.camera=bpy.data.objects['Camp side | rear overall']
editable=out/'T2_Survival_Review.blend'
approved=out/'T2_Exterior_APPROVED_20261028.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(editable))
shutil.copy2(editable,approved)
digest=hashlib.sha256(editable.read_bytes()).hexdigest()
assert hashlib.sha256(approved.read_bytes()).hexdigest()==digest
report=dict(scope='Blender visual approval only; no native integration or testing',
            input=input_file,removed=names,all_other_mesh_records_exact=len(protected),
            approval_quote='Just remove the shovel…. Otherwise it’s just perfect 🤩',
            approval_scope='Exterior design with shovel and all shovel fittings removed',
            editable=str(editable),approval_snapshot=str(approved),sha256=digest,
            approval_snapshot_byte_identical=True,game_testing=False)
(out/'removal-and-approval.json').write_text(json.dumps(report,indent=2)+'\n')
for frame,filename in [(1,'camp-stowed.png'),(50,'camp-extended.png')]:
    scene.frame_set(frame);scene.render.filepath=str(out/filename)
    bpy.ops.render.render(write_still=True)
print('T2_SHOVEL_REMOVED',json.dumps(dict(removed=len(names),preserved=len(protected),approved_sha256=digest)))
