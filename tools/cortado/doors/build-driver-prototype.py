"""Background-only, original driver-door split of the accepted Cortado payload.

Reconstruct source-object face provenance, prove it against the shipped FBX,
then keep its UV0/UV1 and normal vectors when separating one articulated leaf.
Writes a fresh ignored staging directory only. No master or payload is saved.
"""
from pathlib import Path
import ast
import argparse
import hashlib
import json
import math
import sys
import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

assert bpy.app.background
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'tests'))
sys.path.insert(0, str(ROOT/'tools/cortado'))
from fbx_mesh import nodes, walk
from fbx_normals import normalize_native_normals
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--edition',choices=('Nightcap','Sunbrew','CriticalBrew'),default='Nightcap')
parser.add_argument('--source-fbx',type=Path)
parser.add_argument('--output',type=Path)
parser.add_argument('--offset-hinge',action='store_true')
parser.add_argument('--cowl-leaf',action='store_true')
options=parser.parse_args(args)
OFFSET=options.offset_hinge
EDITION=options.edition
PREFIX='Cortado_'+EDITION
PIVOT_SOURCE=(1.225,-2.6817,.87) if OFFSET else (1.045,-2.6817,.87)
OUT=options.output.resolve() if options.output else ROOT/'.local/cortado-driver-door-v1'/((EDITION.lower()+'-offset-hinge') if OFFSET else (EDITION.lower()+'-prototype'))
assert not OUT.exists(), 'Use a fresh staging folder'
manifest_name='native-assets.json' if EDITION=='Nightcap' else 'assets-'+EDITION.lower()+'.json'
accepted_manifest=json.loads((ROOT/'tools/cortado'/manifest_name).read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==accepted_manifest['source_sha256']
# Reuse only pure semantic role helpers; do not execute the canonical exporter.
module = ast.parse((ROOT/'tools/cortado/export-nightcap.py').read_text())
helpers = [n for n in module.body if isinstance(n, ast.FunctionDef) and n.name in ('road_wheel', 'role')]
exec(compile(ast.Module(body=helpers, type_ignores=[]), '<canonical role helpers>', 'exec'))
master_root = bpy.data.objects['65 Cortado '+('Critical Brew' if EDITION=='CriticalBrew' else EDITION)]
objects = [o for o in master_root.children_recursive if o.type in ('MESH', 'CURVE', 'FONT')]
omitted = []
for obj in objects:
    for modifier in obj.modifiers:
        if modifier.type == 'BEVEL':
            modifier.segments = {'Crowned roof and rounded shoulders':3, 'Projecting front brow':4}.get(obj.name, 1)
            if 'tire tread' in obj.name or max(obj.dimensions) < .05:
                modifier.show_viewport = modifier.show_render = False
    if obj.type == 'CURVE': obj.data.bevel_resolution = 0; obj.data.resolution_u = 2
    if obj.type == 'FONT': obj.data.resolution_u = 3; obj.data.bevel_resolution = 0
    if obj.name.startswith(('Lens optical flute', 'Wound steel recovery cable')) or 'silver bus' in obj.name:
        omitted.append(obj.name)
deps = bpy.context.evaluated_depsgraph_get()
source = options.source_fbx.resolve() if options.source_fbx else (ROOT/'packages/Cortado')/'common/media/models_X/vehicles'/(PREFIX+'.fbx')
tree = nodes(source.read_bytes())
geometry = next(n for n in walk(tree) if n[0] == 'Geometry')
fields = {n: p[0] for n, p, c in geometry[2] if n in ('Vertices', 'PolygonVertexIndex')}
normal_layer = next(n for n in geometry[2] if n[0] == 'LayerElementNormal')
normals = next(p[0] for n,p,c in normal_layer[2] if n == 'Normals')
uv_layers = []
for n,p,c in geometry[2]:
    if n == 'LayerElementUV':
        f = {name:props[0] for name,props,ch in c}
        uv_layers.append((p[0], f['UV'], f['UVIndex']))
uv_layers.sort()
assert len(uv_layers) == 2, 'Accepted contact shading uses two UV channels'
points = [Vector(fields['Vertices'][i:i+3]) for i in range(0,len(fields['Vertices']),3)]
polygons, corners = [], []
for corner, raw in enumerate(fields['PolygonVertexIndex']):
    index = raw if raw >= 0 else -raw-1
    uv = [tuple(values[indices[corner]*2:indices[corner]*2+2]) for layer,values,indices in uv_layers]
    corners.append(dict(p=list(points[index]), n=list(normals[corner*3:corner*3+3]), uv=uv))
    if raw < 0: polygons.append(corners); corners=[]
assert len(normals) == len(fields['PolygonVertexIndex'])*3

# Prove sequential face provenance rather than infer objects from bounding boxes.
provenance = []
for obj in sorted([o for o in objects if not road_wheel(o)], key=lambda o:(any(m and role(o,m)[1]=='glass' for m in o.data.materials),o.name)):
    if obj.name in omitted: continue
    evaluated=obj.evaluated_get(deps); mesh=evaluated.to_mesh()
    bm=bmesh.new();bm.from_mesh(mesh)
    if obj.name=='Floor and cab sill':
        result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,-1.25,0),plane_no=(0,1,0),clear_outer=True,clear_inner=False)
        boundary=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
        if boundary:bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
    bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.5 if obj.name=='Crowned roof and rounded shoulders' else 8),use_dissolve_boundaries=False,verts=list(bm.verts),edges=list(bm.edges),delimit={'MATERIAL'})
    bm.to_mesh(mesh);bm.free();mesh.update()
    expected=[]
    for vertex in mesh.vertices:
        p=obj.matrix_world@vertex.co
        expected.append(Vector((-p.x*10,(p.z-.365)*10,p.y*10)))
    for face in mesh.polygons:
        if face.area<1e-12:continue
        actual=polygons[len(provenance)]
        assert len(actual)==len(face.vertices),(obj.name,len(provenance),'face shape')
        # FBX can rotate a face's starting corner without changing winding.
        target=[expected[i] for i in face.vertices]
        assert any(all((Vector(actual[(i+shift)%len(actual)]['p'])-v).length<.00001 for i,v in enumerate(target)) for shift in range(len(actual))), (obj.name,len(provenance),'position provenance mismatch')
        provenance.append(obj.name)
    evaluated.to_mesh_clear()
assert len(provenance)==len(polygons)

sys.path.insert(0,str(Path(__file__).resolve().parent))
from driver_export import export_driver
export_driver(source,provenance,OUT,edition=EDITION,
    source_master_sha256=accepted_manifest['source_sha256'],
    offset_hinge=OFFSET,cowl_leaf=options.cowl_leaf)
