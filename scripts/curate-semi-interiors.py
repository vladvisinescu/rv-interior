#!/usr/bin/env python3
"""Curate the original semi pool without moving rooms or touching saved chunks.

Templates come from immutable B41 map tiles. Only the 25 existing 3x6 ground
footprints change; B42 metadata/room indexes and every other tile are retained.
The existing runtime expansion still provides their additional seven rows.
"""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / 'common/media/maps/vehicle_interior'
SOURCE = ROOT / 'upstream/RV_Interior/media/maps/vehicle_interior'
SELECTION = ROOT / 'tools/semi-interiors/selection.json'
MANIFEST = ROOT / 'docs/semi-interiors-map.json'


def palette_header(data, native):
    stream = BytesIO(data)
    stream.seek(8 if native else 4)
    count = struct.unpack('<i', stream.read(4))[0]
    palette = [stream.readline().decode('ascii').rstrip('\n') for _ in range(count)]
    return palette, data[stream.tell():]


def chunks(data, native):
    side, start = (32, 12) if native else (30, 4)
    offsets = struct.unpack_from('<' + 'Q' * (side * side), data, start)
    populated = [(i, offset) for i, offset in enumerate(offsets) if offset]
    for j, (i, offset) in enumerate(populated):
        end = populated[j + 1][1] if j + 1 < len(populated) else len(data)
        yield i, data[offset:end]


def records(data):
    p, index = 0, 0
    while p < len(data):
        count = struct.unpack_from('<i', data, p)[0]; p += 4
        if count == -1:
            index += struct.unpack_from('<i', data, p)[0]; p += 4
            continue
        assert count >= 1
        room = struct.unpack_from('<i', data, p)[0]; p += 4
        ids = struct.unpack_from('<' + 'i' * (count - 1), data, p); p += 4 * (count - 1)
        yield index, room, ids
        index += 1
    assert p == len(data)


def encode_records(rows, count):
    out, empty = bytearray(), 0
    for i in range(count):
        if i not in rows:
            empty += 1
            continue
        if empty:
            out += struct.pack('<ii', -1, empty); empty = 0
        room, ids = rows[i]
        out += struct.pack('<' + 'i' * (len(ids) + 2), len(ids) + 1, room, *ids)
    if empty:
        out += struct.pack('<ii', -1, empty)
    return bytes(out)


def templates(selection):
    palette, _ = palette_header((SOURCE / '78_44.lotheader').read_bytes(), False)
    wanted = {}
    for theme, (x, y) in selection['templates'].items():
        for dx in range(3):
            for dy in range(6):
                wanted[x + dx, y + dy, 0] = (theme, dx, dy)
    result = {theme: {} for theme in selection['templates']}
    for ci, raw in chunks((SOURCE / 'world_78_44.lotpack').read_bytes(), False):
        for i, _, ids in records(raw):
            pos = (23400 + ci // 30 * 10 + i // 10 % 10,
                   13200 + ci % 30 * 10 + i % 10, i // 100)
            if pos in wanted:
                theme, dx, dy = wanted[pos]
                result[theme][dx, dy] = tuple(palette[j] for j in ids)
    assert all(len(value) == 18 for value in result.values())
    return result


def build(selection, previous):
    assert selection['origin'] == [23400, 13200] and selection['stride'] == 60
    assert selection['grid'] == 5 and selection['size'] == [3, 6]
    assert len(selection['slots']) == 25
    source = templates(selection)
    edits = {}
    for slot, theme in enumerate(selection['slots']):
        assert theme in source
        x, y = 23400 + slot % 5 * 60, 13200 + slot // 5 * 60
        for (dx, dy), value in source[theme].items():
            edits[x + dx, y + dy, 0] = value
    converted = {row['path']: row for row in json.loads((ROOT / 'docs/map-conversion.json').read_text())['files']}
    assets, metadata = {}, {}
    for cx, cy in sorted({(x // 256, y // 256) for x, y, _ in edits}):
        stem = f'{cx}_{cy}'
        original = (MAP / f'{stem}.lotheader').read_bytes()
        palette, rest = palette_header(original, True)
        body_hash = hashlib.sha256(rest).hexdigest()
        if hashlib.sha256(original).hexdigest() != converted[f'{stem}.lotheader']['sha256']:
            assert previous and body_hash == previous['metadata_sha256'][stem], 'Original room metadata changed'
        metadata[stem] = body_hash
        palette += sorted({t for p, values in edits.items() if p[0] // 256 == cx and p[1] // 256 == cy for t in values} - set(palette))
        ids = {name: i for i, name in enumerate(palette)}
        assets[f'{stem}.lotheader'] = (b'LOTH' + struct.pack('<ii', 1, len(palette))
            + b''.join(name.encode('ascii') + b'\n' for name in palette) + rest)
        data = (MAP / f'world_{stem}.lotpack').read_bytes()
        output = bytearray(data[:12] + bytes(1024 * 8))
        applied = set()
        for ci, raw in chunks(data, True):
            rows = {i: (room, old_ids) for i, room, old_ids in records(raw)}
            changed = False
            for i, (room, old_ids) in rows.items():
                pos = (cx * 256 + ci // 32 * 8 + i // 8 % 8,
                       cy * 256 + ci % 32 * 8 + i % 8, i // 64)
                if pos in edits:
                    applied.add(pos)
                    new_ids = tuple(ids[t] for t in edits[pos])
                    changed |= new_ids != old_ids
                    rows[i] = (room, new_ids)
            struct.pack_into('<Q', output, 12 + ci * 8, len(output))
            output += encode_records(rows, 128) if changed else raw
        assert applied == {p for p in edits if p[0] // 256 == cx and p[1] // 256 == cy}, 'Missing target floor'
        assets[f'world_{stem}.lotpack'] = bytes(output)
    return assets, metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    selection = json.loads(SELECTION.read_text())
    previous = json.loads(MANIFEST.read_text()) if MANIFEST.is_file() else None
    assets, metadata = build(selection, previous)
    manifest = {'game_build': '42.21.0', 'selection': str(SELECTION.relative_to(ROOT)),
        'source': 'upstream/RV_Interior/media/maps/vehicle_interior/78_44',
        'metadata_sha256': metadata,
        'files': [{'path': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
                  for name, data in sorted(assets.items())]}
    text = json.dumps(manifest, indent=2) + '\n'
    if args.check:
        assert MANIFEST.read_text() == text, 'Semi curation manifest differs'
        for name, data in assets.items():
            assert (MAP / name).read_bytes() == data, 'Non-reproducible semi curation: ' + name
    else:
        for name, data in assets.items():
            (MAP / name).write_bytes(data)
        MANIFEST.write_text(text)
    print('Semi map: 25 original slots, living quarters/mixed furniture only; reproducible=' + str(args.check))


if __name__ == '__main__':
    main()
