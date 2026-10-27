"""Add coarse wraparound steel windshield guards to four armored review models.

Blender --background GALLERY.blend --python THIS -- FRESH_DIRECTORY [--horizontal-bars 3]
Preserves the source gallery/masters and all existing objects. Blender review
only: no native asset export, registration, protection rules or deployment.
"""
from pathlib import Path
import array,hashlib,json,math,sys
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

assert bpy.app.background
source=Path(bpy.data.filepath);source_sha=hashlib.sha256(source.read_bytes()).hexdigest()
args=sys.argv[sys.argv.index('--')+1:]
horizontal=int(args[args.index('--horizontal-bars')+1]) if '--horizontal-bars' in args else 0
assert 0<=horizontal<=3
out=Path(args[0]).resolve();assert not out.exists();out.mkdir(parents=True)
scene=bpy.context.scene;assert scene.name=='Nomad | All Eight Variants'
collections=[c for c in scene.collection.children if ' | ' in c.name]
assert len(collections)==8 and sum('Armored' in c.name for c in collections)==4
assert not any(o.get('nomad_windshield_guard') for o in scene.objects),'Use the preserved pre-guard gallery'

def original_signature():
    h=hashlib.sha256()
    for o in sorted(original,key=lambda o:o.name):
        h.update(str((o.name,o.type,o.parent.name if o.parent else None,tuple(v for row in o.matrix_basis for v in row))).encode())
        if o.type=='MESH':
            for seq,prop,count,code in ((o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i')):
                values=array.array(code,[0])*(len(seq)*count);seq.foreach_get(prop,values);h.update(values.tobytes())
            h.update(str([(p.loop_start,p.loop_total,p.material_index) for p in o.data.polygons]).encode())
            h.update(str([m.name if m else None for m in o.data.materials]).encode())
    return h.hexdigest()

original=list(scene.objects);before=original_signature()
steel=bpy.data.materials.new('Nomad | weathered steel windshield bars');steel.use_nodes=True
steel.diffuse_color=(.105,.12,.115,1)
bs=next(n for n in steel.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=steel.diffuse_color;bs.inputs['Metallic'].default_value=.7;bs.inputs['Roughness'].default_value=.52
records=[]

def mesh(name,verts,faces,mat,bevel=0):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
    bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
    ob=bpy.data.objects.new(name,data);col.objects.link(ob);ob.parent=assembly;data.materials.append(mat)
    ob['nomad_windshield_guard']=True;ob['native_owner_pending']='fixed_cab';ob['review_only']=True
    if bevel:
        mod=ob.modifiers.new('Small steel edge return','BEVEL');mod.width=bevel;mod.segments=2
    added.append(ob);return ob

def box(name,center,size,mat=steel):
    c=Vector(center);d=Vector(size)/2
    verts=[c+Vector((sx*d.x,sy*d.y,sz*d.z)) for sx,sy,sz in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
    return mesh(name,verts,[(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)],mat,.002)

def offset_path(path,distance):
    normals=[Vector((-(b-a).y,(b-a).x)).normalized() for a,b in zip(path,path[1:])]
    result=[]
    for i,p in enumerate(path):
        n=normals[0] if i==0 else normals[-1] if i==len(path)-1 else (normals[i-1]+normals[i]).normalized()
        divisor=1 if i in (0,len(path)-1) else n.dot(normals[i-1])
        result.append(p+n*(distance/divisor))
    return result

def rail(z,half_width=.019,half_height=.018,offset=.105,name='continuous bent steel rail'):
    outer=offset_path(path,offset+half_width);inner=offset_path(path,offset-half_width);verts=[]
    for a,b in zip(outer,inner):verts += [(a.x,a.y,z-half_height),(b.x,b.y,z-half_height),(b.x,b.y,z+half_height),(a.x,a.y,z+half_height)]
    faces=[(0,3,2,1),tuple(range(len(verts)-4,len(verts)))]
    for i in range(len(path)-1):
        for j in range(4):faces.append((i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j))
    return mesh('Windshield guard | '+name,verts,faces,steel,.002)

def bolt(center,axis,mat):
    c=Vector(center);n=Vector(axis).normalized();u=n.cross(Vector((0,0,1))).normalized();v=n.cross(u);verts=[]
    for end in (-.003,.003):
        verts += [c+n*end+.012*(u*math.cos(i*math.tau/8)+v*math.sin(i*math.tau/8)) for i in range(8)]
    faces=[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
    return mesh('Windshield guard | mounting bolt',verts,faces,mat)

for col in collections:
    if 'Armored' not in col.name:continue
    root=next(o for o in col.all_objects if not o.parent);pane=next(o for o in col.all_objects if 'Single continuous wraparound windshield' in o.name)
    matrix=root.matrix_world.inverted()@pane.matrix_world;points=[matrix@v.co for v in pane.data.vertices]
    assert len(points)==20
    path=[Vector((p.x,p.y)) for p in points[:10]];front=max(p.y for p in path)
    low=min(p.z for p in points)-.04;high=max(p.z for p in points)+.04
    assembly=bpy.data.objects.new('Windshield guard | '+col.name,None);col.objects.link(assembly);assembly.parent=root
    assembly['nomad_windshield_guard']=True;assembly['review_only']=True
    added=[];rail(low);rail(high)
    for i in range(1,horizontal+1):
        # Crossbars sit slightly forward of the uprights as welded lap joints;
        # avoid coplanar surfaces at their intersections.
        rail(low+(high-low)*i/(horizontal+1),.0175,.012,.115,'intermediate horizontal steel bar')
    for x in (-.72,-.36,0,.36,.72):box('Windshield guard | front steel bar',(x,front+.105,(low+high)/2),(.028,.035,high-low-.036))
    for side in (-1,1):
        for f in (0,.36,.72):
            y=path[0].y+(path[1].y-path[0].y)*f
            box('Windshield guard | side steel bar',(side*(abs(path[0].x)+.105),y,(low+high)/2),(.035,.028,high-low-.036))
        p=offset_path(path,.105)[2 if side<0 else 7]
        box('Windshield guard | corner steel bar',(p.x,p.y,(low+high)/2),(.03,.03,high-low-.036))
    zinc=next((m for o in col.all_objects if o.type=='MESH' for m in o.data.materials if m and m.name.startswith('Zinc fasteners')),steel)
    for z in (low,high):
        for x in (-.84,.84):
            box('Windshield guard | frame mounting foot',(x,front+.012,z),(.075,.016,.065))
            box('Windshield guard | front stand-off',(x,front+.061,z),(.036,.098,.036))
            bolt((x,front+.127,z),(0,1,0),zinc)
        for side in (-1,1):
            x=abs(path[0].x);y=path[0].y
            box('Windshield guard | side frame mounting foot',(side*(x+.012),y,z),(.016,.075,.065))
            box('Windshield guard | side stand-off',(side*(x+.061),y,z),(.098,.036,.036))
            bolt((side*(x+.127),y,z),(side,0,0),zinc)
    glass=BVHTree.FromPolygons(points,[list(p.vertices) for p in pane.data.polygons],all_triangles=False)
    for ob in added:
        guard=BVHTree.FromPolygons([v.co for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons],all_triangles=False)
        assert not guard.overlap(glass),(col.name,ob.name,'glass intersection')
    records.append(dict(collection=col.name,root=root.name,steel_posts=13,continuous_rails=2,horizontal_bars=horizontal,
        horizontal_clear_gap_m=(high-low)/(horizontal+1)-.024 if horizontal else None,frame_mounts=8,
        added_meshes=len(added),added_raw_triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in added),
        front_y=front,stand_off_m=.105,front_bar_width_m=.028,front_clear_gap_m=.332,glass_intersections=0))

bpy.context.view_layer.update();assert original_signature()==before,'An existing object changed'
assert hashlib.sha256(source.read_bytes()).hexdigest()==source_sha
overview=scene.camera;resolution=(scene.render.resolution_x,scene.render.resolution_y);original_path=scene.render.filepath
details=[]
for family,index in [('Compact',0),('Larger',2)]:
    root=bpy.data.objects[records[index]['root']];front=records[index]['front_y']
    target=root.matrix_world@Vector((0,front-.3,1.9))
    data=bpy.data.cameras.new('Windshield bars | '+family+' close')
    assert 'ORTHO' in {i.identifier for i in data.bl_rna.properties['type'].enum_items}
    data.type='ORTHO';data.ortho_scale=4.5
    camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);camera.location=target+Vector((3.4,6,2.4));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera=camera;scene.render.resolution_x=1500;scene.render.resolution_y=1100
    old_hidden={c:c.hide_render for c in collections}
    for c in collections:c.hide_render=c.name!=records[index]['collection']
    scene.render.filepath=str(out/(family.lower()+'-windshield-bars.png'));bpy.ops.render.render(write_still=True)
    for c,hidden in old_hidden.items():c.hide_render=hidden
    details.append(camera.name)
scene.camera=overview;scene.render.resolution_x,scene.render.resolution_y=resolution
scene.render.filepath=str(out/'all-eight-windshield-bars.png');bpy.ops.render.render(write_still=True)
scene.render.filepath=original_path
file=out/'Nomad_All_Eight_Windshield_Bars.blend';bpy.ops.wm.save_as_mainfile(filepath=str(file))
(out/'windshield-bars-manifest.json').write_text(json.dumps(dict(source=str(source),source_sha256=source_sha,file=str(file),
    file_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),scope='Blender-only armored windshield guard review; native integration pending',
    original_objects=len(original),original_signature=before,all_original_objects_unchanged=True,base_variants_unchanged=True,
    variants=records,detail_cameras=details),indent=2)+'\n')
print('PASS four armored guards; all eight variants retained; original geometry/materials/poses preserved; no glass intersections')
