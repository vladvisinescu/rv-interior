"""Independent motorhome normal-channel regression, including corrupt controls.

Unlike Cortado's discarded per-vertex index layout, the installed motorhome
per-corner indexed normals pass the actual B42 importer. Preserve that valid
contract, rather than rewriting supported assets to copy Cortado's encoding.
"""
import copy
import math
from pathlib import Path

from fbx_mesh import nodes, walk

ROOT = Path(__file__).resolve().parents[1]


def normal_vectors(geometry):
    fields = {n: p for n, p, children in geometry[2] if n == 'PolygonVertexIndex'}
    corners = len(fields['PolygonVertexIndex'][0])
    layers = [children for n, p, children in geometry[2] if n == 'LayerElementNormal']
    assert len(layers) == 1, 'one complete normal layer required'
    layer = {n: p for n, p, children in layers[0]}
    assert layer['MappingInformationType'] == [b'ByPolygonVertex'], 'native-tested per-corner mapping required'
    vectors = layer['Normals'][0]
    assert len(vectors) % 3 == 0
    if layer['ReferenceInformationType'] == [b'IndexToDirect']:
        indices = layer['NormalsIndex'][0]
        assert len(indices) == corners
        assert all(0 <= i < len(vectors) // 3 for i in indices)
        result = [vectors[i * 3:i * 3 + 3] for i in indices]
    else:
        assert layer['ReferenceInformationType'] == [b'Direct']
        assert len(vectors) == corners * 3
        result = [vectors[i:i + 3] for i in range(0, len(vectors), 3)]
    for vector in result:
        assert all(math.isfinite(v) for v in vector)
        assert abs(sum(v * v for v in vector) - 1) < .002, 'finite unit normal required'
    for axis in range(3):
        assert min(v[axis] for v in result) < -.9 and max(v[axis] for v in result) > .9, 'normal channel collapsed'
    return result


paths = sorted((ROOT / 'common/media/models_X/vehicles').glob('NW_Finished*.fbx'))
paths += [ROOT / 'common/media/models_X/vehicles' / ('NW_CamperWheel' + side + '.fbx') for side in ('Left', 'Right')]
assert len(paths) == (34 if __import__('json').loads((ROOT/'tools/motorhome/finished-native-assets.json').read_text()).get('assembly') else 10)
for path in paths:
    geometry = next(n for n in walk(nodes(path.read_bytes())) if n[0] == 'Geometry')
    normal_vectors(geometry)
    for fault in ('missing', 'collapsed', 'unsupported_mapping', 'bad_index'):
        broken = copy.deepcopy(geometry)
        layer = next(n for n in broken[2] if n[0] == 'LayerElementNormal')
        if fault == 'missing':
            broken[2].remove(layer)
        else:
            direct = next(p[0] for n, p, c in layer[2] if n == 'ReferenceInformationType') == b'Direct'
            index = next(i for i, n in enumerate(layer[2]) if n[0] == (
                'Normals' if fault == 'collapsed' or (fault == 'bad_index' and direct) else
                'MappingInformationType' if fault == 'unsupported_mapping' else 'NormalsIndex'))
            name, props, children = layer[2][index]
            value = tuple(0.0 for _ in props[0]) if fault == 'collapsed' else (
                b'ByVertice' if fault == 'unsupported_mapping' else
                props[0][:-3] if direct else tuple(999999 for _ in props[0]))
            layer[2][index] = (name, [value], children)
        try:
            normal_vectors(broken)
        except (AssertionError, KeyError):
            pass
        else:
            raise AssertionError(path.name + ': accepted ' + fault)
print('Motorhome import contract:',len(paths),'complete varied unit-normal channels;',4*len(paths),'corrupt/missing/mapping/index controls rejected')
