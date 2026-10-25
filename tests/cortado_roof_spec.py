"""Read shipped FBX geometry to catch roof flattening during simplification.

The approved roof reaches 2.220 m in source space. Static FBX is Y-up, in
10 mesh units per metre, with the vehicle origin 0.365 m above source ground.
The previous eight-degree dissolve lowered that crown to 2.205 m.
"""
from pathlib import Path
import json
import math
from fbx_mesh import nodes, walk

ROOT = Path(__file__).resolve().parents[1]
for edition in ('Nightcap', 'Sunbrew', 'CriticalBrew'):
    manifest = 'native-assets.json' if edition == 'Nightcap' else 'assets-' + edition.lower() + '.json'
    data = json.loads((ROOT / 'tools/cortado' / manifest).read_text())
    tile = next(t['tile'] for t in data['materials'] if t['alias'] == 'Nightcap | Lavender roof')
    path = ROOT / 'common/media/models_X/vehicles' / ('Cortado_' + edition + '.fbx')
    arrays = {name: props[0] for name, props, children in walk(nodes(path.read_bytes()))
              if name in ('Vertices', 'Normals', 'NormalsIndex', 'UV', 'UVIndex', 'PolygonVertexIndex')}
    vertices, uv = arrays['Vertices'], arrays['UV']
    roof = set()
    for vertex_id, uv_id in zip(arrays['PolygonVertexIndex'], arrays['UVIndex']):
        u, v = uv[uv_id * 2:uv_id * 2 + 2]
        if int(u * 8) != tile % 8 or int(v * 16) != tile // 8:
            continue
        index = vertex_id if vertex_id >= 0 else -vertex_id - 1
        # Exclude the HVAC above the roof and the separate projecting brow below.
        if 17.3 < vertices[index * 3 + 1] < 19.0:
            roof.add(index)
    assert roof, edition + ': no crown geometry in the roof material'
    heights = [vertices[i * 3 + 1] / 10 + .365 for i in roof]
    assert abs(max(heights) - 2.220) < .0001, edition + ': roof crown flattened'
    assert len({round(h, 4) for h in heights}) >= 4, edition + ': shoulder rings collapsed'
    normals = []
    for i in roof:
        normal_id = arrays['NormalsIndex'][i]
        n = arrays['Normals'][normal_id * 3:normal_id * 3 + 3]
        assert all(math.isfinite(c) for c in n) and abs(sum(c*c for c in n) - 1) < .001
        normals.append(n)
    assert max(n[1] for n in normals) > .98, edition + ': crown normals no longer face up'
    assert min(n[1] for n in normals) < .85, edition + ': shoulder normals lost their curve'
print('Cortado roofs: shipped FBX retains full crown, shoulder rings and valid curved normals in all three editions')
