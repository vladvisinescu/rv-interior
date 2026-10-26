"""Read shipped normal layers using an independent FBX decoder.

PZ's bundled Assimp drops Blender ByVertice/IndexToDirect normals. Require the
import-tested ByPolygonVertex/Direct form for all bodies and shared road wheels,
with a complete, finite and directionally varied vector for every face corner.
"""
from pathlib import Path
import math
from fbx_mesh import nodes, walk

ROOT = Path(__file__).resolve().parents[1]
for stem in ('Cortado_Nightcap', 'Cortado_Sunbrew', 'Cortado_CriticalBrew',
             'Cortado_WheelDriver', 'Cortado_WheelPassenger'):
    tree = nodes((ROOT / 'common/media/models_X/vehicles' / (stem + '.fbx')).read_bytes())
    geometry = next(n for n in walk(tree) if n[0] == 'Geometry')
    layer = next(n for n in geometry[2] if n[0] == 'LayerElementNormal')
    fields = {name: props for name, props, children in layer[2]}
    assert fields['MappingInformationType'] == [b'ByPolygonVertex'], stem + ': native Assimp drops per-vertex normal mapping'
    assert fields['ReferenceInformationType'] == [b'Direct'], stem + ': normal layer is not native-compatible Direct'
    assert 'NormalsIndex' not in fields, stem + ': stale indexed-normal layer'
    polygons = next(props[0] for name, props, children in geometry[2]
                    if name == 'PolygonVertexIndex')
    normals = fields['Normals'][0]
    assert len(normals) == len(polygons) * 3, stem + ': incomplete corner normals'
    for i in range(0, len(normals), 3):
        n = normals[i:i + 3]
        assert all(math.isfinite(c) for c in n) and abs(sum(c * c for c in n) - 1) < .001, stem + ': invalid normal'
    for axis in range(3):
        assert min(normals[axis::3]) < -.9 and max(normals[axis::3]) > .9, stem + ': normals collapsed or flipped to one direction'
print('Cortado native normals: complete Direct polygon-corner layers and varied unit vectors in all three bodies and both wheels')
