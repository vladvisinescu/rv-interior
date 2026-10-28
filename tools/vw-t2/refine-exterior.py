"""Incremental v11 survival finish: armor hardware, recovery points, rear work lamp.

Background Blender LIVE_CHECKPOINT.blend --python THIS -- ASSETS FRESH_OUTPUT
Preserves prior meshes/UVs/normals/poses. Art only; no game export or behavior.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

assets, out = map(lambda p: Path(p).resolve(), sys.argv[sys.argv.index('--')+1:])
assert not out.exists()
out.mkdir(parents=True)
scene = bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
input_file = bpy.data.filepath
collection = bpy.data.collections.new('09 | exterior finish | recovery and service hardware')
scene.collection.children.link(collection)
steel = bpy.data.materials['Blackened rack steel']
zinc = bpy.data.materials['Worn zinc bolt heads']
rubber = bpy.data.materials['Poly Haven CC0 | rubber_tiles']

def signature(o):
    return hashlib.sha256(repr((list(tuple(v.co) for v in o.data.vertices),
        list(tuple(p.vertices) for p in o.data.polygons),
        list(tuple(tuple(v.uv) for v in layer.data) for layer in o.data.uv_layers),
        list(tuple(n.vector) for n in o.data.corner_normals),
        list(tuple(r) for r in o.matrix_world))).encode()).hexdigest()

protected = {o.name: signature(o) for o in scene.objects if o.type == 'MESH'}

def simple(name, color, metal, rough):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value = (*color, 1)
    node.inputs['Metallic'].default_value = metal
    node.inputs['Roughness'].default_value = rough
    mat.diffuse_color = (*color, 1)
    return mat

cut_steel = simple('Finish | exposed cut steel', (.18, .205, .20), .8, .5)
red = simple('Finish | faded oxide red recovery hardware', (.28, .035, .018), .45, .57)
lens = simple('Finish | unlit warm work-lamp optics', (.64, .63, .48), .25, .27)
reflector = simple('Finish | work-lamp reflector', (.28, .30, .29), .85, .25)
# Small paint chips are shader variation, rather than thousands of tiny faces.
nodes, links = red.node_tree.nodes, red.node_tree.links
bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
noise = nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 95
ramp = nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = .35
ramp.color_ramp.elements[0].color = (.11, .115, .105, 1)
ramp.color_ramp.elements[1].position = .43
ramp.color_ramp.elements[1].color = (.28, .035, .018, 1)
links.new(noise.outputs['Fac'], ramp.inputs[0])
links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])

def own(o, name, material):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    collection.objects.link(o)
    o.name = name
    o.data.materials.clear(); o.data.materials.append(material)
    return o

def box(name, center, dims, material, bevel=.002):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object; o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    own(o, name, material)
    if bevel:
        modifier = o.modifiers.new('Small fabricated edge radius', 'BEVEL')
        modifier.width = bevel; modifier.segments = 2
        o.modifiers.new('Broad face normals', 'WEIGHTED_NORMAL')
    return o

def cylinder(name, a, b, radius, material, sides=16):
    a, b = Vector(a), Vector(b); delta = b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius,
                                      depth=delta.length, location=(a+b)/2)
    o = own(bpy.context.object, name, material)
    o.rotation_euler = delta.to_track_quat('Z', 'Y').to_euler()
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return o

def tube(name, points, radius, material, sides=10):
    path = [Vector(p) for p in points]; verts = []; faces = []
    for i, p in enumerate(path):
        tangent = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        ref = Vector((1,0,0)) if abs(tangent.x) < .9 else Vector((0,0,1))
        u = (ref-tangent*ref.dot(tangent)).normalized(); v = tangent.cross(u)
        for j in range(sides):
            angle = math.tau*j/sides
            verts.append(p+radius*(math.cos(angle)*u+math.sin(angle)*v))
    for i in range(len(path)-1):
        for j in range(sides):
            faces.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
    faces += [tuple(reversed(range(sides))),tuple((len(path)-1)*sides+j for j in range(sides))]
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(verts, [], faces); mesh.update()
    o = bpy.data.objects.new(name, mesh); collection.objects.link(o); mesh.materials.append(material)
    for p in mesh.polygons:
        p.use_smooth = len(p.vertices) == 4
    return o

bpy.context.view_layer.update()
dep = bpy.context.evaluated_depsgraph_get()
plates = [o for o in scene.objects if o.get('side_only')]
plate_trees=[]
for o in plates:
    evaluated=o.evaluated_get(dep);mesh=evaluated.to_mesh()
    tree=BVHTree.FromPolygons([evaluated.matrix_world@v.co for v in mesh.vertices],
                             [tuple(p.vertices) for p in mesh.polygons])
    plate_trees.append((o.name,tree))
    evaluated.to_mesh_clear()
def wall_hit(side, y, z):
    hits = []
    # Stable world-space BVHs avoid invalidated evaluated-object ray handles
    # while material slots and new objects are being added to the scene.
    for name,tree in plate_trees:
        p,n,face,distance=tree.ray_cast(Vector((side*3,y,z)),Vector((-side,0,0)))
        if p is not None:
            if p.x*side > .7:
                if n.x*side < 0: n=-n
                hits.append((p,n,name))
    assert hits,(side,y,z)
    return max(hits,key=lambda row:row[0].x*side)

# Expose only the thin cut rims. Original broad blue plate faces stay unchanged.
for plate in plates:
    plate.data.materials.append(cut_steel)
    solid = next(m for m in plate.modifiers if m.type == 'SOLIDIFY')
    solid.material_offset_rim = len(plate.data.materials)-1

# Washers sit on the actual evaluated surface, including steel thickness.
washers = []; washer_verts=[]; washer_faces=[]
fasteners = sorted((o for o in scene.objects if o.name.startswith('Side plating |')), key=lambda o:o.name)
for bolt in fasteners:
    points = [bolt.matrix_world@v.co for v in bolt.data.vertices]
    center = sum(points,Vector())/len(points); side = 1 if center.x > 0 else -1
    p,n,plate = wall_hit(side,center.y,center.z)
    u=Vector((0,1,0));u=(u-n*u.dot(n)).normalized();v=n.cross(u)
    base=len(washer_verts)
    for height in [0,.0025]:
        for radius in [.010,.0145]:
            for j in range(16):
                a=math.tau*j/16
                washer_verts.append(p+n*(height-.0003)+(u*math.cos(a)+v*math.sin(a))*radius)
    for j in range(16):
        k=(j+1)%16
        washer_faces += [(base+j,base+16+j,base+16+k,base+k),
                         (base+32+j,base+32+k,base+48+k,base+48+j),
                         (base+j,base+k,base+32+k,base+32+j),
                         (base+16+j,base+48+j,base+48+k,base+16+k)]
    washers.append(dict(bolt=bolt.name,point=list(p),normal=list(n),plate=plate))
mesh=bpy.data.meshes.new('All armor backing washers');mesh.from_pydata(washer_verts,[],[tuple(reversed(f)) for f in washer_faces]);mesh.update()
o=bpy.data.objects.new('Finish | armor fastener backing washers',mesh);collection.objects.link(o);mesh.materials.append(cut_steel)

# Small weathering decals conform to the steel instead of dirtying the whole van.
rust=simple('Finish | localized coarse rust bleed',(.15,.055,.02),.05,.9)
nodes,links=rust.node_tree.nodes,rust.node_tree.links
bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
coord=nodes.new('ShaderNodeTexCoord');scale=nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=7
links.new(coord.outputs['Object'],scale.inputs[0])
for suffix,socket in [('diff','Base Color'),('rough','Roughness'),('disp',None)]:
    path=assets/'rust_coarse_01'/('rust_coarse_01_'+suffix+'_2k.jpg')
    image=bpy.data.images.load(str(path),check_existing=True);image.pack()
    image.colorspace_settings.name='sRGB' if suffix=='diff' else 'Non-Color'
    tex=nodes.new('ShaderNodeTexImage');tex.image=image;tex.projection='BOX';tex.projection_blend=.15
    links.new(scale.outputs['Vector'],tex.inputs['Vector'])
    if socket:links.new(tex.outputs['Color'],bsdf.inputs[socket])
    else:
        bump=nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00025;bump.inputs['Strength'].default_value=.25
        links.new(tex.outputs['Color'],bump.inputs['Height']);links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
alpha=nodes.new('ShaderNodeAttribute');alpha.attribute_name='wear_opacity'
links.new(alpha.outputs['Fac'],bsdf.inputs['Alpha'])
verts=[];faces=[];opacity=[];decals=[]
for i,row in enumerate(washers):
    p=Vector(row['point'])
    # Sparse seams and a few top-edge fixings; leave equipment/door handles clear.
    if abs(p.y)>1.8 or not ((i%5==1 and p.z>1.2) or ('seam' in row['bolt'] and i%3==0)):
        continue
    if -1.04<p.y<-.44 and .98<p.z<1.15:
        continue  # Preserve both source handle apertures and their clear margins.
    side=1 if p.x>0 else -1;base=len(verts)
    cy=p.y;cz=p.z-.022
    # Concentric rings fade the decal naturally into the blue coating.
    q,n,owner=wall_hit(side,cy,cz)
    verts.append(q+n*.0005);opacity.append(.72)
    for ring,fade in [(.3,.74),(.65,.55),(1,0)]:
        for j in range(16):
            a=math.tau*j/16;ragged=1+.12*math.sin(j*2.7+i)
            y=cy+math.cos(a)*.015*ring*ragged
            z=cz+math.sin(a)*.038*ring*ragged
            q,n,owner=wall_hit(side,y,z)
            verts.append(q+n*.0005);opacity.append(fade)
    face_start=len(faces)
    for ring in range(3):
        for j in range(16):
            k=(j+1)%16
            if ring==0:
                faces.append((base,base+1+j,base+1+k))
            else:
                inner=base+1+(ring-1)*16;outer=inner+16
                faces.append((inner+j,outer+j,outer+k,inner+k))
    if side<0:
        faces[face_start:]=[tuple(reversed(f)) for f in faces[face_start:]]
    decals.append(dict(bolt=row['bolt'],center=[p.x,cy,cz]))
mesh=bpy.data.meshes.new('Sparse conforming corrosion stains');mesh.from_pydata(verts,[],faces);mesh.update()
attr=mesh.attributes.new('wear_opacity','FLOAT','POINT')
for item,value in zip(attr.data,opacity):item.value=value
o=bpy.data.objects.new('Finish | sparse rust at armor fixings',mesh);collection.objects.link(o);mesh.materials.append(rust)

# Two red bow shackles on steel lugs connected to existing bumper mounts.
recovery=[]
for x in [-.52,.52]:
    lug=box('Recovery | welded mount lug',(x,-2.25,.415),(.020,.142,.074),steel)
    cylinder('Recovery | shackle cross pin',(x-.064,-2.305,.410),(x+.064,-2.305,.410),.012,zinc)
    cylinder('Recovery | pin hex head',(x-.071,-2.305,.410),(x-.061,-2.305,.410),.018,red,6)
    path=[(x-.048,-2.305,.410),(x-.048,-2.305,.348)]
    for j in range(1,17):
        a=math.pi+math.pi*j/16
        path.append((x+math.cos(a)*.048,-2.305,.348+math.sin(a)*.048))
    path.append((x+.048,-2.305,.410))
    bow=tube('Recovery | faded red bow shackle',path,.010,red,12)
    recovery.append(dict(lug=lug.name,bow=bow.name,x=x,decorative=True))

# A rear-facing unlit service lamp, mounted to the rear rack rail.
box('Work light | rail clamp',(0,1.65,2.155),(.085,.045,.044),steel)
box('Work light | lower mounting neck',(0,1.704,2.138),(.045,.09,.025),steel)
box('Work light | cast housing',(0,1.738,2.175),(.220,.070,.105),steel,.008)
box('Work light | reflector face',(0,1.775,2.175),(.198,.006,.083),reflector,.004)
for x in [-.068,-.023,.023,.068]:
    for z in [2.154,2.196]:
        box('Work light | sealed unlit optic',(x,1.781,z),(.031,.009,.028),lens,.004)
box('Work light | top protective visor',(0,1.755,2.226),(.234,.110,.010),steel)
for z in [2.139,2.210]:
    tube('Work light | protective bar',[(-.109,1.765,z),(-.109,1.794,z),
                                       (.109,1.794,z),(.109,1.765,z)],.0035,steel,10)

# Recover the source roof's UV-connected semantic region before seating a gland.
source=next(o for o in scene.objects if o.get('source_creator')=='TheoClarke')
m=source.data;uv=m.uv_layers[0].data;parents=list(range(len(m.polygons)));edges={}
def find(i):
    while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
    return i
for poly in m.polygons:
    loops=list(poly.loop_indices)
    for a,b in zip(loops,loops[1:]+loops[:1]):
        edge=tuple(sorted([(m.loops[a].vertex_index,tuple(round(x,5) for x in uv[a].uv)),
                           (m.loops[b].vertex_index,tuple(round(x,5) for x in uv[b].uv))]))
        if edge in edges:parents[find(poly.index)]=find(edges[edge])
        else:edges[edge]=poly.index
groups={}
for poly in m.polygons:groups.setdefault(find(poly.index),[]).append(poly.index)
world=source.matrix_world;inv=world.inverted()
roof=[polys for polys in groups.values() if len(polys)==2816 and
      min((world@m.vertices[v].co).z for i in polys for v in m.polygons[i].vertices)>1.73]
assert len(roof)==1
ok,p,n,face=source.ray_cast(inv@Vector((.50,1.54,3)),(inv.to_3x3()@Vector((0,0,-1))).normalized())
assert ok and face in roof[0]
p=world@p;n=(inv.transposed().to_3x3()@n).normalized()
gland=cylinder('Work light | sealed roof cable entry',p-n*.004,p+n*.018,.015,rubber)
cable=[(0,1.71,2.145),(.08,1.71,2.09),(.14,1.68,2.035),(.50,1.68,2.035),
       (.50,1.54,2.035),list(p+n*.013),list(p-n*.004)]
cable_obj=tube('Work light | secured power cable',cable,.004,rubber,8)
for x in [.22,.43]:
    box('Work light | cable retaining clip',(x,1.675,2.035),(.012,.050,.035),steel,.001)
box('Work light | cable saddle rail tie',(.56,1.54,2.032),(.13,.018,.018),steel,.001)
box('Work light | entry cable saddle',(.5,1.54,2.032),(.018,.030,.026),steel,.001)

for name,digest in protected.items():
    assert signature(bpy.data.objects[name])==digest,name
scene.name='T2 | Recovery and exterior finish | review v11'
scene['latest_direction']='Exterior finish: sparse coarse rust, armor washers/cut rims, front recovery shackles, rear work lamp with secured cable.'
scene.camera=bpy.data.objects['Front | survival overall']
report=dict(scope='Editable Blender exterior refinement only; hardware and work lamp are decorative',
            input=input_file,protected_prior_meshes=len(protected),washers=washers,
            localized_rust_decals=decals,cut_rim_plate_count=len(plates),recovery_points=recovery,
            work_light=dict(optics=8,emission=False,cable=cable_obj.name,cable_path=cable,
                            roof_gland=gland.name,roof_point=list(p),roof_normal=list(n),
                            source_face=face,verified_solid_roof=True),
            authoring_materials_only=True,game_export=False,game_testing=False)
(out/'exterior-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Survival_Review.blend'))
for cam,filename in [('Front | survival overall','front.png'),('Rear | medical and roof','rear.png'),
                     ('Electrical boxes | left side detail','finish-detail.png')]:
    scene.camera=bpy.data.objects[cam];scene.render.filepath=str(out/filename)
    bpy.ops.render.render(write_still=True)
print('T2_EXTERIOR_FINISH',json.dumps(dict(protected=len(protected),washers=len(washers),rust_decals=len(decals))))
