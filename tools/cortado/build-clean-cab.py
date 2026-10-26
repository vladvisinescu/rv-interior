"""Remove visible front hinges/covers and retain a hidden pivot and cab enclosure.

Run in background Blender with the frozen approved audit source, then -- FRESH
OUTPUT_DIRECTORY. The accepted source and the user's live Blender stay intact.
"""
from pathlib import Path
import hashlib,json,math,sys
import bpy
from mathutils import Matrix,Vector

assert bpy.app.background
source=Path(bpy.data.filepath)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='5eb88ee3d0e5480172595b5123e5fbe68fe4741e98a01d7c9e4f3a275c4cb460'
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();assert not out.exists();out.mkdir(parents=True)
s=bpy.data.scenes['Nightcap - compact rack vehicle preview'];bpy.context.window.scene=s;s.frame_set(1)
root=s.objects['Nightcap preview | 65 Cortado Nightcap']
rubber=bpy.data.materials['Nightcap | Rubber']
col=bpy.data.collections.new('CAB REVISION - clean door seams and enclosure');s.collection.children.link(col)
faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name,center,dims,mat,parent,bevel=.001):
 vs=[(x*dims[0]/2,y*dims[1]/2,z*dims[2]/2) for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.materials.append(mat)
 o=bpy.data.objects.new(name,me);col.objects.link(o);o.parent=parent;o.matrix_world=Matrix.Translation(Vector(center))
 if bevel:m=o.modifiers.new('Formed edge','BEVEL');m.width=bevel;m.segments=2
 return o
removed=[]
for o in list(s.objects):
 if any(o.name.startswith('Door concept | '+side+' hinge ') or o.name.startswith('Audit fix | '+side+' hinge ') for side in ('Driver','Passenger')):
  removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
for side,sign in [('Driver',1),('Passenger',-1)]:
 pivot=s.objects['Door concept | '+side+' pivot'];children={o:o.matrix_world.copy() for o in pivot.children}
 pivot.location=(sign*1.10,-2.64,.87);bpy.context.view_layer.update()
 for o,m in children.items():o.matrix_world=m
# The original reduced floor ends at the front wheel's leading tangent. Keep
# that footwell, fill the centre between wheel tubs, and close the view into the
# intentionally unmodelled rear. These are exterior-model liners, not map tiles.
box('Cab revision | central floor pan',(0,-1.84,.423),(1.52,1.43,.022),rubber,root)
box('Cab revision | front footwell overlap',(0,-2.30,.423),(2.206,.50,.022),rubber,root)
box('Cab revision | rear inner bulkhead',(0,-1.15,1.19),(2.206,.022,1.54),rubber,root)
box('Cab revision | lower inner firewall',(0,-2.55,.704),(2.04,.022,.55),rubber,root)
# Inward wheel-tub faces enclose the two side recesses without intersecting
# the native road wheels. A thin formed arch follows the existing tub envelope.
for side,sign in [('Driver',1),('Passenger',-1)]:
 n=20;vs=[]
 for x in (.76,1.105):
  for radius in (.449,.457):
   vs.extend((sign*x,-1.5867+radius*math.cos(i*math.pi/n),.365+radius*math.sin(i*math.pi/n)) for i in range(n+1))
 fs=[];stride=n+1
 for i in range(n):
  for start in (0,2*stride):fs.append((start+i,start+i+1,start+stride+i+1,start+stride+i))
  for start in (0,stride):fs.append((start+i,start+i+2*stride,start+i+2*stride+1,start+i+1))
 for i in (0,n):fs.append((i,i+stride,i+3*stride,i+2*stride))
 me=bpy.data.meshes.new('Cab wheel enclosure');me.from_pydata(vs,[],fs);me.materials.append(rubber)
 import bmesh
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new('Cab revision | '+side+' inner wheel enclosure',me);col.objects.link(o);o.parent=root;o.matrix_world=Matrix.Identity(4)
bpy.context.view_layer.update();s.frame_set(1)
target=out/'Cortado_CLEAN_SEAM_CAB_20261026.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(target))
report=dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),derived_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),removed_exterior_hinge_owners=removed,new_owners=[o.name for o in col.objects],pivots={side:list(s.objects['Door concept | '+side+' pivot'].matrix_world.translation) for side in ('Driver','Passenger','Rear')})
(out/'revision.json').write_text(json.dumps(report,indent=2)+'\n');print('CAB_REVISION',json.dumps(report),flush=True)
