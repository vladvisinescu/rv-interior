"""Offline exact closed-leaf subtraction study; no canonical geometry changes."""
from pathlib import Path
import json,math,runpy,sys
import bpy
import bmesh
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[3]
n=runpy.run_path(str(ROOT/'tools/cortado/doors/measure-driver-clearance.py'))
deps=bpy.context.evaluated_depsgraph_get()
scene=bpy.data.scenes.new('Driver hidden jamb Boolean study');bpy.context.window.scene=scene
copies=[]
for name in ('Cortado welded body shell','Driver separate cab door'):
 source=bpy.data.objects[name];evaluated=source.evaluated_get(deps)
 mesh=bpy.data.meshes.new_from_object(evaluated,preserve_all_data_layers=True,depsgraph=deps)
 obj=bpy.data.objects.new('Study '+name,mesh);obj.matrix_world=source.matrix_world.copy();scene.collection.objects.link(obj);copies.append(obj)
body,cutter=copies
margin=float(sys.argv[sys.argv.index('--margin')+1]) if '--margin' in sys.argv else 0
if margin:
 for vertex in cutter.data.vertices:vertex.co+=vertex.normal*margin
 cutter.data.update()
if '--box' in sys.argv:
 # Bounded engineering relief under the wrapped front edge of the closed leaf.
 lo=(1.030,-2.659,.344);hi=(1.138,-2.497,2.026)
 x0,y0,z0=lo;x1,y1,z1=hi
 points=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
 faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 mesh=bpy.data.meshes.new('Bounded front jamb relief');mesh.from_pydata(points,[],faces);mesh.update();cutter.data=mesh;cutter.matrix_world=Matrix.Identity(4)
before=len(body.data.polygons)
# Recalculate closed-solid winding before Boolean; source has joined shells.
for obj in (body,cutter):
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free()
modifier=body.modifiers.new('Exact hidden doorway relief','BOOLEAN');modifier.operation='DIFFERENCE';modifier.solver='EXACT';modifier.object=cutter;modifier.use_self=True
bpy.context.view_layer.update();newdeps=bpy.context.evaluated_depsgraph_get()
e=body.evaluated_get(newdeps);mesh=e.to_mesh();points=[body.matrix_world@v.co for v in mesh.vertices];polys=[[points[i].copy() for i in p.vertices] for p in mesh.polygons if p.area>1e-12];e.to_mesh_clear()
tree=n['bvh'](polys);pivot=Vector((1.225,-2.6817,.87));results=[]
for degree in range(0,71):
 r=Matrix.Rotation(math.radians(-degree),3,'Z');contacts={}
 for name in ('Driver separate cab door',):
  dynamic=[[pivot+r@(p-pivot) for p in poly] for poly in n['moving_by_name'][name]]
  dtree=n['bvh'](dynamic);hits=[]
  for i,j in dtree.overlap(tree):hits.extend(n['actual_intersections'](dynamic[i],polys[j]))
  if hits:contacts[name]=dict(count=len(hits),bounds=[[min(p[i] for p in hits) for i in range(3)],[max(p[i] for p in hits) for i in range(3)]])
 results.append(dict(degrees=degree,contacts=contacts))
report=dict(before_faces=before,after_faces=len(polys),sweep=results)
(n['OUT']/('jamb-relief-study-'+('box' if '--box' in sys.argv else str(margin))+'.json')).write_text(json.dumps(report,indent=2)+'\n')
print('JAMB_BOOL',before,len(polys))
for row in results:
 if row['contacts']:print('JAMB_CONTACT',row['degrees'],list(row['contacts']))
