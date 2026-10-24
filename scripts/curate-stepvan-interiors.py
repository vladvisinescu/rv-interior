#!/usr/bin/env python3
"""Prune cardboard/trashed Chevy interiors while preserving all 25 native rooms.

Development only. The exact original 2x4 ground templates are copied into the
existing Chevy slots; native metadata, room references and all other tiles stay.
Complete Repair's authored home and the separate SWAT pool are not involved.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / 'common/media/maps/vehicle_interior'
SOURCE = ROOT / 'upstream/RV_Interior/media/maps/vehicle_interior'
SELECTION = ROOT / 'tools/stepvan-interiors/selection.json'
MANIFEST = ROOT / 'docs/stepvan-interiors-map.json'

# Share the already-tested native/legacy codecs, without running semi curation.
spec = importlib.util.spec_from_file_location('semi_map_codec', ROOT / 'scripts/curate-semi-interiors.py')
codec = importlib.util.module_from_spec(spec)
spec.loader.exec_module(codec)


def templates(selection):
    palette, _ = codec.palette_header((SOURCE / '82_41.lotheader').read_bytes(), False)
    wanted = {(x + dx, y + dy, 0): (theme, dx, dy)
              for theme, (x, y) in selection['templates'].items()
              for dx in range(2) for dy in range(4)}
    result = {theme: {} for theme in selection['templates']}
    for ci, raw in codec.chunks((SOURCE / 'world_82_41.lotpack').read_bytes(), False):
        for i, _, ids in codec.records(raw):
            pos = (24600 + ci // 30 * 10 + i // 10 % 10,
                   12300 + ci % 30 * 10 + i % 10, i // 100)
            if pos in wanted:
                theme, dx, dy = wanted[pos]
                result[theme][dx, dy] = tuple(palette[j] for j in ids)
    assert all(len(value) == 8 for value in result.values())
    return result


def build(selection, previous):
    assert selection['origin'] == [24600, 12300] and selection['stride'] == 60
    assert selection['grid'] == 5 and selection['size'] == [2, 4]
    assert len(selection['slots']) == 25
    source = templates(selection)
    assert set(source) == {'empty', 'oak_double_bed', 'cold_storage', 'bed_toaster'}
    edits = {}
    for slot, theme in enumerate(selection['slots']):
        assert theme in source
        x, y = 24600 + slot % 5 * 60, 12300 + slot // 5 * 60
        for (dx, dy), value in source[theme].items():
            edits[x + dx, y + dy, 0] = value
    converted = {row['path']: row for row in json.loads((ROOT / 'docs/map-conversion.json').read_text())['files']}
    assets, metadata = {}, {}
    for cx, cy in sorted({(x // 256, y // 256) for x, y, _ in edits}):
        stem = f'{cx}_{cy}'
        original = (MAP / f'{stem}.lotheader').read_bytes()
        palette, rest = codec.palette_header(original, True)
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
        for ci, raw in codec.chunks(data, True):
            rows = {i: (room, old_ids) for i, room, old_ids in codec.records(raw)}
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
            output += codec.encode_records(rows, 128) if changed else raw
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
        'source': 'upstream/RV_Interior/media/maps/vehicle_interior/82_41',
        'metadata_sha256': metadata,
        'files': [{'path': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
                  for name, data in sorted(assets.items())]}
    text = json.dumps(manifest, indent=2) + '\n'
    if args.check:
        assert MANIFEST.read_text() == text, 'Step-Van curation manifest differs'
        for name, data in assets.items():
            assert (MAP / name).read_bytes() == data, 'Non-reproducible Step-Van curation: ' + name
    else:
        for name, data in assets.items():
            (MAP / name).write_bytes(data)
        MANIFEST.write_text(text)
    print('Shared Chevy map: 25 original slots, empty/oak bed/cold storage/bed-toaster only; reproducible=' + str(args.check))


if __name__ == '__main__':
    main()
