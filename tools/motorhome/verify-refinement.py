"""Compare evaluated revisions to the frozen finished source; background only.

Blender REVIEW.blend --python THIS -- BASELINE.blend [--negative-controls]
Retains all raw coordinates, topology, pivots, placement, material slots and
unmodified evaluated components. Screens evaluated closed/open apertures and
requires every changed component to remain inside its baseline bounding box.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

assert bpy.app.background
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from model_geometry import model_matrix

NAMES=('01 Ivory Base','02 Forest Base','03 Ivory Armored','04 Forest Armored')
REVIEW=Path(bpy.data.filepath)
BASE=Path(sys.argv[sys.argv.index('--')+1]).resolve()


def snapshot():
    result={}
    for name in NAMES:
        scene=bpy.data.scenes[name];bpy.context.window.scene=scene
        objects={}
        for frame in (1,40):
            scene.frame_set(frame);deps=bpy.context.evaluated_depsgraph_get()
            for o in bpy.data.collections[name].objects:
                matrix=model_matrix(o)
                record=objects.setdefault(o.name,dict(type=o.type,role=o.get('model_role'),
                    modified=o.get('refinement_profile'),poses={},door_group=o.get('door_group'),
                    parent=o.parent.name if o.parent else None,wheel=o.get('wheel_axle_y')))
                record['poses'][frame]=tuple(tuple(float(x) for x in row) for row in matrix)
                if o.type!='MESH' or frame!=1:continue
                record['raw']=(tuple(tuple(v.co) for v in o.data.vertices),
                    tuple(tuple(p.vertices) for p in o.data.polygons),
                    tuple(p.material_index for p in o.data.polygons),tuple(m.name for m in o.data.materials))
                evaluated=o.evaluated_get(deps);mesh=evaluated.to_mesh();mesh.calc_loop_triangles()
                points=[tuple(matrix@v.co) for v in mesh.vertices]
                record['evaluated']=(tuple(points),tuple(tuple(p.vertices) for p in mesh.polygons),
                                     tuple(tuple(n.vector) for n in mesh.corner_normals))
                record['triangles']=len(mesh.loop_triangles)
                record['bounds']=[(min(p[i] for p in points),max(p[i] for p in points)) for i in range(3)]
                evaluated.to_mesh_clear()
        result[name]=objects
    return result


def compare(old,new):
    rows=[]
    for name in NAMES:
        before,after=old[name],new[name]
        assert before.keys()==after.keys(), 'Object inventory changed'
        changed=0
        for key,obj in after.items():
            base=before[key]
            assert all(obj[k]==base[k] for k in ('type','role','parent','wheel')), (name,key,'Ownership/type/role changed')
            assert obj['poses']==base['poses'],(name,key,'Pivot/placement/door pose changed')
            assert obj['door_group']==base['door_group'],(name,key,'Door ownership changed')
            if obj['type']!='MESH':continue
            assert obj['raw']==base['raw'],(name,key,'Protected editable geometry/materials changed')
            if obj['modified']:
                changed+=1
                for a,b in zip(obj['bounds'],base['bounds']):
                    assert a[0]>=b[0]-2e-6 and a[1]<=b[1]+2e-6,(name,key,'Refinement expands into protected clearance')
                assert obj['triangles']>base['triangles'],(name,key,'No refined edge profile')
            else:
                assert obj['evaluated']==base['evaluated'],(name,key,'Unrelated evaluated geometry changed')
        assert changed==32,(name,changed)
        total=lambda objs:sum(o.get('triangles',0) for o in objs.values())
        rows.append(dict(scene=name,modified_components=changed,baseline_triangles=total(before),
                         refined_triangles=total(after),added_triangles=total(after)-total(before)))
    for left,right in ((NAMES[0],NAMES[1]),(NAMES[2],NAMES[3])):
        def shapes(objs):
            return Counter((re.sub(r'\.\d+$','',key),o['evaluated'])
                           for key,o in objs.items() if o['type']=='MESH')
        assert shapes(new[left])==shapes(new[right]), 'Evaluated paint-pair geometry diverged'
    return rows


def aperture_checks():
    for name in NAMES:
        scene=bpy.data.scenes[name];bpy.context.window.scene=scene
        factor=1.18 if scene.get('large_review') else 1
        for frame in (1,40):
            scene.frame_set(frame);deps=bpy.context.evaluated_depsgraph_get();trees=[]
            for o in bpy.data.collections[name].objects:
                if o.type!='MESH':continue
                role=o.get('model_role')
                if (frame==1 and role!='body_shell') or (frame==40 and role in ('glazing','interior_curtain')):continue
                e=o.evaluated_get(deps);mesh=e.to_mesh();matrix=model_matrix(o)
                trees.append((o.name,BVHTree.FromPolygons([matrix@v.co for v in mesh.vertices],
                                                        [tuple(p.vertices) for p in mesh.polygons])))
                e.to_mesh_clear()
            probes=[((2,.75*factor,1.4),(-1,0,0),4),((0,4*factor,2),(0,-1,0),1.6*factor)] if frame==1 else [
                ((1.3,.75*factor,1.4),(-1,0,0),1.3),((0,-3.2*factor,1.4),(0,1,0),1.2*factor)]
            for origin,direction,length in probes:
                for owner,tree in trees:
                    assert tree.ray_cast(Vector(origin),Vector(direction),length)[0] is None,(name,frame,owner,'Evaluated aperture blocked')


bpy.ops.wm.open_mainfile(filepath=str(BASE));old=snapshot()
bpy.ops.wm.open_mainfile(filepath=str(REVIEW));new=snapshot()
rows=compare(old,new);aperture_checks()
if '--negative-controls' in sys.argv:
    for defect in ('clearance','pivot','paint'):
        bpy.ops.wm.open_mainfile(filepath=str(REVIEW))
        name=NAMES[1] if defect=='paint' else NAMES[0]
        scene=bpy.data.scenes[name];bpy.context.window.scene=scene;scene.frame_set(1)
        o=next(o for o in bpy.data.collections[name].objects if o.get('refinement_profile'))
        if defect=='clearance':
            modifier=o.modifiers.new('Regression expanded return','DISPLACE');modifier.strength=.2
        elif defect=='pivot':
            o=next(o for o in bpy.data.collections[name].objects if o.type=='EMPTY' and o.get('door_group'))
            o.animation_data_clear();o.rotation_euler.z=.25
        else:
            bevel=next(m for m in o.modifiers if m.type=='BEVEL');bevel.segments+=1
        try:compare(old,snapshot())
        except AssertionError:pass
        else:raise AssertionError('Accepted invalid '+defect)
    bpy.ops.wm.open_mainfile(filepath=str(REVIEW))
report=dict(review_sha256=hashlib.sha256(REVIEW.read_bytes()).hexdigest(),
            baseline_sha256=hashlib.sha256(BASE.read_bytes()).hexdigest(),
            scope='evaluated geometry, not native physics',variants=rows,negative_controls='three rejected' if '--negative-controls' in sys.argv else 'not run')
(REVIEW.parent/'refinement-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print('REFINEMENT_PASS',json.dumps(report))
