"""Contact shading reaches actual model recesses without changing approved assets."""
from pathlib import Path
import hashlib
import json
import math
import runpy
import struct
from fbx_mesh import nodes, walk
from png_rgba import rgba8_png

ROOT = Path(__file__).resolve().parents[1]
CORTADO_MOD = ROOT / 'packages/Cortado'
reference = json.loads((ROOT / 'tools/cortado/surface-reference.json').read_text())
for edition in ('Nightcap', 'Sunbrew', 'CriticalBrew'):
    name = 'Cortado_' + edition
    geometry = next(n for n in walk(nodes((CORTADO_MOD / 'common/media/models_X/vehicles' /
                    (name + '.fbx')).read_bytes())) if n[0] == 'Geometry')
    arrays = {n: p[0] for n, p, c in walk([geometry])
              if n in ('Vertices', 'PolygonVertexIndex', 'Normals')}
    uv_layers = [c for n, p, c in geometry[2] if n == 'LayerElementUV']
    assert len(uv_layers) == 2, edition + ': missing separate contact charts'
    primary = {n: p[0] for n, p, c in uv_layers[0] if n in ('UV', 'UVIndex')}
    door = CORTADO_MOD / 'common/media/models_X/vehicles' / (name + '_DriverDoor.fbx')
    if door.is_file():
        # A working aperture legitimately changes the fixed mesh arrays. The
        # assembly check reconstructs the closed fixed/leaf surface against the
        # original immutable fingerprints and bounded door-work provenance.
        assembly = runpy.run_path(str(ROOT / 'tools/cortado/doors/check-assembly.py'))
        assembly['check_installed'](edition)
    else:
        for field, values in dict(arrays, **primary).items():
            digest = hashlib.sha256(struct.pack('<' + str(len(values)) +
                ('i' if field.endswith('Index') else 'd'), *values)).hexdigest()
            assert digest == reference['arrays'][edition][field], edition + ': approved ' + field + ' changed'
    contact = {n: p[0] for n, p, c in uv_layers[1] if n in ('UV', 'UVIndex')}
    charts = list(zip(contact['UV'][::2], contact['UV'][1::2]))
    assert all((u == v == -1) or (0 <= u <= 1 and 0 <= v <= .5) for u, v in charts)
    assert sum(u >= 0 for u, v in charts) > 5000 and sum(u < 0 for u, v in charts) > 500
    assert len(contact['UVIndex']) == len(arrays['PolygonVertexIndex'])
    w, h, rows = rgba8_png((CORTADO_MOD / 'common/media/textures/Vehicles' /
                           (name + '_Surface.png')).read_bytes(), max_size=2048)
    assert (w, h) == (2048, 2048) and rows == list(reversed(rows)), edition + ': V-flip-safe bake lost'
    # Find the flat roof cap from its geometry; reconstruct its affine contact
    # chart instead of hard-coding pixel addresses. This survives atlas repacking.
    cap, polygon = [], []
    for corner, raw in enumerate(arrays['PolygonVertexIndex']):
        index = raw if raw >= 0 else -raw - 1
        point = arrays['Vertices'][index * 3:index * 3 + 3]
        ui = contact['UVIndex'][corner]
        polygon.append((point, contact['UV'][ui * 2:ui * 2 + 2]))
        if raw < 0:
            if len(polygon) > 10 and all(abs(p[0][1] - 18.55) < .0001 for p in polygon):
                cap = polygon
            polygon = []
    assert cap, edition + ': missing unchanged roof cap'
    a = cap[0]
    for b in cap[1:]:
        for c in cap[2:]:
            dx1, dz1 = b[0][0] - a[0][0], b[0][2] - a[0][2]
            dx2, dz2 = c[0][0] - a[0][0], c[0][2] - a[0][2]
            determinant = dx1 * dz2 - dx2 * dz1
            if abs(determinant) > 10:
                break
        if abs(determinant) > 10:
            break
    assert abs(determinant) > 10
    def visibility(x, z):
        dx, dz = x - a[0][0], z - a[0][2]
        s = (dx * dz2 - dx2 * dz) / determinant
        t = (dx1 * dz - dx * dz1) / determinant
        u, v = [a[1][i] + s * (b[1][i] - a[1][i]) + t * (c[1][i] - a[1][i]) for i in range(2)]
        assert math.isfinite(u) and math.isfinite(v) and 0 <= u < 1 and 0 <= v < .5
        return rows[int(v * h)][int(u * w) * 4]
    # Authored front equipment case lies over x=0,y=-2.05 m; the adjacent roof
    # at x=.65 m is more exposed. No moving sun is baked into either sample.
    manifest_name = 'native-assets.json' if edition == 'Nightcap' else 'assets-'+edition.lower()+'.json'
    manifest = json.loads((ROOT/'tools/cortado'/manifest_name).read_text())
    if manifest.get('revision') in ('approved-audit-20261026', 'concealed-cab-20261026', 'clean-seam-cab-20261026', 'fitted-ladder-roof-20261026', 'fitted-ladder-roof-v2-20261026', 'six-cortado-20261026'):
        # The accepted compact rack moved the generator and tray to the rear.
        # Compare that actual recess with the exposed front crown.
        assert visibility(0, -15) > visibility(3.4, 20.6) + 35, edition + ': contact shading does not reach the rear tray recess'
    else:
        assert visibility(-6.5, -20.5) > visibility(0, -20.5) + 35, edition + ': contact shading does not reach the case recess'
    script = (CORTADO_MOD / 'common/media/scripts/vehicles' / ('Cortado65' + edition + '.txt')).read_text()
    assert 'textureRust = Vehicles/' + name + '_Surface,' in script
print('Cortado surfaces: approved corner data preserved outside bounded driver-door work; independent charts and mirrored contact shading reach the actual roof-case recess')
