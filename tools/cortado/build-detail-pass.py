"""Derive fitted ladder mounts and roof housing colors from the clean master.

Run in background Blender with that frozen master, then -- FRESH_DIRECTORY.
Never edits the user's open scene or overwrites a source revision.
"""
from pathlib import Path
import hashlib,json,sys
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/cortado'))
from roof_equipment import apply_housings
PREDECESSOR='a187a54fda2d942b3b2c69751663b25476c5d86ce19ffb7e8433f2f3b428c812'
assert bpy.app.background
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==PREDECESSOR
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(exist_ok=False)
scene=bpy.data.scenes['Nightcap - compact rack vehicle preview']
bpy.context.window.scene=scene;scene.frame_set(1)
root=scene.objects['Nightcap preview | 65 Cortado Nightcap']
body=scene.objects['Nightcap preview | Cortado welded body shell']
mesh=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
wall=BVHTree.FromPolygons([body.matrix_world@v.co for v in mesh.vertices],[list(p.vertices) for p in mesh.polygons])

def hit(x,z):
    p,_,_,_=wall.ray_cast(Vector((x,3.2,z)),Vector((0,-1,0)),1.0)
    assert p is not None,('No body behind ladder mount',x,z)
    return p.y

material=bpy.data.materials['Nightcap | Satin dark steel']
collection=bpy.data.collections.new('Cortado | Fitted rear ladder');scene.collection.children.link(collection)

def solid(name,verts,faces):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    mesh.materials.append(material)
    obj=bpy.data.objects.new('Detail fix | Ladder '+name,mesh);collection.objects.link(obj);obj.parent=root
    return obj

def box(name,lo,hi):
    verts=[(x,y,z) for z in (lo[2],hi[2]) for y in (lo[1],hi[1]) for x in (lo[0],hi[0])]
    return solid(name,verts,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])

# Keep the inner rail clear of the rear entry and marker lamps. Bring only the
# outboard rail inward, narrowing the rungs from 335 to 245 mm.
old_outer,inner=-1.22,-.885
outer=-1.13
for obj in list(root.children_recursive):
    if obj.name.startswith('Nightcap preview | Ladder offset mounting bracket'):
        bpy.data.objects.remove(obj,do_unlink=True)
    elif obj.name.startswith('Nightcap preview | Rear ladder rail'):
        m=obj.matrix_world.copy();m.translation.y-=.08
        if not obj.name.endswith('.001'):m.translation.x+=.09
        obj.matrix_world=m
    elif obj.name.startswith('Nightcap preview | Ladder rung'):
        ratio=(inner-outer)/(inner-old_outer)
        adjust=Matrix.Translation(Vector((inner, -.08, 0)))@Matrix.Diagonal((ratio,1,1,1))@Matrix.Translation(Vector((-inner,0,0)))
        obj.matrix_world=adjust@obj.matrix_world

contacts=[]
for rail,x in (('outer',outer),('inner',inner)):
    for level,z in (('lower',.50),('upper',1.94)):
        label=rail+' '+level
        # A 3x3 body-conforming shoe embeds 2 mm into the actual curved wall.
        points=[(x+dx,z+dz) for dz in (-.032,0,.032) for dx in (-.022,0,.022)]
        samples=[hit(px,pz) for px,pz in points];back=max(samples)+.014
        verts=[(px,y-.002,pz) for (px,pz),y in zip(points,samples)]
        verts += [(px,back,pz) for px,pz in points]
        faces=[]
        for row in range(2):
            for col in range(2):
                i=row*3+col
                faces += [(i,i+1,i+4,i+3),(i+9,i+12,i+13,i+10)]
        boundary=[0,1,2,5,8,7,6,3]
        faces += [(a,a+9,b+9,b) for a,b in zip(boundary,boundary[1:]+boundary[:1])]
        solid(label+' fitted body shoe',verts,faces)
        rail_y=2.8567-.08
        box(label+' standoff',(x-.014,back-.002,z-.014),(x+.014,rail_y+.008,z+.014))
        box(label+' rail collar',(x-.027,rail_y-.027,z-.032),(x+.027,rail_y+.027,z+.032))
        contacts.append(dict(rail=rail,level=level,x=x,z=z,wall_samples=samples,
            body_embedding_m=.002,shoe_back_y=back,rail_y=rail_y))
apply_housings(scene,'Nightcap',lighten_roof=True)
scene['cortado_detail_revision']='fitted-ladder-roof-v2-20261026'
scene['cortado_detail_predecessor_sha256']=PREDECESSOR
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Cortado_FITTED_LADDER_ROOF_20261026.blend'))
(out/'source-changes.json').write_text(json.dumps(dict(predecessor_sha256=PREDECESSOR,
    ladder_rung_width_m=inner-outer,body_contacts=contacts,
    nightcap_roof_linear_rgb=[.20,.10,.17],
    roof_housing='Dedicated vent material shared by vent shell and AC shroud; other equipment unchanged'),indent=2)+'\n')
print('FITTED',len(contacts),'body mounts',out)
