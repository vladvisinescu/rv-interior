"""Add original, editable survival hardware to the preserved T2 source.

Background Blender SOURCE_REVIEW.blend --python THIS -- ASSETS FRESH_OUTPUT
Development art only: no exports, runtime scripts, game launch or deployment.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Vector

assets, out = map(lambda x: Path(x).resolve(), sys.argv[sys.argv.index('--') + 1:])
assert not out.exists(), 'Use a fresh output directory'
out.mkdir(parents=True)
scene = bpy.context.scene
source = next(o for o in scene.objects if o.type == 'MESH')
source.name = 'TheoClarke | T2 original body and wheels | preserved'

def signature(obj):
    m = obj.data
    return hashlib.sha256(repr((tuple(tuple(v.co) for v in m.vertices),
        tuple(tuple(p.vertices) for p in m.polygons),
        tuple(tuple(tuple(x.uv) for x in uv.data) for uv in m.uv_layers),
        tuple(tuple(n.vector) for n in m.corner_normals),
        tuple(tuple(r) for r in obj.matrix_world))).encode()).hexdigest()

before = signature(source)
base = bpy.data.collections.new('00 | PRESERVED SOURCE | TheoClarke CC BY 4.0')
scene.collection.children.link(base)
for c in list(source.users_collection): c.objects.unlink(source)
base.objects.link(source)
collections = {}
for name in ['01 | lower armour and fasteners', '02 | window guards', '03 | rack and mounts',
             '04 | stowed awning', '05 | compact plow proposal', '06 | CC0 source props',
             '07 | custom stowage and antenna', '90 | studio']:
    c = bpy.data.collections.new(name); scene.collection.children.link(c); collections[name[:2]] = c
active_collection = collections['01']

def own(obj, name, mat=None, bevel=0):
    obj.name = name
    for c in list(obj.users_collection): c.objects.unlink(obj)
    active_collection.objects.link(obj)
    obj['design_role'] = active_collection.name
    if mat:
        obj.data.materials.clear(); obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new('Edge highlights | editable bevel', 'BEVEL')
        mod.width = bevel; mod.segments = 2
        mod.harden_normals = True
        obj.modifiers.new('Preserve broad faces', 'WEIGHTED_NORMAL')
    return obj

def simple(name, color, metal=0, rough=.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*color, 1)
    return m

def surface(name, metallic=0, scale=1):
    m = simple('Poly Haven CC0 | ' + name, (.12, .17, .19), metallic)
    nodes, links = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    coord = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeVectorMath'); mapping.operation = 'SCALE'
    mapping.inputs['Scale'].default_value = scale
    links.new(coord.outputs['Object'], mapping.inputs[0])
    for suffix, socket in [('diff', 'Base Color'), ('rough', 'Roughness'), ('disp', None)]:
        path = next((assets / name).glob('*_' + suffix + '_2k.jpg'))
        image = bpy.data.images.load(str(path), check_existing=True)
        image.colorspace_settings.name = 'sRGB' if suffix == 'diff' else 'Non-Color'
        tex = nodes.new('ShaderNodeTexImage'); tex.image = image
        tex.projection = 'BOX'; tex.projection_blend = .15
        links.new(mapping.outputs['Vector'], tex.inputs['Vector'])
        if socket: links.new(tex.outputs['Color'], b.inputs[socket])
        else:
            # Use genuine scalar displacement for box-mapped bump. Tangent-space
            # normal maps require a matching UV/tangent basis and are not height.
            bump = nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .2
            bump.inputs['Distance'].default_value = .002 if name == 'rust_coarse_01' else .0006
            links.new(tex.outputs['Color'], bump.inputs['Height'])
            links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

blue = surface('blue_metal_plate', .48, .4)
rust = surface('rust_coarse_01', .15, 1 / 2.2)
fabric = surface('denim_fabric_06', 0, 4)
rubber = surface('rubber_tiles', 0, 2)
steel = simple('Blackened rack steel', (.045, .055, .060), .65, .5)
edge = simple('Worn zinc bolt heads', (.28, .29, .26), .72, .44)
strap = simple('Weathered brown webbing', (.12, .065, .026), 0, .86)
olive = simple('Custom olive case', (.15, .18, .09), .22, .7)

def box(name, center, dims, mat, bevel=.005):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object; o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return own(o, name, mat, bevel)

def beam(name, a, b, width, mat, depth=None):
    a, b = Vector(a), Vector(b); delta = b - a
    o = box(name, (a + b) / 2, (width, depth or width, delta.length), mat, min(width * .14, .004))
    o.rotation_euler = delta.to_track_quat('Z', 'Y').to_euler()
    return o

def cylinder(name, a, b, radius, mat, vertices=16):
    a, b = Vector(a), Vector(b); delta = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=delta.length, location=(a+b)/2)
    o = bpy.context.object; o.rotation_euler = delta.to_track_quat('Z', 'Y').to_euler()
    own(o, name, mat)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o

def bolt(name, point, axis):
    p, n = Vector(point), Vector(axis)
    return cylinder(name, p, p+n*.008, .012, edge, 12)

inverse = source.matrix_world.inverted()
hits = []
def contact(origin, direction, label):
    world_origin, world_dir = Vector(origin), Vector(direction)
    ok, local, normal, face = source.ray_cast(inverse @ world_origin,
                                             (inverse.to_3x3() @ world_dir).normalized())
    assert ok, 'No source contact: ' + label
    p = source.matrix_world @ local
    hits.append(dict(label=label, point=list(p), face=int(face)))
    return p

def sidepoint(side, y, z, offset=.035):
    p = contact((side*3, y, z), (-side, 0, 0), 'side fitting')
    # Reject accidentally reaching the far side through an opening.
    assert p.x*side > .65
    return (p.x+side*offset, y, z)

def sideplate(side, y0, y1, z0, z1, name):
    corners = [sidepoint(side,y,z,.025) for y,z in [(y0,z0),(y1,z0),(y1,z1),(y0,z1)]]
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(corners, [], [(0,1,2,3)]); mesh.update()
    o = bpy.data.objects.new(name, mesh); active_collection.objects.link(o); o.data.materials.append(blue)
    mod = o.modifiers.new('Separate steel sheet', 'SOLIDIFY'); mod.thickness = .009
    mod = o.modifiers.new('Folded edge highlight', 'BEVEL'); mod.width = .004; mod.segments = 2
    for y in [y0+.06,y1-.06]:
        for z in [z0+.045,z1-.045]: bolt('Plate | visible fastener', sidepoint(side,y,z,.038),(side,0,0))
    for y in [y0+.08,y1-.08]:
        p = contact((side*3,y,(z0+z1)/2),(-side,0,0),'plate stand-off')
        beam('Plate | body stand-off',p,p+Vector((side*.028,0,0)),.027,steel)
    return o

for side in [-1,1]:
    sideplate(side,-1.78,-.64,.79,.99,'Cab door | separate blue steel plate')
    sideplate(side,-.59,.69,.50,.98,'Between axles | blue steel plate')
    sideplate(side,1.72,2.01,.68,.99,'Rear quarter | short blue steel plate')

active_collection = collections['02']
for side in [-1,1]:
    for y0,y1 in [(-.36,.55),(.68,1.59)]:
        for y in [y0,y1]:
            beam('Guard | upright frame',sidepoint(side,y,1.23,.055),sidepoint(side,y,1.72,.055),.027,steel)
        for z in [1.23,1.72]:
            beam('Guard | perimeter',sidepoint(side,y0,z,.055),sidepoint(side,y1,z,.055),.027,steel)
        for z in [1.34,1.48,1.61]:
            cylinder('Guard | coarse horizontal bar',sidepoint(side,y0,z,.064),sidepoint(side,y1,z,.064),.0125,steel)
        for y in [y0,y1]:
            for z in [1.23,1.72]:
                p=Vector(sidepoint(side,y,z,0)); q=Vector(sidepoint(side,y,z,.055))
                beam('Guard | contacting stand-off',p,q,.022,steel)
                bolt('Guard | attachment bolt',q,(side,0,0))

active_collection = collections['03']
for side in [-1,1]:
    for y in [-1.25,.1,1.40]:
        p=contact((side*.73,y,3),(0,0,-1),'rack roof foot')
        box('Rack | rubber foot pad',p+Vector((0,0,.006)),(.11,.14,.012),rubber,.004)
        beam('Rack | contacting gutter foot',p+Vector((0,0,.012)),(side*.76,y,2.02),.034,steel)
    beam('Rack | long lower rail',(side*.77,-1.43,2.03),(side*.77,1.65,2.03),.038,steel)
    beam('Rack | raised perimeter',(side*.77,-1.43,2.16),(side*.77,1.65,2.16),.027,steel)
    for y in [-1.43,-.50,.50,1.65]:
        beam('Rack | short upright',(side*.77,y,2.03),(side*.77,y,2.16),.024,steel)
for y in [-1.43,-1.05,-.65,-.25,.15,.55,.95,1.30,1.65]:
    beam('Rack | crossbar',(-.77,y,2.03),(.77,y,2.03),.035,steel)
for y in [-1.43,1.65]: beam('Rack | end rail',(-.77,y,2.16),(.77,y,2.16),.027,steel)

active_collection = collections['04']
cylinder('Awning | rolled heavy fabric',(-.90,-1.27,1.965),(-.90,1.44,1.965),.082,fabric,32)
for y in [-1.20,-.25,.65,1.35]:
    bpy.ops.mesh.primitive_torus_add(major_segments=20,minor_segments=8,location=(-.90,y,1.965),major_radius=.084,minor_radius=.009)
    o=bpy.context.object; o.rotation_euler.x=math.pi/2;own(o,'Awning | retention strap',strap)
    beam('Awning | mounting bracket',(-.77,y,2.04),(-.90,y,1.965),.025,steel)

active_collection = collections['05']
verts=[]
for x in [-.88,.88]:
    for j in range(13):
        t=j/12;verts.append((x,-2.47-.17*(2*t-1)**2,.15+.47*t))
faces=[(j,j+1,j+14,j+13) for j in range(12)]
mesh=bpy.data.meshes.new('Compact curved blade');mesh.from_pydata(verts,[],faces);mesh.update()
o=bpy.data.objects.new('Plow | original curved blue blade',mesh);active_collection.objects.link(o);mesh.materials.append(blue)
sol=o.modifiers.new('Blade steel thickness','SOLIDIFY');sol.thickness=.012
bev=o.modifiers.new('Worn blade edge bevel','BEVEL');bev.width=.004;bev.segments=2
for p in mesh.polygons:p.use_smooth=True
beam('Plow | replaceable rusty cutting strip',(-.90,-2.65,.16),(.90,-2.65,.16),.045,rust,depth=.018)
for x in [-.78,-.55,-.30,0,.30,.55,.78]: bolt('Plow | cutting-edge bolt',(x,-2.669,.17),(0,-1,0))
for x in [-.88,.88]:
    beam('Plow | upright side stiffener',(x,-2.64,.15),(x,-2.64,.62),.03,steel)
for x in [-.48,.48]:
    beam('Plow | separate chassis support',(x,-1.78,.29),(x,-2.52,.36),.06,steel)
    box('Plow | mounting plate',(x,-2.41,.36),(.16,.035,.16),steel)
    bolt('Plow | pivot pin',(x,-2.44,.36),(0,-1,0))

active_collection = collections['06']
prop_rows=[]
def prop(name, target, size, rotate=(0,0,0), center_z=False):
    existing=set(bpy.data.objects)
    gltf=next((assets/name).glob('*.gltf'))
    bpy.ops.import_scene.gltf(filepath=str(gltf))
    imported=[o for o in bpy.data.objects if o not in existing]
    root=bpy.data.objects.new('CC0 | '+name+' | editable mount',None);active_collection.objects.link(root)
    root.rotation_euler=rotate
    for o in imported:
        if not o.parent or o.parent not in imported: o.parent=root
        for c in list(o.users_collection):c.objects.unlink(o)
        active_collection.objects.link(o)
        o['source_url']='https://polyhaven.com/a/'+name;o['source_license']='CC0'
    bpy.context.view_layer.update()
    def bounds():
        pts=[o.matrix_world @ Vector(v) for o in imported if o.type=='MESH' for v in o.bound_box]
        return Vector([min(p[i] for p in pts) for i in range(3)]),Vector([max(p[i] for p in pts) for i in range(3)])
    lo,hi=bounds();factor=size/max(hi-lo);root.scale=(factor,)*3
    bpy.context.view_layer.update();lo,hi=bounds()
    anchor=(lo+hi)/2
    if not center_z:anchor.z=lo.z
    root.location=Vector(target)-anchor
    bpy.context.view_layer.update();lo,hi=bounds()
    prop_rows.append(dict(asset=name,root=root.name,bounds=[list(lo),list(hi)],scale=factor,objects=len(imported)))
    return root,lo,hi

gen,glo,ghi=prop('portable_generator',(.20,1.15,2.055),.68,(0,0,math.pi/2))
can,clo,chi=prop('metal_jerrycan_green',(-.42,.23,2.055),.49,(0,0,math.pi/2))
lpg,llo,lhi=prop('small_lpg_tank',(.40,.20,2.055),.43)
med,mlo,mhi=prop('medical_box',(.94,1.31,1.035),.48,(-math.pi/2,0,-math.pi/2),True)
for y in [1.12,1.50]:
    for z in [.88,1.15]:
        p=contact((3,y,z),(-1,0,0),'medical body mount')
        beam('Medical box | contacting side bracket',p,(mlo.x+.008,y,z),.028,steel)

# Real sources remain editable; separate trays and restraints visibly connect
# the roof load to rack crossbars rather than leaving loose props on the roof.
active_collection = collections['03']
for label,lo,hi in [('Generator',glo,ghi),('Jerrycan',clo,chi),('LPG',llo,lhi)]:
    center=(lo+hi)/2
    box(label+' | bolted support tray',(center.x,center.y,2.05),(hi.x-lo.x+.045,hi.y-lo.y+.045,.018),steel,.006)
    for x in [lo.x-.008,hi.x+.008]:
        for y in [lo.y-.008,hi.y+.008]:bolt(label+' | tray fastener',(x,y,2.061),(0,0,1))
for y in [glo.y+.08,ghi.y-.08]:
    beam('Generator | upper hold-down',(glo.x-.014,y,ghi.z+.009),(ghi.x+.014,y,ghi.z+.009),.025,strap,.012)
    for x in [glo.x-.014,ghi.x+.014]:
        beam('Generator | hold-down return',(x,y,2.06),(x,y,ghi.z+.009),.025,strap,.012)
z=(clo.z+chi.z)/2
for y in [clo.y-.008,chi.y+.008]:
    beam('Jerrycan | retaining belt',(clo.x-.008,y,z),(chi.x+.008,y,z),.03,strap,.012)
for x in [clo.x-.008,chi.x+.008]:
    beam('Jerrycan | retaining belt',(x,clo.y-.008,z),(x,chi.y+.008,z),.03,strap,.012)
    beam('Jerrycan | fixed cradle',(x,.23,2.06),(x,.23,z),.022,steel)
bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=(.40,.20,2.29),major_radius=.139,minor_radius=.008)
own(bpy.context.object,'LPG | retaining band',strap)
for x in [.255,.545]:beam('LPG | cradle upright',(x,.20,2.06),(x,.20,2.30),.018,steel)

active_collection = collections['07']
box('Custom cooler case | rounded body',(-.10,-.90,2.205),(1.05,.57,.29),olive,.045)
box('Custom cooler case | raised lid',(-.10,-.90,2.37),(1.08,.60,.055),olive,.025)
for x in [-.44,.24]:
    box('Case | brown tie-down',(x,-.90,2.407),(.035,.61,.014),strap,.003)
    for y in [-1.20,-.60]:
        beam('Case | tie-down vertical',(x,y,2.06),(x,y,2.40),.028,strap,.012)
        box('Case | metal clasp',(x,y,2.31),(.055,.018,.065),steel,.004)
for x in [-.55,.35]:
    box('Case | reinforced corner',(x,-1.20,2.19),(.11,.02,.16),steel,.008)
box('Compact antenna | square base',(-.57,-1.32,2.19),(.12,.12,.018),steel)
cylinder('Compact antenna | lower collar',(-.57,-1.32,2.19),(-.57,-1.32,2.25),.029,edge)
cylinder('Compact antenna | tubular body',(-.57,-1.32,2.24),(-.57,-1.32,2.50),.014,steel)
cylinder('Compact antenna | short tip',(-.57,-1.32,2.50),(-.57,-1.32,2.62),.004,steel,12)
for z in [2.24,2.255,2.27]:cylinder('Compact antenna | grip collar',(-.57,-1.32,z),(-.57,-1.32,z+.006),.022,edge)

assert signature(source)==before, 'Original source geometry/UVs/normals changed'
scene.name='T2 | Survival exterior | review v4'
scene['source_geometry_signature']=before
scene['scope']='Offline editable art proposal. Original wheels retained; no interior; no game tests or export.'
scene['credits']='TheoClarke T2 CC BY 4.0; Poly Haven CC0 props/materials; original adaptation hardware.'

active_collection=collections['90']
floor=simple('Studio | warm grey',(.095,.105,.115),0,.82)
ground=box('Studio floor',(0,0,-.06),(200,200,.10),floor,0)
ground.hide_set(True);ground.hide_select=True
world=bpy.data.worlds.new('T2 studio world');scene.world=world;world.use_nodes=True
next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs['Color'].default_value=(.38,.42,.49,1)
next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs['Strength'].default_value=.55
for name,position,power,size in [('Key',(-4,-5,7),1400,5),('Fill',(5,-1,5),900,4),('Rim',(0,5,6),1700,4)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    o=bpy.data.objects.new(name,data);active_collection.objects.link(o);o.location=position
    o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
for name,position,target,ortho in [('Front | survival overall',(6,-8,4.8),(0,-.15,1.25),6.8),
                                    ('Rear | medical and roof',(6,7,4.5),(0,.1,1.3),6.5),
                                    ('Roof | hardware detail',(4,-4,5.5),(0,0,2),4.8)]:
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=ortho
    o=bpy.data.objects.new(name,data);active_collection.objects.link(o);o.location=position
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
scene.camera=bpy.data.objects['Front | survival overall']
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=1500;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.shading.type='MATERIAL'
            space.region_3d.view_location=Vector((0,-.10,1.25));space.region_3d.view_distance=7
            space.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            space.clip_end=300
used_images={node.image for mat in bpy.data.materials if mat.use_nodes and mat.users
             for node in mat.node_tree.nodes if node.type=='TEX_IMAGE' and node.image}
for img in used_images:
    if not img.has_data:img.reload()
    assert len(img.pixels)>0,img.name
    img.pack()
    assert img.packed_file,img.name
scene['prop_fitting']=json.dumps(prop_rows)
report=dict(scope=scene['scope'],source_signature=before,source_preserved=True,props=prop_rows,
            source_contacts=hits,original_wheels=True,r15_archive_pending=True,satellite_selection_pending=True,
            adaptation_parts='Original plates, guards, rack, awning roll, blade, case and compact antenna; not extracted third-party models',
            collections={c.name:len(c.objects) for c in collections.values()})
(out/'review-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Survival_Review.blend'))
for name,filename in [('Front | survival overall','front.png'),('Rear | medical and roof','rear.png')]:
    scene.camera=bpy.data.objects[name];scene.render.filepath=str(out/filename)
    bpy.ops.render.render(write_still=True)
print('T2_REVIEW',json.dumps(dict(source_preserved=True,props=prop_rows,contacts=len(hits))))
