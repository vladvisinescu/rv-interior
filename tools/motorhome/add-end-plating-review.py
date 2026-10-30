"""Derive a fresh all-eight Nomad plating review; preserve source and native payload.

Background Blender review-v3.blend --python THIS -- FRESH_OUTPUT
"""
from pathlib import Path
import array, hashlib, json, math, sys
import bpy, bmesh
from mathutils import Vector

assert bpy.app.background
source=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source_sha=sha(source)
assert source_sha=='7555890e1e6478de81dc5e2497393608cd3fd08b024b8dd386e578f7fbe89c1c'
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not out.exists();out.mkdir(parents=True)
scene=bpy.context.scene
assert scene.name=='Nomad | All Eight Variants'
original=list(scene.objects)
def signature():
 h=hashlib.sha256()
 for o in sorted(original,key=lambda o:o.name):
  h.update(str((o.name,o.type,o.parent.name if o.parent else None,tuple(v for r in o.matrix_basis for v in r))).encode())
  if o.type=='MESH':
   coords=array.array('f',[0])*(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',coords);h.update(coords.tobytes())
   h.update(str([(p.vertices[:],p.material_index) for p in o.data.polygons]).encode())
   h.update(str([m.name if m else None for m in o.data.materials]).encode())
 return h.hexdigest()
before=signature();records=[]

def bounds(obj):
 pts=[root.matrix_world.inverted()@obj.matrix_world@Vector(v) for v in obj.bound_box]
 return ([min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)])

def mesh(name,verts,faces,mat,parent=None,bevel=.0015):
 data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
 bm=bmesh.new();bm.from_mesh(data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
 ob=bpy.data.objects.new('End plating | '+name,data);col.objects.link(ob)
 ob.parent=parent or root
 if parent:ob.matrix_parent_inverse=parent.matrix_world.inverted()@root.matrix_world
 data.materials.append(mat);ob['nomad_end_plating']=True;ob['review_only']=True
 ob['door_group']='rear' if parent else 'fixed'
 if bevel:
  mod=ob.modifiers.new('Steel edge bevel','BEVEL');mod.width=bevel;mod.segments=1
 added.append(ob);return ob

def panel(name,x0,x1,z0,z1,y0,y1,holes=(),parent=None):
 # A single welded sheet with real apertures and no internal cell walls.
 xs=sorted(set([x0,x1]+[max(x0,min(x1,v)) for h in holes for v in h[:2]]))
 zs=sorted(set([z0,z1]+[max(z0,min(z1,v)) for h in holes for v in h[2:]]))
 cells=set()
 for i in range(len(xs)-1):
  for j in range(len(zs)-1):
   x=(xs[i]+xs[i+1])/2;z=(zs[j]+zs[j+1])/2
   if not any(a<x<b and c<z<d for a,b,c,d in holes):cells.add((i,j))
 verts=[];faces=[]
 for i,j in sorted(cells):
  a,b=xs[i:i+2];c,d=zs[j:j+2];k=len(verts)
  verts.extend([(a,y0,c),(b,y0,c),(b,y0,d),(a,y0,d),(a,y1,c),(b,y1,c),(b,y1,d),(a,y1,d)])
  faces.extend([(k,k+1,k+2,k+3),(k+7,k+6,k+5,k+4)])
  for neighbor,face in [((i,j-1),(0,4,5,1)),((i+1,j),(1,5,6,2)),((i,j+1),(2,6,7,3)),((i-1,j),(3,7,4,0))]:
   if neighbor not in cells:faces.append(tuple(k+n for n in face))
 return mesh(name,verts,faces,steel,parent)

def box(name,center,size,mat,parent=None,bevel=.001):
 c=Vector(center);d=Vector(size)/2
 verts=[c+Vector((x*d.x,y*d.y,z*d.z)) for x,y,z in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
 return mesh(name,verts,[(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)],mat,parent,bevel)

def bolt(x,y,z,parent=None,axis=1):
 verts=[];r=.010
 for t in (-.0025,.0025):
  for i in range(6):
   a=i*math.tau/6
   verts.append((x+r*math.cos(a),y+t,z+r*math.sin(a)) if axis==1 else (x+t,y+r*math.cos(a),z+r*math.sin(a)))
 faces=[tuple(range(5,-1,-1)),tuple(range(6,12))]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
 return mesh('hex fastener',verts,faces,zinc,parent,0)

for col in list(scene.collection.children):
 if 'Armored' not in col.name:continue
 root=next(o for o in col.all_objects if not o.parent)
 steel=next(m for o in col.all_objects if o.type=='MESH' and o.name.startswith('Fitted lower armor') for m in o.data.materials)
 zinc=next(m for o in col.all_objects if o.type=='MESH' for m in o.data.materials if m and m.name.startswith('Zinc fasteners'))
 shell=[o for o in col.all_objects if o.name.startswith('Front/rear lower body')]
 front=max(max(bounds(o)[1][1] for o in shell),0)
 rear=min(bounds(o)[0][1] for o in shell)
 door=next(o for o in col.all_objects if o.get('model_role')=='door_skin' and o.get('door_group')=='rear')
 hinge=door.parent;door_y=bounds(door)[0][1]
 added=[]
 # Match lower flank armour. Front top reaches lamp-bezel height while retaining stripe.
 holes=[(-.615,.615,.716,1.20)]
 for side in (-1,1):
  holes += [(side*.86-.147,side*.86+.147,.798,1.102),(side*.88-.083,side*.88+.083,.673,.737)]
 panel('front folded sheet',-1.092,1.092,.638,1.11,front+.003,front+.018,holes)
 for s in (-1,1):
  for x,z in [(s*1.055,.68),(s*1.055,1.065),(s*.656,.68),(s*.656,1.065)]:bolt(x,front+.022,z)
 for x in (-.40,0,.40):bolt(x,front+.022,.673)
 # Rear fixed cheeks leave the original door jamb and hinge clear.
 for s in (-1,1):
  x0,x1=sorted((s*.363,s*1.092))
  relief=[(.766,.834,.835,.925),(1.006,1.074,.835,.925)] if s>0 else []
  panel('rear fixed cheek',x0,x1,.638,1.03,rear-.015,rear-.001,relief)
  for x in (s*.405,s*.70,s*1.05):
   for z in (.68,.985):bolt(x,rear-.019,z)
 # Door plate has its own parent, not the fixed body. Bottom stays above threshold.
 panel('rear door moving plate',-.309,.309,.665,1.03,door_y-.012,door_y-.001,[(-.34,-.267,.863,.997)],hinge)
 for x,z in [(-.26,.704),(.26,.704),(-.24,.99),(.26,.99)]:bolt(x,door_y-.016,z,hinge)
 # Short folded returns wrap the nose/rear corners; side coverage is bounded by actual shell.
 side_panels=[o for o in col.all_objects if o.name.startswith('Lower body panel')]
 for s in (-1,1):
  for end,y in [('front',front),('rear',rear)]:
   candidates=[]
   for o in side_panels:
    lo,hi=bounds(o)
    if lo[0]*s>0 and ((hi[1]>front-.18) if end=='front' else (lo[1]<rear+.18)):candidates.append((lo,hi))
   if not candidates:continue
   lo,hi=candidates[0]
   a,b=(max(lo[1]+.025,y-.20),y+.012) if end=='front' else (y-.012,min(hi[1]-.025,y+.20))
   if b-a<.02:continue
   box(end+' corner return',(s*1.087,(a+b)/2,.835),(.016,b-a,.39),steel)
   for z in (.68,.98):bolt(s*1.099,(a+b)/2,z,axis=0)
 records.append(dict(collection=col.name,added_meshes=len(added),front_body_y=front,rear_body_y=rear,rear_door_parent=hinge.name,original_fittings_unchanged=True,
  added_raw_triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in added)))
assert len(records)==4 and signature()==before
# Simple renderer checks: manifold sheets, correct door ownership, source preservation.
for o in scene.objects:
 if not o.get('nomad_end_plating') or o.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(o.data)
 assert all(e.is_manifold for e in bm.edges),(o.name,'non-manifold')
 assert all(f.calc_area()>1e-10 for f in bm.faces),(o.name,'degenerate')
 bm.free()
assert sha(source)==source_sha
studio=bpy.data.collections['00 Gallery studio and labels']
# Review cameras isolate one model each; keep gallery and all eight source poses intact.
def camera(name,col_name,offset):
 root=bpy.data.objects[col_name+' | MOVE ENTIRE VEHICLE']
 target=root.matrix_world@Vector((0,0,1.42))
 data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=7.65
 ob=bpy.data.objects.new(name,data);studio.objects.link(ob)
 ob.location=target+Vector(offset);ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler();return ob
cams=[camera('Plating | Compact front','03 Compact | Ivory Armored',(7,10,5.5)),camera('Plating | Compact rear','03 Compact | Ivory Armored',(-7,-10,5.5)),camera('Plating | Larger front','07 Larger | Ivory Armored',(8,12,6)),camera('Plating | Larger rear','07 Larger | Ivory Armored',(-8,-12,6))]
scene.render.resolution_x=1400;scene.render.resolution_y=1050;scene.render.resolution_percentage=100
scene.camera=cams[0]
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.region_3d.view_camera_zoom=12
scene['end_plating_scope']='Four armored Nomads: additive front/rear lower steel; original fittings and all eight source poses preserved. Review only.'
file=out/'Nomad_End_Plating_Review.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(file))
(out/'manifest.json').write_text(json.dumps(dict(source=str(source),source_sha256=source_sha,file=str(file),file_sha256=sha(file),original_objects=len(original),original_signature=before,original_objects_unchanged=True,variants=records,checks=['original signature','source SHA','manifold closed new meshes','rear plate parent'],native_export=False),indent=2)+'\n')
for cam,col_name,label in [(cams[0],'03 Compact | Ivory Armored','compact-front'),(cams[1],'03 Compact | Ivory Armored','compact-rear'),(cams[2],'07 Larger | Ivory Armored','larger-front'),(cams[3],'07 Larger | Ivory Armored','larger-rear')]:
 for c in scene.collection.children:
  if ' | ' in c.name:c.hide_render=c.name!=col_name
 # Hide gallery text to keep neighboring labels out of the preview.
 for o in studio.objects:
  if o.type=='FONT':o.hide_render=True
 scene.camera=cam;scene.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
print('PASS front/rear plating review saved; four renders; original geometry/materials/poses unchanged',flush=True)
