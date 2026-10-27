"""Extract evaluated guards from the pinned gallery; never save the source.

Background Blender GALLERY --python THIS -- FRESH_OUTPUT
Coordinates use this family's native ten-units/metre, Y-up convention.
"""
import hashlib,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from model_geometry import model_matrix
from finished_native import face_uvs

assert bpy.app.background
source=Path(bpy.data.filepath)
proof=json.loads((source.parent/'windshield-bars-manifest.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)==proof['file_sha256'] and all(v['horizontal_bars']==3 for v in proof['variants'])
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();assert not out.exists();out.mkdir(parents=True)
graph=bpy.context.evaluated_depsgraph_get();records=[]
for record in proof['variants']:
    col=bpy.data.collections[record['collection']]
    name='NW_Finished'+('Motorhome' if 'Larger' in col.name else 'Compact')+('Forest' if 'Forest' in col.name else 'Ivory')+'Armored'
    result=[];owners=[]
    objects=sorted((o for o in col.all_objects if o.type=='MESH' and o.get('nomad_windshield_guard')),key=lambda o:o.name)
    assert len(objects)==42
    for obj in objects:
        first=len(result);matrix=model_matrix(obj);normal=matrix.to_3x3().inverted().transposed()
        evaluated=obj.evaluated_get(graph);mesh=evaluated.to_mesh()
        for poly in mesh.polygons:
            assert poly.area>1e-12
            points=[matrix@mesh.vertices[i].co for i in poly.vertices]
            tile=33 if 'bolt' in obj.name else 10
            uv=face_uvs(points,(normal@poly.normal).normalized(),tile)
            corners=[]
            for li,p,t in zip(poly.loop_indices,points,uv):
                n=(normal@mesh.corner_normals[li].vector).normalized()
                corners.append(dict(p=[p.x*10,(p.z-.4)*10,-p.y*10],n=[n.x,n.z,-n.y],uv=[t,[-1,-1]]))
            result.append(corners)
        evaluated.to_mesh_clear();owners.append(dict(name=obj.name,faces=[first,len(result)]))
    path=out/(name+'.json');path.write_text(json.dumps(dict(name=name,faces=result,owners=owners),separators=(',',':'))+'\n')
    records.append(dict(name=name,file=path.name,sha256=sha(path),faces=len(result),corners=sum(map(len,result)),triangles=sum(len(f)-2 for f in result)))
assert len(records)==4 and sha(source)==proof['file_sha256']
(out/'manifest.json').write_text(json.dumps(dict(source=str(source),source_sha256=sha(source),assets=records),indent=2)+'\n')
print('PASS four evaluated armored guards; pinned gallery unchanged',[(a['name'],a['triangles'],a['corners']) for a in records])
