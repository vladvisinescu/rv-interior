"""Original truck-style roof lamp array for the armoured Cortado Blender study."""
import bpy,bmesh,math,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
assert s.get('armour_tall_plough_v2') and not s.get('armour_roof_lights_v3')
assert 'TALL_PLOUGH_v2' in bpy.data.filepath,'Use the tall-plough review'
root=s.objects['Nightcap preview | 65 Cortado Nightcap']
source=bpy.data.filepath
def signature(o):
    row=[o.type,[list(r) for r in o.matrix_world],o.parent.name if o.parent else None]
    if o.type=='MESH':row += [[list(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons]]
    elif o.type=='CURVE':row += [[[list(p.co) for p in sp.points] for sp in o.data.splines]]
    n=14695981039346656037
    for b in json.dumps(row,sort_keys=True).encode():n=((n^b)*1099511628211)&0xffffffffffffffff
    return str(n)
before={o.name:signature(o) for o in root.children_recursive}
P='Roof lamps v3 | '
col=bpy.data.collections.new('Cortado v3 | Truck roof spotlights');s.collection.children.link(col)
def mat(name,rgb,metal=.3,rough=.5):
    m=bpy.data.materials.new(P+name);m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    m.diffuse_color=(*rgb,1);return m
steel=mat('Graphite housings',(.045,.055,.065),.55,.55)
silver=mat('Satin silver rims',(.42,.45,.47),.8,.32)
lens=mat('Warm clear lenses',(.82,.76,.57),.15,.24)
rubber=mat('Seals and cable',(.018,.022,.025),0,.8)
def mesh(name,vs,fs,material,bevel=0):
    me=bpy.data.meshes.new(P+name);me.from_pydata(vs,[],fs);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-8);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(P+name,me);col.objects.link(o);o.parent=root
    o.matrix_parent_inverse=root.matrix_world.inverted();me.materials.append(material)
    if bevel:
        m=o.modifiers.new('Formed edges','BEVEL');m.width=bevel;m.segments=2
    o['assembly']='Forward roof lamp array';o['design_only']=True;return o
def box(name,c,d,m):
    c=Vector(c);dx,dy,dz=[x/2 for x in d]
    vs=[tuple(c+Vector((x*dx,y*dy,z*dz))) for x,y,z in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
    return mesh(name,vs,[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],m,.003)
axis=Vector((0,-math.cos(math.radians(8)),-math.sin(math.radians(8))))
u=Vector((1,0,0));v=axis.cross(u).normalized()
def lathe(name,center,profile,material):
    center=Vector(center);vs=[];rings=[]
    for radius,d in profile:
        if radius==0:
            rings.append([len(vs)]);vs.append(tuple(center+axis*d))
        else:
            ids=[]
            for i in range(24):
                ids.append(len(vs));vs.append(tuple(center+axis*d+(u*math.cos(i*math.tau/24)+v*math.sin(i*math.tau/24))*radius))
            rings.append(ids)
    fs=[]
    for a,b in zip(rings,rings[1:]):
        for i in range(24):
            j=(i+1)%24
            if len(a)==1:fs.append((a[0],b[j],b[i]))
            elif len(b)==1:fs.append((a[i],a[j],b[0]))
            else:fs.append((a[i],a[j],b[j],b[i]))
    return mesh(name,vs,fs,material)
roof=s.objects['Nightcap preview | Crowned roof and rounded shoulders']
e=roof.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh()
roof_tree=BVHTree.FromPolygons([e.matrix_world@p.co for p in me.vertices],[tuple(f.vertices) for f in me.polygons]);e.to_mesh_clear()
def roof_hit(x,y):
    hit=roof_tree.ray_cast(Vector((x,y,3.2)),Vector((0,0,-1)),2)[0]
    assert hit is not None
    return hit.z
feet=[]
for i,x in enumerate((-.9,-.3,.3,.9)):
    # Each bearing pad follows the actual crown at all four lower corners.
    corners=[(x+dx,-2.25+dy) for dx,dy in [(-.045,-.055),(.045,-.055),(.045,.055),(-.045,.055)]]
    vs=[(xx,yy,roof_hit(xx,yy)+off) for off in (.001,.017) for xx,yy in corners]
    mesh('Roof bearing pad '+str(i),vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],rubber)
    bottom=max(roof_hit(xx,yy) for xx,yy in corners)+.014
    box('Bar standoff '+str(i),(x,-2.25,(bottom+2.32)/2),(.045,.05,2.32-bottom),steel)
    feet.append({'x':x,'roof_z_m':roof_hit(x,-2.25),'top_m':2.32})
box('Continuous mounting rail',(0,-2.25,2.335),(2.16,.075,.055),steel)
centres=[]
for i,x in enumerate((-.94,-.564,-.188,.188,.564,.94)):
    c=(x,-2.27,2.51);centres.append(c)
    box('Lamp saddle '+str(i),(x,-2.25,2.373),(.285,.075,.022),silver)
    for side in (-1,1):
        box('Lamp yoke '+str(i)+' '+str(side),(x+side*.132,-2.25,2.437),(.018,.065,.15),steel)
    lathe('Lamp housing '+str(i),c,[(0,-.09),(.085,-.09),(.12,-.045),(.12,.05),(.106,.058),(.106,-.045),(0,-.045)],steel)
    lathe('Reflector bowl '+str(i),c,[(0,-.042),(.03,-.037),(.075,0),(.103,.046),(.103,.049),(.075,.003),(.03,-.034),(0,-.039)],silver)
    lathe('Silver retaining ring '+str(i),c,[(.105,.052),(.122,.052),(.122,.068),(.105,.068),(.105,.052)],silver)
    lathe('Lamp lens '+str(i),c,[(0,.063),(.104,.063),(.104,.067),(0,.067)],lens)
    # A broad central guard is readable at game scale; there is no fine wire grid.
    box('Lens guard '+str(i),(x,-2.352,2.50),(.018,.014,.19),steel)
    ld=bpy.data.lights.new(P+'Forward spotlight '+str(i),'SPOT');ld.energy=400
    ld.color=(1,.89,.70);ld.spot_size=math.radians(35);ld.spot_blend=.45;ld.shadow_soft_size=.045
    light=bpy.data.objects.new(P+'Forward spotlight '+str(i),ld);col.objects.link(light);light.parent=root
    light.location=Vector(c)+axis*.082;light.rotation_euler=axis.to_track_quat('-Z','Y').to_euler()
# Weatherproof feed, routed behind the rail to a sealed roof gland.
cv=bpy.data.curves.new(P+'Lamp feed conduit','CURVE');cv.dimensions='3D';cv.bevel_depth=.006;cv.bevel_resolution=1;cv.use_fill_caps=True
sp=cv.splines.new('POLY');coords=[(.98,-2.21,2.33),(.98,-2.12,2.31),(.98,-2.06,roof_hit(.98,-2.06)+.025)]
sp.points.add(len(coords)-1)
for p,co in zip(sp.points,coords):p.co=(*co,1)
o=bpy.data.objects.new(P+'Weatherproof feed',cv);col.objects.link(o);o.parent=root;cv.materials.append(rubber)
box('Sealed cable gland',(.98,-2.06,roof_hit(.98,-2.06)+.02),(.04,.04,.025),rubber)
bpy.context.view_layer.update()
changed=[n for n,fp in before.items() if signature(s.objects[n])!=fp]
assert not changed,changed
health={}
for o in col.objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data)
    issues={'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'degenerate_faces':sum(f.calc_area()<1e-10 for f in bm.faces)}
    bm.free()
    if any(issues.values()):health[o.name]=issues
assert not health,health
blade=s.objects['Armour v1 | Curved shallow V blade']
e=blade.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();blade_tree=BVHTree.FromPolygons([e.matrix_world@p.co for p in me.vertices],[tuple(f.vertices) for f in me.polygons]);e.to_mesh_clear()
assert all(blade_tree.ray_cast(Vector(c)+axis*.082,axis,5)[0] is None for c in centres)
s.name='Cortado | Tall plough and roof spotlights v3'
s['armour_roof_lights_v3']=True;s['armour_roof_lights_source']=source
s['armour_status']='BLENDER REVIEW v3: six truck-style roof spotlights; no native fitting'
report={'source':source,'lamp_count':6,'lamp_centres_m':centres,'aim_down_degrees':8,
 'roof_bearings':feet,'prior_objects_preserved':len(before),'changed_prior_geometry':changed,
 'mesh_health_issues':health,'forward_central_rays_clear_blade':True,'blender_spotlights':6,
 'native_vehicle_light_bindings_implemented':False,'game_exported':False,'game_deployed':False}
bpy.ops.wm.save_as_mainfile(filepath='/Users/visinescu/Zomboid/mods/RVInteriorRepair/.local/cortado-armour-study-20261026/v3/Cortado_Pewter_ROOF_LIGHTS_v3.blend')
print('ROOF_LIGHTS '+json.dumps(report,sort_keys=True))
