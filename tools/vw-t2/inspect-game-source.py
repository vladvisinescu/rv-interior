"""Read-only mesh/UV island and part-cost inventory for the accepted T2."""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

output=Path(sys.argv[sys.argv.index('--')+1]);assert not output.exists()
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
o=next(o for o in scene.objects if o.get('source_creator')=='TheoClarke')
m=o.data;points=[o.matrix_world@v.co for v in m.vertices]
def bounds(ids):
    pts=[points[i] for i in ids]
    return [[min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]]
parent=list(range(len(m.vertices)))
def find(i):
    while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
    return i
for edge in m.edges:
    a,b=edge.vertices;parent[find(a)]=find(b)
groups={}
for v in m.vertices:groups.setdefault(find(v.index),[]).append(v.index)
islands=[]
for ids in groups.values():
    members=set(ids);faces=[p.index for p in m.polygons if p.vertices[0] in members]
    islands.append(dict(vertices=ids,faces=faces,bounds=bounds(ids),triangles=sum(len(m.polygons[i].vertices)-2 for i in faces)))
parent=list(range(len(m.polygons)));uv=m.uv_layers[0].data;edges={}
for p in m.polygons:
    loops=list(p.loop_indices)
    for a,b in zip(loops,loops[1:]+loops[:1]):
        key=tuple(sorted([(m.loops[a].vertex_index,tuple(round(x,5) for x in uv[a].uv)),
                          (m.loops[b].vertex_index,tuple(round(x,5) for x in uv[b].uv))]))
        if key in edges:parent[find(p.index)]=find(edges[key])
        else:edges[key]=p.index
regions={}
for p in m.polygons:regions.setdefault(find(p.index),[]).append(p.index)
regions=[dict(id=key,faces=faces,bounds=bounds(set(v for i in faces for v in m.polygons[i].vertices))) for key,faces in regions.items()]
dep=bpy.context.evaluated_depsgraph_get();costs=[]
for obj in scene.objects:
    if obj.type!='MESH' or any(c.name.startswith('90 |') for c in obj.users_collection):continue
    e=obj.evaluated_get(dep);mesh=e.to_mesh();mesh.calc_loop_triangles()
    costs.append(dict(name=obj.name,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),
                      materials=[mat.name if mat else None for mat in mesh.materials]))
    e.to_mesh_clear()
report=dict(source=bpy.data.filepath,geometry_islands=islands,uv_regions=regions,
            costs=sorted(costs,key=lambda r:r['triangles'],reverse=True))
output.write_text(json.dumps(report,indent=2)+'\n')
print('GEOMETRY_ISLANDS',[(len(r['vertices']),len(r['faces']),r['bounds']) for r in islands])
print('UV_REGIONS',[(r['id'],len(r['faces']),r['bounds']) for r in sorted(regions,key=lambda r:len(r['faces']),reverse=True)])
print('COSTS',report['costs'][:12])
