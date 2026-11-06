#!/usr/bin/env python3
"""Read-only source/payload audit; JSON to stdout, no game or save access.

Run: PYTHONDONTWRITEBYTECODE=1 python3 tools/audit-footprint.py > /tmp/rv-footprint.json
Sizes are logical bytes, not allocated disk space or runtime memory. Static
reference misses and identical content are review candidates, not deletion proof.
"""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / 'common/media/maps/vehicle_interior'


def files(root):
    return sorted(p for p in root.rglob('*') if p.is_file() and p.name != '.DS_Store')


def inventory(root):
    paths = files(root)
    return dict(files=len(paths), bytes=sum(p.stat().st_size for p in paths))


def registry():
    # Execute registration declarations against a host-only event stub. None of
    # the gameplay server/client handlers or native API callbacks are loaded.
    declarations = sorted((ROOT / 'common/media/lua/server').glob('*ServerDeal.lua'))
    code = ["package.path='common/media/lua/shared/?.lua;'..package.path",
            "Events=setmetatable({}, {__index=function() return {Add=function()end} end})",
            "require 'rvInteriorShared'"]
    code += ['dofile(' + json.dumps(str(p)) + ')' for p in declarations]
    code += ["local boot; Events.OnGameBoot={Add=function(f) boot=f end}",
             "dofile('common/media/lua/shared/rvInteriorNomadLiving.lua'); boot()",
             "local names={}; for name in pairs(RVInterior.interior) do names[#names+1]=name end; table.sort(names)",
             "for _,name in ipairs(names) do local p=RVInterior.interior[name]; "
             "if p.entryPoint then print(name..'\\t'..table.concat(p.entryPoint,',')) "
             "else print(name..'\\t'..RVInterior.getVehicleName(name)) end end"]
    result = subprocess.run(['/opt/homebrew/bin/lua', '-'], input='\n'.join(code),
                            cwd=ROOT, capture_output=True, text=True, check=True)
    pools, aliases = {}, defaultdict(list)
    for line in result.stdout.splitlines():
        name, value = line.split('\t')
        if ',' in value:
            pools[name] = dict(entry=list(map(int, value.split(','))))
        else:
            aliases[value].append(name)
    for name, pool in pools.items():
        pool['aliases'] = aliases[name]
    return pools


def decode_cell(header):
    data = header.read_bytes()
    assert data[:8] == b'LOTH\x01\x00\x00\x00'
    size = struct.unpack_from('<i', data, 8)[0]
    assert size >= 0
    pos, palette = 12, []
    for _ in range(size):
        end = data.index(b'\n', pos)
        palette.append(data[pos:end].decode('ascii'))
        pos = end + 1
    pack = header.with_name('world_' + header.stem + '.lotpack').read_bytes()
    assert pack[:12] == b'LOTP\x01\x00\x00\x00\x08\x00\x00\x00'
    offsets = struct.unpack_from('<1024Q', pack, 12)
    populated = [(i, offset) for i, offset in enumerate(offsets) if offset]
    positions = [offset for _, offset in populated]
    # Native conversion writes repeated EOF offsets for zero-length chunks.
    assert all(8204 <= offset <= len(pack) for offset in positions)
    assert all(a <= b for a, b in zip(positions, positions[1:]))
    cx, cy = map(int, header.stem.split('_'))
    counts, regions = Counter(), defaultdict(Counter)
    for j, (ci, offset) in enumerate(populated):
        end = populated[j + 1][1] if j + 1 < len(populated) else len(pack)
        pos, index = offset, 0
        while pos < end:
            count = struct.unpack_from('<i', pack, pos)[0]
            pos += 4
            if count == -1:
                empty = struct.unpack_from('<i', pack, pos)[0]
                assert empty > 0
                index += empty
                pos += 4
                continue
            assert count >= 1 and pos + count * 4 <= end
            # First integer is the room reference, followed by palette IDs.
            ids = struct.unpack_from('<' + 'i' * (count - 1), pack, pos + 4)
            assert all(0 <= value < len(palette) for value in ids)
            pos += count * 4
            tiles = tuple(palette[i] for i in ids)
            x = cx * 256 + ci // 32 * 8 + index // 8 % 8
            y = cy * 256 + ci % 32 * 8 + index % 8
            key = f'{x // 300}_{y // 300}'
            kind = 'black_only' if tiles == ('f_rvinterior1_0',) else 'other'
            counts[kind + '_records'] += 1
            counts[kind + '_record_bytes'] += (count + 1) * 4
            if 'f_rvinterior1_0' in tiles:
                counts['masked_records'] += 1
                counts['masked_additional_tile_ids'] += len(tiles) - 1
                counts['masked_street_underlay_ids'] += sum(t.startswith('blends_street_') for t in tiles)
            regions[key][kind + '_records'] += 1
            regions[key][kind + '_record_bytes'] += (count + 1) * 4
            index += 1
        assert pos == end
    assert sum(v for k, v in counts.items() if k.endswith('_record_bytes')) <= len(pack)
    return dict(stem=header.stem, bytes=sum(p.stat().st_size for p in
                [header, header.with_name('world_' + header.stem + '.lotpack'),
                 header.with_name('chunkdata_' + header.stem + '.bin')]),
                source_300_regions=sorted(regions), **counts), regions


def main():
    payload = files(ROOT / 'common') + files(ROOT / '42')
    original = ROOT / 'upstream/RV_Interior'
    report = dict(measurement='logical bytes; static source review; no runtime acceptance',
                  roots={name: inventory(ROOT / name) for name in
                         ['common', '42', 'upstream/RV_Interior', 'upstream/RV_Interior_Vanilla']},
                  categories={p.name: inventory(p) if p.is_dir() else
                              dict(files=1, bytes=p.stat().st_size)
                              for p in sorted((ROOT / 'common/media').iterdir())},
                  pools=registry())
    comparison = defaultdict(list)
    for p in files(original / 'media'):
        dest = ROOT / 'common/media' / p.relative_to(original / 'media')
        state = ('absent_at_original_path' if not dest.is_file() else
                 'identical' if p.read_bytes() == dest.read_bytes() else 'changed')
        comparison[state].append(str(p.relative_to(original)))
    source_paths = {p.relative_to(original / 'media') for p in files(original / 'media')}
    comparison['added'] = [str(p.relative_to(ROOT)) for p in files(ROOT / 'common/media')
                           if p.relative_to(ROOT / 'common/media') not in source_paths]
    report['comparison'] = dict(comparison)
    groups = defaultdict(list)
    for p in payload:
        groups[hashlib.sha256(p.read_bytes()).hexdigest()].append(p)
    report['duplicate_groups'] = sorted([
        dict(bytes_each=ps[0].stat().st_size, paths=[str(p.relative_to(ROOT)) for p in ps])
        for ps in groups.values() if len(ps) > 1], key=lambda row: -row['bytes_each'] * len(row['paths']))
    text = '\n'.join(p.read_text(errors='replace') for p in payload
                     if p.suffix in {'.txt', '.lua', '.info', '.json', '.vert', '.frag'})
    report['stem_reference_misses'] = [str(p.relative_to(ROOT)) for folder in
        ['models_X', 'textures', 'shaders'] for p in files(ROOT / 'common/media' / folder)
        if p.stem not in text]
    cells, regions = [], defaultdict(Counter)
    for header in sorted(MAP.glob('*.lotheader')):
        row, area = decode_cell(header)
        cells.append(row)
        for key, counts in area.items():
            regions[key].update(counts)
    report['map_cells'] = cells
    report['source_300_regions'] = dict(sorted(regions.items()))
    report['map_totals'] = dict(sum((Counter({k: v for k, v in c.items() if isinstance(v, int)})
                                   for c in cells), Counter()))
    report['authored_map_groups'] = {}
    for name in ['ford-workshop-map', 'stepvan-survival-map', 'nomad-interiors-map']:
        m = json.loads((ROOT / 'docs' / (name + '.json')).read_text())
        for row in m['files']:
            blob = (MAP / row['path']).read_bytes()
            assert len(blob) == row['bytes']
            assert hashlib.sha256(blob).hexdigest() == row['sha256']
        report['authored_map_groups'][name] = dict(files=len(m['files']),
                                                  bytes=sum(row['bytes'] for row in m['files']))
    legacy_cells = {p.stem for p in (original / 'media/maps/vehicle_interior').glob('*.lotheader')}
    claimed = {f"{p['entry'][0] // 300}_{p['entry'][1] // 300}" for p in report['pools'].values()
               if f"{p['entry'][0] // 300}_{p['entry'][1] // 300}" in legacy_cells}
    report['legacy_source_regions_without_registered_pool'] = sorted(legacy_cells - claimed)
    converted = {row['path'] for row in json.loads((ROOT / 'docs/map-conversion.json').read_text())['files']}
    report['converted_cells_without_registered_source_region_overlap'] = [c['stem'] for c in cells
        if c['stem'] + '.lotheader' in converted and not (set(c['source_300_regions']) & claimed)]
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
