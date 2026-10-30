"""Check the preview-only ladder feet and protect every pre-fix object.

Background Blender FIXED.blend --python THIS. Writes a small report and an
ordinary working-view render without saving temporary camera/render settings.
"""
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

assert bpy.app.background
REVIEW=Path(bpy.data.filepath)
BEFORE=REVIEW.parent/'Cortado_BEFORE_LADDER_TOP_FIX.blend'
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/evidence/cortado-ladder-top-fix-20261026'
OUT.mkdir(parents=True,exist_ok=True)


def original_signatures():
    result={}
    for obj in bpy.data.objects:
        if obj.name.startswith('Ladder top fix | '):continue
        shape=None
        if obj.type=='MESH':
            shape=(tuple(tuple(v.co) for v in obj.data.vertices),tuple(tuple(p.vertices) for p in obj.data.polygons))
        elif obj.type=='CURVE':
            shape=tuple((s.type,tuple(tuple(p.co) for p in s.points),
                         tuple((tuple(p.co),tuple(p.handle_left),tuple(p.handle_right)) for p in s.bezier_points))
                        for s in obj.data.splines)
        result[obj.name]=(obj.type,obj.parent.name if obj.parent else None,
                          tuple(tuple(row) for row in obj.matrix_world),shape)
    return result


bpy.ops.wm.open_mainfile(filepath=str(BEFORE));baseline=original_signatures()
bpy.ops.wm.open_mainfile(filepath=str(REVIEW));assert baseline==original_signatures(), 'Existing preview changed'
root=bpy.data.objects['Nightcap preview | 65 Cortado Nightcap']
roof=bpy.data.objects['Nightcap preview | Crowned roof and rounded shoulders']
e=roof.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=e.to_mesh()
m=root.matrix_world.inverted()@roof.matrix_world
tree=BVHTree.FromPolygons([m@v.co for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons]);e.to_mesh_clear()


def contacts():
    gaps=[]
    for index in (0,1):
        foot=bpy.data.objects['Ladder top fix | '+str(index)+' fitted roof foot']
        matrix=root.matrix_world.inverted()@foot.matrix_world
        for v in list(foot.data.vertices)[:9]:
            p=matrix@v.co;hit=tree.ray_cast(p+Vector((0,0,.1)),Vector((0,0,-1)),.5)[0]
            assert hit is not None
            gap=p.z-hit.z;assert -.00001<=gap<=.0003, 'Floating roof foot'
            gaps.append(gap)
        curve=bpy.data.objects['Ladder top fix | '+str(index)+' roof return']
        p=curve.data.splines[0].points[-1].co.xyz
        center=matrix@foot.data.vertices[4].co
        assert abs(p.x-center.x)<1e-6 and abs(p.y-center.y)<1e-6
        assert .001< center.z+.018-p.z<.003, 'Post does not bear in its foot'
    return gaps


gaps=contacts()
foot=bpy.data.objects['Ladder top fix | 0 fitted roof foot'];foot.location.z=.04;bpy.context.view_layer.update()
try:contacts()
except AssertionError:pass
else:raise AssertionError('Detached foot accepted')
foot.location.z=0;bpy.context.view_layer.update();contacts()
report=dict(source_sha256=hashlib.sha256(BEFORE.read_bytes()).hexdigest(),
            fixed_sha256=hashlib.sha256(REVIEW.read_bytes()).hexdigest(),
            preserved_objects=len(baseline),new_objects=4,roof_contact_samples=len(gaps),
            maximum_foot_gap_m=max(gaps),detached_foot_control='rejected',scope='Blender preview only; no export/deployment')
(OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
scene=bpy.context.scene
camera_data=bpy.data.cameras.new('Temporary ladder working view')
camera=bpy.data.objects.new('Temporary ladder working view',camera_data);scene.collection.objects.link(camera)
target=Vector((-1.01,2.44,2.36));camera.location=target+Vector((-1.4,1.4,.7))
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera_data.type='ORTHO';camera_data.ortho_scale=1.32;scene.camera=camera
scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.filepath=str(OUT/'ladder-roof-feet.png');scene.render.image_settings.file_format='PNG'
bpy.ops.render.render(write_still=True)
print('LADDER_TOP_VERIFIED',json.dumps(report))
