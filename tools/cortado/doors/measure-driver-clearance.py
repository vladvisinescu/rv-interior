"""Background-only source aperture and rigid-driver-door sweep measurements.

Uses the same source provenance and partition rules as the staged exact-UV split.
No source master, payload, save or live scene is written.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,math
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon, intersect_ray_tri

assert bpy.app.background
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'.local/cortado-driver-door-v1'
report=json.loads((OUT/'nightcap-prototype/manifest.json').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='f5e08c50a2ac8ae2290b8bd2fe81714a5eb38ddc870fc79901d221863a5e7672'
root=bpy.data.objects['65 Cortado Nightcap']
objects=[o for o in root.children_recursive if o.type in ('MESH','CURVE','FONT')]
for o in objects:
 for m in o.modifiers:
  if m.type=='BEVEL':
   m.segments={'Crowned roof and rounded shoulders':3,'Projecting front brow':4}.get(o.name,1)
   if 'tire tread' in o.name or max(o.dimensions)<.05:m.show_viewport=m.show_render=False
 if o.type=='CURVE':o.data.bevel_resolution=0;o.data.resolution_u=2
 if o.type=='FONT':o.data.resolution_u=3;o.data.bevel_resolution=0
moving_names=set(report['moving_objects']);spanning=set(report['spanning_objects'])
deps=bpy.context.evaluated_depsgraph_get()
cut=-1.2317

def clip(poly,inside):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  aa,bb=inside(a.y),inside(b.y)
  if aa:out.append(a)
  if aa!=bb:out.append(a.lerp(b,(cut-a.y)/(b.y-a.y)))
 return out

def bvh(polys):
 verts=[];faces=[]
 for poly in polys:
  if len(poly)<3:continue
  ids=list(range(len(verts),len(verts)+len(poly)));verts.extend(poly);faces.append(ids)
 return BVHTree.FromPolygons(verts,faces,all_triangles=False,epsilon=.000001)
fixed={};moving=[];source_polygons={};moving_by_name={}
for o in objects:
 if o.name.startswith(('Lens optical flute','Wound steel recovery cable')) or 'silver bus' in o.name:continue
 e=o.evaluated_get(deps);mesh=e.to_mesh()
 points=[o.matrix_world@v.co for v in mesh.vertices]
 polys=[[points[i].copy() for i in p.vertices] for p in mesh.polygons if p.area>1e-12]
 e.to_mesh_clear()
 if o.name in moving_names:moving.extend(polys);moving_by_name[o.name]=polys;continue
 if o.name in spanning:
  dynamic=[p for p in (clip(p,lambda y:y<=cut) for p in polys) if len(p)>=3];moving.extend(dynamic);moving_by_name[o.name]=dynamic
  polys=[p for p in (clip(p,lambda y:y>=cut) for p in polys) if len(p)>=3]
 if polys:
  fixed[o.name]=bvh(polys);source_polygons[o.name]=polys
pivot=Vector(report['pivot_source_m'])
def pose(degrees):
 r=Matrix.Rotation(math.radians(-degrees),3,'Z')
 return [[pivot+r@(p-pivot) for p in poly] for poly in moving]

def ray_hits(origin,distance,trees):
 hits=[]
 for name,tree in trees.items():
  loc,n,index,d=tree.ray_cast(origin,Vector((-1,0,0)),distance)
  if loc is not None:hits.append((round(d,6),name,list(loc)))
 return sorted(hits)
# Probe the broad doorway while excluding its boundary and wheel-arch cutout.
# Outer skin only: stop atx1.0 so the dashboard/seat are not mistaken for a wall.
rays=[];blocked=Counter();shell_blocked=[]
for iy in range(16):
 y=-2.50+iy*.075
 for iz in range(15):
  z=.52+iz*.1
  if (y+1.5867)**2+(z-.365)**2<.48**2:continue
  hits=ray_hits(Vector((1.6,y,z)),.6,fixed)
  rays.append(dict(y=y,z=z,hits=hits))
  blocked.update(name for d,name,loc in hits)
  if any(name=='Cortado welded body shell' for d,name,loc in hits):shell_blocked.append([y,z])
# Check the lateral body-entry corridor at the native outside/inside station.
entry=[]
opened=bvh(pose(70))
for z in (.65,.85,1.05,1.25,1.45,1.65,1.85):
 origin=Vector((1.65,-1.70,z))
 hits=ray_hits(origin,.81,fixed)
 loc,n,index,d=opened.ray_cast(origin,Vector((-1,0,0)),.81)
 entry.append(dict(z=z,fixed_hits=hits,open_leaf_hit=list(loc) if loc is not None else None))
# The barrel/pin and mating fixed leaves are deliberately adjacent to the moving
# knuckles. List those contacts separately from potential body obstructions.
expected_hinge={n for n in fixed if n.startswith(('Driver hinge barrel','Driver hinge leaf','Driver hinge bolt'))}
sweep=[]
for degrees in range(0,76,5):
 polys=pose(degrees);tree=bvh(polys);contacts={};hinge_contacts={}
 for name,other in fixed.items():
  overlap=tree.overlap(other)
  if overlap:(hinge_contacts if name in expected_hinge else contacts)[name]=len(overlap)
 points=[p for poly in polys for p in poly]
 sweep.append(dict(degrees=degrees,contacts=contacts,expected_hinge_contacts=hinge_contacts,
                   bounds=[[min(p[i] for p in points) for i in range(3)],[max(p[i] for p in points) for i in range(3)]]))
details=[]
for degrees in (0,5,10,30,45,50,51,52,53,54,55,60,70):
 r=Matrix.Rotation(math.radians(-degrees),3,'Z')
 collisions={}
 for owner,polys in moving_by_name.items():
  posed=[[pivot+r@(p-pivot) for p in poly] for poly in polys]
  tree=bvh(posed); hits={}
  for name in ('Cortado welded body shell','Upper side clearance lamp.002','Reinforced front bumper','Twin headlamp bright housing.001','Driver metal sill','Driver restored front A-pillar'):
   overlaps=tree.overlap(fixed[name])
   if overlaps:hits[name]=len(overlaps)
  if hits:collisions[owner]=hits
 details.append(dict(degrees=degrees,collisions=collisions))
def actual_intersections(a,b):
 out=[]
 for ta in tessellate_polygon([a]):
  ta=[a[i] if isinstance(i,int) else i for i in ta]
  for tb in tessellate_polygon([b]):
   tb=[b[i] if isinstance(i,int) else i for i in tb]
   for edges,tri in ((ta,tb),(tb,ta)):
    for p,q in zip(edges,edges[1:]+edges[:1]):
     direction=q-p
     if direction.length<1e-9:continue
     hit=intersect_ray_tri(tri[0],tri[1],tri[2],direction,p,True)
     if hit is not None:
      t=(hit-p).dot(direction)/direction.length_squared
      if -.000001<=t<=1.000001:out.append(hit)
 return out
true_contacts=[]
for degrees in (0,5,10,15,20,25,30,35,40,45,50,54,55,60,65,70):
 r=Matrix.Rotation(math.radians(-degrees),3,'Z')
 exact=[]
 for owner in ('Driver separate cab door','Driver armor panel 1'):
  posed=[[pivot+r@(p-pivot) for p in poly] for poly in moving_by_name[owner]]
  tree=bvh(posed)
  for fixed_name in ('Cortado welded body shell','Upper side clearance lamp.002','Reinforced front bumper','Twin headlamp bright housing.001','Driver metal sill','Driver restored front A-pillar'):
   hits=[];pairs=0
   for i,j in tree.overlap(fixed[fixed_name]):
    contact=actual_intersections(posed[i],source_polygons[fixed_name][j])
    if contact:pairs+=1;hits.extend(contact)
   if hits:exact.append(dict(moving=owner,fixed=fixed_name,pairs=pairs,
           bounds=[[min(p[i] for p in hits) for i in range(3)],[max(p[i] for p in hits) for i in range(3)]],
           points=[list(p) for p in hits[:24]]))
 true_contacts.append(dict(degrees=degrees,contacts=exact))
result=dict(pivot_source_m=list(pivot),aperture_sample_count=len(rays),fixed_obstruction_counts=dict(blocked),
            welded_shell_blocked_samples=shell_blocked,entry_station_source_y=-1.70,
            entry_corridor=entry,sweep=sweep,collision_details=details,triangle_intersections=true_contacts,aperture_rays=rays,
            limits=['Triangle surface overlap is an offline clearance screen, not native dynamic-door collision.','No player body/animation envelope inferred from a zero-width entry ray.','Source evaluated faces use original bevel reduction; exact staged UV split is separately proven by provenance.'])
(OUT/'clearance.json').write_text(json.dumps(result,indent=2)+'\n')
print('CORTADO_DRIVER_CLEARANCE',len(rays),'samples','blocked',dict(blocked),'shell',len(shell_blocked))
for s in sweep:print('SWEEP',s['degrees'],s['contacts'])
print('ENTRY',entry)

# Optional review images are offline geometric evidence, not game screenshots.
if '--render' in __import__('sys').argv:
 scene=bpy.data.scenes.new('Driver hinge clearance study')
 bpy.context.window.scene=scene
 scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1000;scene.render.resolution_y=900;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG';scene.world=bpy.data.worlds.new('Door study world');scene.world.color=(.65,.65,.65)
 shading=scene.display.shading;shading.light='STUDIO';shading.color_type='OBJECT';shading.show_shadows=True;shading.show_cavity=True
 shading.background_type='WORLD'
 camera_data=bpy.data.cameras.new('Door study camera');camera_data.type='ORTHO';camera_data.ortho_scale=3.2
 camera=bpy.data.objects.new('Door study camera',camera_data);scene.collection.objects.link(camera);scene.camera=camera
 camera.location=(5,-7,3.4);camera.rotation_euler=(Vector((1.25,-2.15,1.05))-camera.location).to_track_quat('-Z','Y').to_euler()
 def review_mesh(name,polys,color):
  verts=[];faces=[]
  for poly in polys:faces.append(list(range(len(verts),len(verts)+len(poly))));verts.extend(poly)
  data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
  obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);obj.color=color
  return obj
 for name in ('Cortado welded body shell','Driver restored front A-pillar','Upper side clearance lamp.002','Reinforced front bumper','Twin headlamp bright housing.001','Driver metal sill'):
  review_mesh(name,source_polygons[name],(.35,.38,.42,1) if 'lamp' not in name.lower() else (.8,.48,.05,1))
 for degrees in (20,45,70):
  leaf=review_mesh('Moving complete driver leaf',pose(degrees),(.08,.42,.85,1))
  markers=[]
  contacts=next(r['contacts'] for r in true_contacts if r['degrees']==degrees)
  for contact in contacts:
   # A small subset of exact intersection points keeps the view readable.
   for point in contact['points'][::4]:
    with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0]):bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=.014,location=point)
    marker=bpy.context.object;marker.color=(1,.03,.02,1);markers.append(marker)
  scene.render.filepath=str(OUT/('clearance-original-hinge-'+str(degrees)+'.png'))
  with bpy.context.temp_override(scene=scene):bpy.ops.render.render(write_still=True)
  for obj in [leaf,*markers]:bpy.data.objects.remove(obj,do_unlink=True)
