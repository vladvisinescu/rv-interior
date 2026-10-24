#!/usr/bin/env python3
"""Build the dedicated approved Complete Repair Step-Van native B42 map."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAYOUT = ROOT / 'tools/stepvan-interior/layout.json'
MAP = ROOT / 'common/media/maps/vehicle_interior'
MANIFEST = ROOT / 'docs/stepvan-survival-map.json'
_spec = importlib.util.spec_from_file_location('rv_ford_encoder', ROOT / 'scripts/build-ford-interior.py')
_encoder = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_encoder)


def build(layout):
    width, length = layout['size']
    ox, oy = layout['origin']
    assert (width, length) == (3, 8)
    assert layout['grid'] == 5 and layout['stride'] == 60
    assert ox + 4 * layout['stride'] + width < 256
    assert oy + 4 * layout['stride'] + length + 1 < 256
    passages = set()
    for run in layout['clear_floor_runs']:
        assert 0 <= run['x'] < width and 0 <= run['y'] < length
        assert 1 <= run['length'] <= length - run['y']
        passages.update((run['x'], run['y'] + dy) for dy in range(run['length']))
    assert tuple(layout['entry']) in passages
    squares = {(x, y, 0): ['f_rvinterior1_0'] for x in range(256) for y in range(256)}
    rooms = []
    for row in range(5):
        for column in range(5):
            x, y = ox + column * 60, oy + row * 60
            rooms.append((x, y, width, length))
            for dx in range(width):
                for dy in range(length):
                    tile = ['floors_interior_tilesandwood_01_42']
                    if dx == 0:
                        tile.append('f_rvinterior1_62' if dy == 0 else 'f_rvinterior1_60')
                    elif dy == 0:
                        tile.append('f_rvinterior1_61')
                    if [dx, dy] == layout['entry']:
                        tile.append('lighting_indoor_01_0')
                    squares[x + dx, y + dy, 0] = tile
                    squares[x + dx, y + dy, 1] = ['floors_exterior_street_01_14']
            for dy in range(length):
                squares[x + width, y + dy, 0] += ['f_rvinterior1_40', 'overlay_grime_wall_01_0']
            for dx in range(width + 1):
                squares[x + dx, y + length, 0] += [
                    'f_rvinterior1_43' if dx == width else 'f_rvinterior1_41',
                    'overlay_grime_wall_01_3' if dx == width else 'overlay_grime_wall_01_1',
                ]
            for item in layout['furniture']:
                assert 0 <= item['x'] < width and 0 <= item['y'] < length
                assert (item['x'], item['y']) not in passages, 'Blocked passage'
                squares[x + item['x'], y + item['y'], 0].append(item['sprite'])
    assets = _encoder.encode_cell(layout['cell'], squares, rooms, layout['room_name'])
    assert layout['background_halo'] == 1
    black = {(x, y, 0): ['f_rvinterior1_0'] for x in range(256) for y in range(256)}
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            if dx or dy:
                assets.update(_encoder.encode_cell([layout['cell'][0] + dx, layout['cell'][1] + dy],
                                                   black, [], layout['room_name']))
    return assets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    layout = json.loads(LAYOUT.read_text())
    assets = build(layout)
    # Rebuilding these new cells may never overwrite a converted or Ford cell.
    occupied = json.loads((ROOT / 'docs/map-conversion.json').read_text())['files']
    occupied += json.loads((ROOT / 'docs/ford-workshop-map.json').read_text())['files']
    assert not set(assets) & {row['path'] for row in occupied}, 'Step-Van cell collision'
    manifest = {'game_build': '42.21.0', 'layout': str(LAYOUT.relative_to(ROOT)),
                'vehicle': 'Base.85chevyStepVanTheCompleteRepair',
                'origin': [layout['cell'][0] * 256 + layout['origin'][0],
                           layout['cell'][1] * 256 + layout['origin'][1]],
                'size': layout['size'], 'instances': 25,
                'files': [{'path': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
                          for name, data in sorted(assets.items())]}
    text = json.dumps(manifest, indent=2) + '\n'
    if args.check:
        assert MANIFEST.read_text() == text
        for name, data in assets.items():
            assert (MAP / name).read_bytes() == data, f'Non-reproducible Step-Van asset: {name}'
    else:
        for name, data in assets.items():
            (MAP / name).write_bytes(data)
        MANIFEST.write_text(text)
    print(f'Complete Repair native map: 25 independent 3x8 homes; reproducible={args.check}')


if __name__ == '__main__':
    main()
