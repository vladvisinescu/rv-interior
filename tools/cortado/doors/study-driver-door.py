"""Background-only Cortado driver-door inventory and geometric inspection.

Run with the pinned Nightcap master. Writes only a fresh ignored study report;
never saves or changes the source master and never installs runtime assets.
"""
from pathlib import Path
import hashlib
import json
import sys
import bpy
from mathutils import Vector

assert bpy.app.background, 'Use a separate background Blender process'
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / '.local/cortado-driver-door-v1'
SOURCE_SHA = 'f5e08c50a2ac8ae2290b8bd2fe81714a5eb38ddc870fc79901d221863a5e7672'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == SOURCE_SHA
OUT.mkdir(parents=True, exist_ok=True)
root = bpy.data.objects['65 Cortado Nightcap']
deps = bpy.context.evaluated_depsgraph_get()
objects = [o for o in root.children_recursive if o.type in ('MESH', 'CURVE', 'FONT')]
records = []
for obj in objects:
    evaluated = obj.evaluated_get(deps)
    mesh = evaluated.to_mesh()
    points = [obj.matrix_world @ v.co for v in mesh.vertices]
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    named = obj.name.startswith('Driver')
    near = hi[0] > .95 and lo[0] < 1.45 and hi[1] > -2.7 and lo[1] < -1.15 and hi[2] > .3 and lo[2] < 2.08
    if named or near:
        records.append(dict(name=obj.name, type=obj.type, location=list(obj.location),
            bounds=[lo, hi], vertices=len(mesh.vertices), polygons=len(mesh.polygons),
            materials=[m.name if m else None for m in obj.data.materials]))
    evaluated.to_mesh_clear()
report = dict(source_sha256=SOURCE_SHA, objects=records)
(OUT/'inventory.json').write_text(json.dumps(report, indent=2)+'\n')
print('CORTADO_DRIVER_INVENTORY', len(records), 'objects ->', OUT/'inventory.json')
