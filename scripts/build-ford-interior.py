#!/usr/bin/env python3
"""Build a dedicated B42.21 native map cell. No runtime furniture spawning.

Layout furniture reuses upstream semi living-quarters art and vanilla tile IDs.
The LOTH/LOTP v1 format follows the installed game's POTLotHeader.save and
POTLotPack.saveChunk. Upstream and all original converted cells stay untouched.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent.parent
LAYOUT = ROOT / 'tools/ford-interior/layout.json'
MAP = ROOT / 'common/media/maps/vehicle_interior'
MANIFEST = ROOT / 'docs/ford-workshop-map.json'


def build(layout):
    width, length = layout['size']
    ox, oy = layout['origin']
    passages = set()
    for run in layout['clear_floor_runs']:
        assert 0 <= run['x'] < width and 0 <= run['y'] < length
        assert 1 <= run['length'] <= length - run['y']
        passages.update((run['x'], run['y'] + dy) for dy in range(run['length']))
    assert tuple(layout['entry']) in passages
    assert (width, length) == (3, 13)
    assert ox + 4 * layout['stride'] + width < 256
    assert oy + 4 * layout['stride'] + length + 1 < 256
    squares, rooms = {}, []
    # The native black floor is already part of this mod's tile set.
    for x in range(256):
        for y in range(256):
            squares[x, y, 0] = ['f_rvinterior1_0']
    for row in range(layout['grid']):
        for column in range(layout['grid']):
            x, y = ox + column * layout['stride'], oy + row * layout['stride']
            rooms.append((x, y, width, length))
            for dx in range(width):
                for dy in range(length):
                    tile = ['floors_interior_tilesandwood_01_42']
                    if dx == 0:
                        tile.append('f_rvinterior1_62' if dy == 0 else 'f_rvinterior1_60')
                    elif dy == 0:
                        tile.append('f_rvinterior1_61')
                    # Keep the room switch reachable beside the entry; use the
                    # north-wall native switch orientation.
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
                assert 0 <= item['x'] < width and 0 <= item['y'] < length, 'Furniture outside room'
                assert (item['x'], item['y']) not in passages, 'Blocked passage'
                squares[x + item['x'], y + item['y'], 0].append(item['sprite'])
    assets = encode_cell(layout['cell'], squares, rooms, layout['room_name'])
    # These rooms reach the cell edges. A static native halo keeps generated
    # terrain out of view without shifting persistent interior coordinates.
    assert layout['background_halo'] == 1
    black = {(x, y, 0): ['f_rvinterior1_0'] for x in range(256) for y in range(256)}
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            if dx or dy:
                cell = [layout['cell'][0] + dx, layout['cell'][1] + dy]
                assets.update(encode_cell(cell, black, [], layout['room_name']))
    return assets


def encode_cell(cell, squares, rooms, room_name):
    palette = sorted({sprite for tiles in squares.values() for sprite in tiles})
    tile_ids = {sprite: i for i, sprite in enumerate(palette)}
    integer = lambda *values: struct.pack('<' + 'i' * len(values), *values)
    header = bytearray(b'LOTH' + integer(1, len(palette)))
    for sprite in palette:
        header += sprite.encode('ascii') + b'\n'
    header += integer(8, 8, 0, 1, len(rooms))
    for x, y, w, h in rooms:
        # One real room/building per vehicle: native IDs never pass through Lua.
        header += room_name.encode('ascii') + b'\n' + integer(0, 1, x, y, w, h, 0)
    header += integer(len(rooms))
    for i in range(len(rooms)):
        header += integer(1, i)
    header += bytes(32 * 32)  # No zombie density in reserved interior cells.
    pack = bytearray(b'LOTP' + integer(1, 8) + bytes(1024 * 8))
    for cx in range(32):
        for cy in range(32):
            struct.pack_into('<Q', pack, 12 + (cx * 32 + cy) * 8, len(pack))
            empty = 0
            for z in range(2):
                for dx in range(8):
                    for dy in range(8):
                        tiles = squares.get((cx * 8 + dx, cy * 8 + dy, z))
                        if tiles is None:
                            empty += 1
                            continue
                        if empty:
                            pack += integer(-1, empty)
                            empty = 0
                        # POT emits -1 here; the engine resolves room IDs from LOTH.
                        pack += integer(len(tiles) + 1, -1, *(tile_ids[t] for t in tiles))
            if empty:
                pack += integer(-1, empty)
    name = '_'.join(map(str, cell))
    return {f'{name}.lotheader': bytes(header), f'world_{name}.lotpack': bytes(pack),
            f'chunkdata_{name}.bin': struct.pack('>h', 1) + bytes(1024)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify reproducible assets without writing')
    args = parser.parse_args()
    layout = json.loads(LAYOUT.read_text())
    assets = build(layout)
    manifest = {'game_build': '42.21.0', 'layout': str(LAYOUT.relative_to(ROOT)),
                'origin': [layout['cell'][0] * 256 + layout['origin'][0],
                           layout['cell'][1] * 256 + layout['origin'][1]],
                'size': layout['size'], 'instances': 25,
                'files': [{'path': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
                          for name, data in sorted(assets.items())]}
    text = json.dumps(manifest, indent=2) + '\n'
    if args.check:
        assert MANIFEST.read_text() == text, 'Ford map manifest differs from layout'
        for name, data in assets.items():
            assert (MAP / name).read_bytes() == data, f'Non-reproducible Ford map: {name}'
    else:
        for name, data in assets.items():
            (MAP / name).write_bytes(data)
        MANIFEST.write_text(text)
    print(f'Ford native map: 25 identical 3x13 workshop homes; reproducible={args.check}')


if __name__ == '__main__':
    main()
