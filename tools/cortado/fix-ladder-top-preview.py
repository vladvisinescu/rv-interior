"""Fit the armour preview's two floating upper ladder returns to its roof.

Run in the current armour study or background Blender on that study. Saves a
recoverable pre-fix copy and a separate working file. No native assets/export.
Existing ladder curves and every original object remain geometrically intact.
"""
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT='/Users/visinescu/Zomboid/mods/RVInteriorRepair/.local/cortado-ladder-top-fix-20261026/v1/'
ROOT='Nightcap preview | 65 Cortado Nightcap'
PREFIX='Ladder top fix | '
assert 'ARMOUR_STUDY' in bpy.data.filepath, 'Open the requested armour preview first'
assert not any(o.name.startswith(PREFIX) for o in bpy.data.objects), 'Do not duplicate this repair'
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Cortado_BEFORE_LADDER_TOP_FIX.blend',copy=True)
root=bpy.data.objects[ROOT]
roof=bpy.data.objects['Nightcap preview | Crowned roof and rounded shoulders']
evaluated=roof.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=evaluated.to_mesh()
matrix=root.matrix_world.inverted()@roof.matrix_world
tree=BVHTree.FromPolygons([matrix@v.co for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons])
evaluated.to_mesh_clear()


def roof_hit(x,y):
    p=tree.ray_cast(Vector((x,y,3.1)),Vector((0,0,-1)),2)[0]
    assert p is not None, 'Mount must bear on the actual roof'
    return p


def solid(name,vertices,faces,material):
    data=bpy.data.meshes.new(PREFIX+name);data.from_pydata(vertices,[],faces);data.update()
    bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges), 'Closed mount required'
    assert bm.calc_volume(signed=True)>0
    bm.to_mesh(data);bm.free()
    obj=bpy.data.objects.new(PREFIX+name,data);root.users_collection[0].objects.link(obj)
    obj.parent=root;obj.data.materials.append(material);obj['authorship']='Original preview ladder roof attachment'
    return obj


report=[]
def rail_name(obj):return obj.name
rails=sorted([o for o in bpy.context.scene.objects if 'Rear ladder rail' in o.name],key=rail_name)
assert len(rails)==2
for index,rail in enumerate(rails):
    transform=root.matrix_world.inverted()@rail.matrix_world
    points=[transform@p.co.xyz for p in rail.data.splines[0].points]
    end=points[-1];previous=points[-2];x,y=end.x,end.y-.07
    material=rail.data.materials[0];z=roof_hit(x,y).z
    # A gridded lower shoe follows the real rounded shoulder rather than a flat
    # box hovering over it. Its nine roof samples all have a 0.2 mm fit allowance.
    bottom=[tuple(roof_hit(x+dx,y+dy)+Vector((0,0,.0002)))
            for dy in (-.045,0,.045) for dx in (-.0375,0,.0375)]
    top=[(px,py,pz+.018) for px,py,pz in bottom]
    faces=[]
    for j in range(2):
        for i in range(2):
            a=j*3+i;faces.extend([(a,a+1,a+4,a+3),(a+9,a+12,a+13,a+10)])
    boundary=[0,1,2,5,8,7,6,3]
    for a,b in zip(boundary,boundary[1:]+boundary[:1]):faces.append((a,b,b+9,a+9))
    shoe=solid(str(index)+' fitted roof foot',bottom+top,faces,material)
    curve=bpy.data.curves.new(PREFIX+str(index)+' continuous return','CURVE')
    curve.dimensions='3D';curve.bevel_depth=rail.data.bevel_depth;curve.bevel_resolution=3;curve.use_fill_caps=True
    line=[end+(previous-end).normalized()*.003,end,
          Vector((x,end.y-.055,end.z-.13)),Vector((x,y,z+.016))]
    spline=curve.splines.new('POLY');spline.points.add(len(line)-1)
    for p,co in zip(spline.points,line):p.co=(*co,1)
    obj=bpy.data.objects.new(PREFIX+str(index)+' roof return',curve)
    root.users_collection[0].objects.link(obj);obj.parent=root;curve.materials.append(material)
    obj['authorship']='Original preview ladder roof attachment'
    assert (line[0]-end).length<.004
    assert abs(line[-1].z-(z+.016))<1e-6
    report.append(dict(rail=rail.name,previous_free_height_m=round(end.z-z,6),
                       roof_contact_samples=9,foot_gap_m=.0002,post_bearing_depth_m=.0022))
bpy.context.view_layer.update()
bpy.context.scene['ladder_top_attachment']='20261026 fitted to actual crowned roof; 18 contact samples'
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Cortado_ARMOUR_LADDER_TOP_FIXED.blend')
print('LADDER_TOP_FIXED',report)
