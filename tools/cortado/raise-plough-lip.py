"""Raise only the Blender study's blade/ribs/endcaps and upper rails.
Preserves the live ladder correction and every unrelated geometry object.
No native export, game installation or save edits.
"""
import bpy,bmesh,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
assert not s.get('armour_tall_plough_v2'), 'Do not stretch the blade twice'
assert 'ARMOUR' in bpy.data.filepath and not bpy.data.is_dirty, 'Start from a saved armour review'
source=bpy.data.filepath
root=s.objects['Nightcap preview | 65 Cortado Nightcap']
def signature(o):
    row=[o.type,[list(r) for r in o.matrix_world],o.parent.name if o.parent else None]
    if o.type=='MESH':row += [[list(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons]]
    elif o.type=='CURVE':row += [[[list(p.co) for p in sp.points] for sp in o.data.splines]]
    n=14695981039346656037
    for b in json.dumps(row,sort_keys=True).encode():n=((n^b)*1099511628211)&0xffffffffffffffff
    return str(n)
before={o.name:signature(o) for o in root.children_recursive}
def bounds(objects):
    pts=[o.matrix_world@Vector(v) for o in objects for v in o.bound_box]
    return [[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]
windshields=[o for o in root.children_recursive if 'Split windshield' in o.name and 'rubber seal' in o.name]
windshield_bottom=bounds(windshields)[0][2]
rails=[o for o in root.children_recursive if o.name.startswith('Armour v1 | Rolled upper rail')]
old_top=bounds(rails)[1][2];target=windshield_bottom-.030
raise_by=target-old_top
profile_names=('Armour v1 | Curved shallow V blade','Armour v1 | Left blade end plate','Armour v1 | Right blade end plate','Armour v1 | Central spine')
profile=[o for o in root.children_recursive if o.name in profile_names or o.name.startswith('Armour v1 | Rear blade formed rib')]
assert len(profile)==9 and len(rails)==2
anchor=.34
factor=(.77+raise_by-anchor)/(.77-anchor)
for o in profile:
    for v in o.data.vertices:
        if v.co.z>anchor:v.co.z=anchor+(v.co.z-anchor)*factor
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
for o in rails:
    for v in o.data.vertices:v.co.z+=raise_by
bpy.context.view_layer.update()
changed={o.name for o in profile+rails}
untouched=[n for n,v in before.items() if n not in changed and signature(s.objects[n])!=v]
assert not untouched,untouched
health={}
for o in profile+rails:
    bm=bmesh.new();bm.from_mesh(o.data)
    issues={'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'degenerate_faces':sum(f.calc_area()<1e-10 for f in bm.faces)}
    bm.free()
    if any(issues.values()):health[o.name]=issues
assert not health,health
new_bounds=bounds(profile+rails);gap=windshield_bottom-new_bounds[1][2]
assert .029<gap<.031,gap
dg=bpy.context.evaluated_depsgraph_get()
def tree(o):
    e=o.evaluated_get(dg);me=e.to_mesh()
    t=BVHTree.FromPolygons([e.matrix_world@v.co for v in me.vertices],[tuple(f.vertices) for f in me.polygons]);e.to_mesh_clear();return t
blade=tree(s.objects['Armour v1 | Curved shallow V blade'])
contacts={o.name:len(blade.overlap(tree(o))) for o in root.children_recursive if o.name.startswith('Armour v1 | ') and any(k in o.name for k in ('Blade mount upright','Pinned mounting lug','Mount pin'))}
assert not any(contacts.values()),contacts
s.name='Cortado | Tall snowplough study v2'
s['armour_tall_plough_v2']=True;s['armour_tall_plough_source']=source
s['armour_plough_top_m']=new_bounds[1][2]
s['armour_windshield_gap_m']=gap;s['armour_review_pending']=True
s['armour_status']='BLENDER REVIEW v2: taller blade requested; no native fitting'
s['armour_ladder_correction_preserved']=any(o.name.startswith('Ladder top fix | ') for o in root.children_recursive)
report={'source':source,'changed_objects':sorted(changed),'unrelated_geometry_changes':untouched,
 'unrelated_objects_preserved':len(before)-len(changed),'mesh_health_issues':health,
 'old_lip_top_m':old_top,'new_lip_top_m':new_bounds[1][2],'windshield_trim_bottom_m':windshield_bottom,
 'vertical_gap_m':gap,'lip_raise_m':raise_by,'profile_bounds_m':new_bounds,
 'mount_triangle_intersections':contacts,'ladder_correction_preserved':s['armour_ladder_correction_preserved'],
 'game_exported':False,'game_deployed':False}
bpy.ops.wm.save_as_mainfile(filepath='/Users/visinescu/Zomboid/mods/RVInteriorRepair/.local/cortado-armour-study-20261026/v2/Cortado_Pewter_TALL_PLOUGH_v2.blend')
print('TALL_PLOUGH '+json.dumps(report,sort_keys=True))
