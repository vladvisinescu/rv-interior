"""Read shipped FBX geometry to catch roof flattening during simplification.

The approved roof reaches 2.220 m in source space. Static FBX is Y-up, in
10 mesh units per metre, with the vehicle origin 0.365 m above source ground.
The previous eight-degree dissolve lowered that crown to 2.205 m.
"""
from pathlib import Path
import json
import math
import runpy
import sys
from fbx_mesh import nodes, walk

ROOT = Path(__file__).resolve().parents[1]
CORTADO_MOD = ROOT / 'packages/Cortado'
sys.path.insert(0, str(ROOT/'tools/cortado'))
import review_contract
for edition in ('Nightcap', 'Sunbrew', 'CriticalBrew'):
    manifest = 'native-assets.json' if edition == 'Nightcap' else 'assets-' + edition.lower() + '.json'
    data = json.loads((ROOT / 'tools/cortado' / manifest).read_text())
    if data.get('revision') == review_contract.REVISION:
        path = CORTADO_MOD/'common/media/models_X/vehicles'/('Cortado_'+edition+'.fbx')
        faces, _ = review_contract.assembly()['geometry'](path)
        expected = review_contract.reference()['editions'][edition]['models']['Cortado_'+edition]
        review_contract.check_mesh(faces, expected)
        assert review_contract.roof(faces, expected) == 2.220
        continue
    material = next(t for t in data['materials'] if t['alias'] == 'Nightcap | Lavender roof')
    tile = material['tile']
    path = CORTADO_MOD / 'common/media/models_X/vehicles' / ('Cortado_' + edition + '.fbx')
    tree = nodes(path.read_bytes())
    arrays = {name: props[0] for name, props, children in walk(tree)
              if name in ('Vertices', 'Normals', 'NormalsIndex', 'PolygonVertexIndex')}
    primary_uv = next(children for name, props, children in walk(tree)
                      if name == 'LayerElementUV' and props == [0])
    arrays.update({name: props[0] for name, props, children in primary_uv
                   if name in ('UV', 'UVIndex')})
    vertices, uv = arrays['Vertices'], arrays['UV']
    roof = set()
    roof_all = set()
    linked = {}
    polygon = []
    normals_by_vertex = {}
    for corner, (vertex_id, uv_id) in enumerate(zip(arrays['PolygonVertexIndex'], arrays['UVIndex'])):
        u, v = uv[uv_id * 2:uv_id * 2 + 2]
        if int(u * 8) != tile % 8 or int(v * 16) != tile // 8:
            continue
        index = vertex_id if vertex_id >= 0 else -vertex_id - 1
        roof_all.add(index)
        normals_by_vertex[index] = arrays['Normals'][corner * 3:corner * 3 + 3]
        polygon.append(index)
        linked.setdefault(index, set())
        if vertex_id < 0:
            for i in polygon:
                linked[i].update(polygon)
            polygon = []
        # Exclude the HVAC above the roof and the separate projecting brow below.
        if 17.3 < vertices[index * 3 + 1] < 19.0:
            roof.add(index)
    # The roof material must remain exactly two disconnected assemblies: the
    # main crown and its narrow projecting brow. Keep roof atlas assignment
    # independent from other equipment and painted solids.
    remaining = set(roof_all)
    components = []
    while remaining:
        todo = [remaining.pop()]
        component = set(todo)
        while todo:
            for other in linked[todo.pop()] & remaining:
                remaining.remove(other)
                component.add(other)
                todo.append(other)
        components.append(component)
    assert len(components) == 2, edition + ': roof material escaped crown/brow'
    components.sort(key=lambda ids: max(vertices[i * 3 + 1] for i in ids))
    brow, crown = components
    assert abs(max(vertices[i * 3 + 1] for i in brow) - 17.205) < .0001
    assert abs(max(vertices[i * 3 + 1] for i in crown) - 18.55) < .0001
    # The approved brow has a 25mm circular leading lip. Verify intermediate
    # arc samples geometrically; a single flat chamfer has only the endpoints.
    brow_points = [vertices[i * 3:i * 3 + 3] for i in brow]
    for angle in (math.pi / 8, math.pi / 4, 3 * math.pi / 8):
        y = 16.955 + .25 * math.sin(angle)
        z = -27.987 - .25 * math.cos(angle)
        assert any(abs(p[0]) < 11.05 and math.hypot(p[1] - y, p[2] - z) < .0001
                   for p in brow_points), edition + ': rounded brow collapsed to chamfer'
    # On the crown's lower side return, retain the outward-bulging contour
    # between underside and shoulder. Interior samples must depart from the
    # endpoint chord by >2mm, catching a one-segment chamfer independently of
    # face counts or the exporter setting.
    contour = sorted({(vertices[i * 3 + 1], vertices[i * 3]) for i in crown
                      if -25.27 < vertices[i * 3 + 2] < -25.10
                      and 16.59 < vertices[i * 3 + 1] < 16.76
                      and vertices[i * 3] > 11.6})
    assert len(contour) >= 4, edition + ': crown return has no rounded intermediate profile'
    first, last = contour[0], contour[-1]
    bulge = [x - (first[1] + (last[1] - first[1]) * (y - first[0]) /
                  (last[0] - first[0])) for y, x in contour[1:-1]]
    assert sum(b > .02 for b in bulge) >= 2, edition + ': crown return flattened to chord'
    assert roof, edition + ': no crown geometry in the roof material'
    heights = [vertices[i * 3 + 1] / 10 + .365 for i in roof]
    assert abs(max(heights) - 2.220) < .0001, edition + ': roof crown flattened'
    assert len({round(h, 4) for h in heights}) >= 4, edition + ': shoulder rings collapsed'
    normals = []
    for i in roof:
        n = normals_by_vertex[i]
        assert all(math.isfinite(c) for c in n) and abs(sum(c*c for c in n) - 1) < .001
        normals.append(n)
    assert max(n[1] for n in normals) > .98, edition + ': crown normals no longer face up'
    assert min(n[1] for n in normals) < .85, edition + ': shoulder normals lost their curve'
    door = path.with_name('Cortado_' + edition + '_DriverDoor.fbx')
    if door.is_file():
        assembly = runpy.run_path(str(ROOT / 'tools/cortado/doors/check-assembly.py'))
        leaf, _ = assembly['geometry'](door)
        assert not any(int(c['uv'][0][0] * 8) == tile % 8 and
                       int(c['uv'][0][1] * 16) == tile // 8 for p in leaf for c in p), \
            edition + ': roof material moved onto the driver leaf'
print('Cortado roofs: shipped FBX retains crown/rounded return/circular brow, two roof assemblies and valid imported-format normals in all three editions')
