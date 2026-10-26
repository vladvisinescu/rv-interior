"""Read-only checks for the separate Cortado armour Blender study."""
import bpy,bmesh,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
root=s.objects['Nightcap preview | 65 Cortado Nightcap']
def signature(o):
    row=[o.type,[list(r) for r in o.matrix_world],o.parent.name if o.parent else None]
    if o.type=='MESH':row += [[list(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons]]
    elif o.type=='CURVE':row += [[[list(p.co) for p in sp.points] for sp in o.data.splines]]
    digest=14695981039346656037
    for byte in json.dumps(row,sort_keys=True).encode():digest=((digest^byte)*1099511628211)&0xffffffffffffffff
    return str(digest)
baseline=json.loads(s['armour_baseline_signatures'])
changed=[n for n,v in baseline.items() if s.objects.get(n) is None or signature(s.objects[n])!=v]
assert not changed,changed
new=[o for o in root.children_recursive if o.name.startswith('Armour v1 | ')]
assert len(new)==241,len(new)
health={};cost={'vertices':0,'triangles':0};new_fingerprints={}
dg=bpy.context.evaluated_depsgraph_get()
def tree(o):
    e=o.evaluated_get(dg);me=e.to_mesh()
    t=BVHTree.FromPolygons([e.matrix_world@v.co for v in me.vertices],[tuple(f.vertices) for f in me.polygons])
    e.to_mesh_clear();return t
for o in new:
    assert o.parent is not None
    if o.type=='MESH':
        bm=bmesh.new();bm.from_mesh(o.data)
        h={'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'degenerate_faces':sum(f.calc_area()<1e-10 for f in bm.faces),'loose_vertices':sum(not v.link_edges for v in bm.verts)}
        bm.free()
        if any(h.values()):health[o.name]=h
        e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles()
        cost['vertices']+=len(me.vertices);cost['triangles']+=len(me.loop_triangles);e.to_mesh_clear()
    new_fingerprints[o.name]=signature(o)
assert not health,health
fine=[o for o in root.children_recursive if any(k in o.name for k in ('Shutter vertical wire','Shutter horizontal wire','Rear guard vertical mesh','Rear guard horizontal mesh','Radiator vertical mesh','Radiator horizontal mesh')) and not o.name.startswith('Armour v1 | ')]
assert len(fine)==230,len(fine)
assert all(o.hide_render and o.hide_get() for o in fine)
# Actual triangle intersection check: mounting hardware stays behind the blade.
blade=tree(s.objects['Armour v1 | Curved shallow V blade'])
mounts=[o for o in new if any(k in o.name for k in ('Mount pin','Pinned mounting','Blade mount'))]
contacts={o.name:len(blade.overlap(tree(o))) for o in mounts}
assert not any(contacts.values()),contacts
# The complete plough, including rails, is below both headlights.
plough=[o for o in new if 'Snowplough' in o.get('assembly','')]
points=[o.matrix_world@Vector(v) for o in plough for v in o.bound_box]
lo=[min(v[i] for v in points) for i in range(3)];hi=[max(v[i] for v in points) for i in range(3)]
lamps=[o for o in root.children_recursive if 'Headlight glass lens' in o.name]
lamp_min=min((o.matrix_world@Vector(v)).z for o in lamps for v in o.bound_box)
assert hi[2] < lamp_min
assert lo[2] > .24 and hi[0]-lo[0] < 2.7
# New rear and cab parts retain their moving owners.
for o in new:
    if o.name.startswith(('Armour v1 | Rear window','Armour v1 | Rear door reinforced','Armour v1 | Rear door plate')):
        assert o.parent.name=='Door concept | Rear pivot',o.name
    if 'Folded Driver armor panel 1' in o.name or 'Folded Driver armor panel 2' in o.name:
        assert o.parent.name=='Door concept | Driver pivot'
# A moved protected vertex is rejected; restore it even if a check fails.
control=s.objects['Nightcap preview | Cortado welded body shell']
old=control.data.vertices[0].co.copy()
try:
    control.data.vertices[0].co.x+=.001
    assert signature(control)!=baseline[control.name]
finally:
    control.data.vertices[0].co=old
assert signature(control)==baseline[control.name]
report={'scope':'Blender authoring checks only; no native collision/door sweep/Deck acceptance',
 'protected_original_objects':len(baseline),'changed_original_geometry':changed,
 'new_objects':len(new),'fine_grid_members_hidden':len(fine),'mesh_health_issues':health,
 'added_evaluated_geometry':cost,'plough_bounds_m':[lo,hi],
 'headlight_vertical_gap_m':lamp_min-hi[2],'blade_mount_triangle_intersections':contacts,
 'moving_part_ownership':'passed','moved_source_vertex_negative_control':'rejected and restored',
 'new_geometry_fingerprints_fnv64':new_fingerprints}
print('ARMOUR_AUDIT '+json.dumps(report,sort_keys=True))
