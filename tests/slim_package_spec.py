"""Behavioral checks for region removal, safe empty fallback and retained rooms."""
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('slim_build_test', ROOT / 'scripts/build-slim.py')
slim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(slim)


def fixture(rows):
    palette = ['kept', 'cargo', 'empty_floor', 'unused']
    metadata = b'native room/building/roof bytes must stay exact'
    header = b'LOTH' + struct.pack('<ii', 1, len(palette))
    header += b''.join(t.encode() + b'\n' for t in palette) + metadata
    # Independent fixture encoder; upper floors exercise all-Z boat cropping.
    raw, index = bytearray(), 0
    for wanted, room, tile in rows:
        if wanted > index:
            raw += struct.pack('<ii', -1, wanted - index)
        raw += struct.pack('<iii', 2, room, tile)
        index = wanted + 1
    raw += struct.pack('<ii', -1, 128 - index)
    pack = bytearray(b'LOTP' + struct.pack('<ii', 1, 8) + bytes(8192))
    struct.pack_into('<Q', pack, 12, 8204)
    pack += raw
    return header, bytes(pack), metadata


def decode(header, pack):
    stream = BytesIO(header)
    assert stream.read(8) == b'LOTH\x01\x00\x00\x00'
    count = struct.unpack('<i', stream.read(4))[0]
    palette = [stream.readline().decode().rstrip('\n') for _ in range(count)]
    metadata = stream.read()
    pos, index, rows = struct.unpack_from('<Q', pack, 12)[0], 0, {}
    while pos < len(pack):
        n = struct.unpack_from('<i', pack, pos)[0]
        pos += 4
        if n == -1:
            index += struct.unpack_from('<i', pack, pos)[0]
            pos += 4
        else:
            values = struct.unpack_from('<' + 'i' * n, pack, pos)
            rows[index] = (values[0], tuple(palette[t] for t in values[1:]))
            pos += n * 4
            index += 1
    assert pos == len(pack) and index == 128
    return rows, metadata, palette


header, pack, metadata = fixture([(0, 11, 0), (1, 12, 1), (2, 13, 0), (64, 14, 0), (65, 15, 0)])
assets, stats = slim.prune_cell('0_0', header, pack, [(0, 0, 1, 1)], {(0, 1, 0): ('empty_floor',)})
rows, after_meta, palette = decode(*assets)
assert rows == {1: (12, ('empty_floor',)), 2: (13, ('kept',)), 65: (15, ('kept',))}
assert metadata == after_meta and set(palette) == {'kept', 'empty_floor'}
assert stats['removed_records'] == 2 and stats['replaced_squares'] == 1
assert slim.prune_cell('0_0', header, pack, [], {})[0] == (header, pack), 'Unrelated cell changed'
header, pack, _ = fixture([(0, 11, 0), (64, 14, 0)])
assert slim.prune_cell('0_0', header, pack, [(0, 0, 1, 1)], {})[0] is None
try:
    slim.prune_cell('0_0', header, pack, [], {(7, 7, 0): ('empty_floor',)})
except AssertionError:
    pass
else:
    raise AssertionError('A missing replacement floor was silently accepted')

source = json.loads((ROOT / 'tools/interior-curation/selection.json').read_text())
config = json.loads((ROOT / 'tools/slim/selection.json').read_text())
selection, regions, edits, changes = slim.plan(config, source)
assert len(changes) == 166 and len(edits) == 3468
assert {c['before'] for c in changes} == set(config['cargo_layouts'])
assert {p['vehicle'] for p in source['pools']} - {p['vehicle'] for p in selection['pools']} == set(config['removed_pools'])
old_pools = {p['vehicle']: p for p in source['pools']}
for pool in selection['pools']:
    old = old_pools[pool['vehicle']]
    if pool.get('fixed'):
        assert pool == old
        continue
    assert len(pool['slots']) == 25 and pool['blocked'] == old['blocked']
    for i, theme in enumerate(pool['slots']):
        before = old['slots'][i]
        if before in config['cargo_layouts']:
            assert theme in source['empty_library']
            assert source['empty_library'][theme]['size'] == pool['size']
        else:
            assert theme == before, 'Ordinary living design or quarantined identity changed'
    assert not (set(pool['slots']) & config['cargo_layouts'].keys())
assert 'Base.BoatMotor' not in slim.curator.allocation_lua(selection)
assert 'Base.BoatSailingYacht' not in slim.curator.allocation_lua(selection)
assert source == json.loads((ROOT / 'tools/interior-curation/selection.json').read_text()), 'Plan mutated source data'
print('Slim package: all-Z region removal, exact unrelated data/native IDs, palette compaction, missing-floor rejection; 166 same-size empty fallbacks; living/fixed homes and source policy preserved')
