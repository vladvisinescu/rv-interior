#!/usr/bin/env python3
"""Build a separate fresh-world package. Never installs, edits sources or saves."""
import argparse
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'tools/slim/selection.json'


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


codec = module('slim_codec', 'scripts/curate-semi-interiors.py')
curator = module('slim_policy', 'scripts/curate-interiors.py')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(root):
    return {str(p.relative_to(root)): dict(bytes=p.stat().st_size, sha256=digest(p.read_bytes()))
            for p in sorted(root.rglob('*')) if p.is_file() and p.name != '.DS_Store'}


def plan(config, source):
    selection = deepcopy(source)
    removed = set(config['removed_pools'])
    assert removed == {'Base.BoatMotor', 'Base.BoatSailingYacht'}
    regions, edits, changes = [], {}, []
    for pool in source['pools']:
        if pool['vehicle'] in removed:
            # These original pools each own a complete B41 300-tile source region.
            x, y = pool['origin'][:2]
            regions.append((x // 300 * 300, y // 300 * 300, 300, 300))
    assert len(regions) == 2
    selection['pools'] = [p for p in selection['pools'] if p['vehicle'] not in removed]
    for pool in selection['pools']:
        if pool.get('fixed'):
            continue
        empty = set(pool['slots']) & source['empty_library'].keys()
        assert len(empty) == 1
        fallback = next(iter(empty))
        for i, theme in enumerate(pool['slots']):
            if theme not in config['cargo_layouts']:
                continue
            pool['slots'][i] = fallback
            changes.append(dict(pool=pool['vehicle'], slot=i + 1, before=theme, after=fallback))
            ox = pool['origin'][0] + i % 5 * 60 - pool['entry'][0]
            oy = pool['origin'][1] + i // 5 * 60 - pool['entry'][1]
            for cell in pool['templates'][fallback]:
                if not cell.get('runtime_extension'):
                    key = (ox + cell['x'], oy + cell['y'], cell['z'])
                    assert key not in edits
                    edits[key] = tuple(cell['tiles'])
        pool['restricted'] = {k: v for k, v in pool['restricted'].items()
                              if k not in config['cargo_layouts']}
    assert set(c['before'] for c in changes) == set(config['cargo_layouts'])
    return selection, regions, edits, changes


def in_region(x, y, regions):
    return any(rx <= x < rx + w and ry <= y < ry + h for rx, ry, w, h in regions)


def prune_cell(stem, header, pack, regions, edits):
    """Crop removed regions and replace exact ground footprints; retain native IDs.

    Header room/building/roof metadata and square room references outside removed
    regions remain intact. Unused palette entries are compacted only in changed
    cells. Dormant room definitions in a shared cell are deliberately retained.
    """
    palette, metadata = codec.palette_header(header, True)
    cx, cy = map(int, stem.split('_'))
    targets = {p: ts for p, ts in edits.items() if p[0] // 256 == cx and p[1] // 256 == cy}
    regions = [(x, y, w, h) for x, y, w, h in regions
               if x < (cx + 1) * 256 and x + w > cx * 256 and y < (cy + 1) * 256 and y + h > cy * 256]
    if not regions and not targets:
        return (header, pack), dict(removed_records=0, replaced_squares=0,
                                    native_metadata_sha256=digest(metadata))
    palette += sorted({t for ts in targets.values() for t in ts} - set(palette))
    ids = {name: i for i, name in enumerate(palette)}
    blocks, used, found = [], set(), set()
    removed, replaced, kept = 0, 0, 0
    for ci, raw in codec.chunks(pack, True):
        rows = {}
        for index, room, old in codec.records(raw):
            x = cx * 256 + ci // 32 * 8 + index // 8 % 8
            y = cy * 256 + ci % 32 * 8 + index % 8
            pos = (x, y, index // 64)
            if in_region(x, y, regions):
                removed += 1
                continue
            if pos in targets:
                new = tuple(ids[t] for t in targets[pos])
                found.add(pos)
                replaced += new != old
            else:
                new = old
            rows[index] = (room, new)
            used.update(new)
            kept += 1
        blocks.append((ci, rows, curator.record_span(raw)))
    assert found == targets.keys(), ('Replacement outside compiled floor', stem, targets.keys() - found)
    stats = dict(removed_records=removed, replaced_squares=replaced,
                 native_metadata_sha256=digest(metadata))
    if not removed and not replaced:
        return (header, pack), stats
    if not kept:
        assert removed > 0
        return None, stats
    used = sorted(used)
    remap = {old: new for new, old in enumerate(used)}
    new_header = b'LOTH' + struct.pack('<ii', 1, len(used))
    new_header += b''.join(palette[i].encode('ascii') + b'\n' for i in used) + metadata
    output = bytearray(pack[:12] + bytes(1024 * 8))
    for ci, rows, span in blocks:
        struct.pack_into('<Q', output, 12 + ci * 8, len(output))
        rows = {i: (room, tuple(remap[t] for t in tiles)) for i, (room, tiles) in rows.items()}
        output += codec.encode_records(rows, span)
    return (new_header, bytes(output)), stats


def build(output, shared_empty=False):
    local = ROOT / '.local'
    assert local.resolve() == local, 'Refuse a symlinked development root'
    output = output.resolve()
    assert local in output.parents and not output.exists(), 'Output must be a new directory under .local/'
    config = json.loads(CONFIG.read_text())
    assert config['fresh_world_only'] and config['mod_id'] != 'RVInteriorRepair'
    source = json.loads((ROOT / 'tools/interior-curation/selection.json').read_text())
    selection, regions, edits, changes = plan(config, source)
    shared_data, runtime_changes = None, []
    if shared_empty:
        sharing = module('slim_shared_empty', 'tools/slim/shared_empty.py')
        selection, shared_data, retired_regions = sharing.plan(selection)
        regions += retired_regions
        edits = {p: ts for p, ts in edits.items() if not in_region(p[0], p[1], retired_regions)}
        config['mod_id'] = 'RVInteriorRepairSlimShared'
        config['name'] = 'Nomad Wheels - Shared Empty Rooms'
        config['shared_empty_capacity'] = 25
    output.mkdir(parents=True)
    package = output / config['mod_id']
    for folder in ('common', '42'):
        shutil.copytree(ROOT / folder, package / folder, ignore=shutil.ignore_patterns(
            '.DS_Store', 'vehicle_interior_basements', 'rvi_b_*.pzby', 'rvInteriorBasementLocations.lua'))
    map_root = package / 'common/media/maps/vehicle_interior'
    static_map = ROOT / 'tools/static-map/vehicle_interior'
    shutil.copytree(static_map, map_root,
                    ignore=shutil.ignore_patterns('.DS_Store'))
    before = inventory(package)
    for name in config['removed_registration_files']:
        (package / 'common/media/lua/server' / name).unlink()
    policy = package / 'common/media/lua/shared/rvInteriorCuratedLayouts.lua'
    policy.write_text(curator.allocation_lua(selection))
    if shared_empty:
        runtime_changes = sharing.integrate(package, shared_data)
    modified, deleted = {}, []
    for header_path in sorted(map_root.glob('*.lotheader')):
        stem = header_path.stem
        pack_path = map_root / ('world_' + stem + '.lotpack')
        old_header, old_pack = header_path.read_bytes(), pack_path.read_bytes()
        assets, stats = prune_cell(stem, old_header, old_pack, regions, edits)
        if assets is None:
            for p in (header_path, pack_path, map_root / ('chunkdata_' + stem + '.bin')):
                deleted.append(p.name)
                p.unlink()
            modified[stem] = stats
        elif assets != (old_header, old_pack):
            header_path.write_bytes(assets[0])
            pack_path.write_bytes(assets[1])
            modified[stem] = stats
    info = package / '42/mod.info'
    lines = info.read_text().splitlines()
    overrides = dict(name=config['name'], id=config['mod_id'],
                     description='Fresh worlds only. Walkable living/empty interiors; no boats or themed cargo. '
                     'Private repair fork of RV Interior 1.4.14 by Maxwelt and RobRendell. '
                     'Enable only one RV Interior version. Existing saves require the full repair.')
    if shared_empty:
        overrides['description'] = overrides['description'].replace('Walkable living/empty interiors;',
            'Walkable living interiors and shared empty rooms (25 per shared footprint);')
    info.write_text('\n'.join(k + '=' + overrides[k] if k in overrides else line
                              for line in lines for k in [line.partition('=')[0]]) + '\n')
    shutil.copy2(ROOT / 'UPSTREAM.md', package / 'UPSTREAM.md')
    (package / 'SLIM-README.txt').write_text(
        config['name'] + ' / ' + config['mod_id'] + '\n\n'
        'Create a NEW world with this mod enabled and vehicle_interior selected.\n'
        'Use only one RV Interior version. Do not add this package to an existing save.\n'
        'The full RVInteriorRepair package remains the choice for older saves.\n'
        + ('Shared empty footprints have 25 independently owned rooms across compatible families.\n'
           'This layout is incompatible with saves from earlier slim builds.\n' if shared_empty else '') +
        'Boats have no interiors here. Cargo variants become same-footprint empty rooms.\n'
        'Ordinary living layouts, fixed homes and exact compatible vehicle aliases remain.\n'
        'Compatibility follows registered canonical pools; unknown vehicles are not guessed.\n'
        'Build 42.21.0. Native gameplay acceptance for this slim package is pending.\n'
        'Original RV Interior 1.4.14 by Maxwelt and RobRendell; see UPSTREAM.md.\n')
    shipped = inventory(package)
    runtime = {k: v for k, v in shipped.items() if k.startswith(('common/', '42/'))}
    catalog = json.loads((ROOT / 'docs/interior-pruning-20261025/catalog.json').read_text())
    active = {t for p in selection['pools'] for t in p.get('slots', []) if t}
    active |= {t for p in selection['pools'] for t in p.get('retained', [])}
    layouts = [dict(id=r['id'], title=r['title'], size=r['size'])
               for r in catalog['layouts'] if r['id'] in active]
    manifest = dict(version=1, config=config, source_payload=before, files=shipped,
                    source_bytes=sum(r['bytes'] for r in before.values()),
                    runtime_bytes=sum(r['bytes'] for r in runtime.values()),
                    cargo_replacements=changes, boat_regions=regions,
                    changed_cells=modified, deleted_map_files=deleted,
                    remaining_catalog_layouts=layouts,
                    shared_empty=shared_data, runtime_changes=runtime_changes,
                    additional_fixed_layouts=[],
                    note='Shared-cell native metadata retained; physical boat tiles removed. No installation or native test.')
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    # A deterministic archive supports reproducible package/hash review.
    archive = output / (config['mod_id'] + '.zip')
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for relative in shipped:
            entry = zipfile.ZipInfo(config['mod_id'] + '/' + relative, (2026, 11, 6, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, (package / relative).read_bytes(), compresslevel=9)
    for relative, row in before.items():
        path = ROOT / relative
        if relative.startswith('common/media/maps/vehicle_interior/'):
            path = static_map / path.name
        assert digest(path.read_bytes()) == row['sha256'], 'Source payload changed during build'
    print(json.dumps(dict(package=str(package), archive=str(archive), archive_bytes=archive.stat().st_size,
                          source_bytes=manifest['source_bytes'], runtime_bytes=manifest['runtime_bytes'],
                          saved_bytes=manifest['source_bytes'] - manifest['runtime_bytes'],
                          cargo_slots=len(changes), changed_cells=len(modified),
                          removed_cell_triplets=len(deleted) // 3), indent=2))
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New build directory under ignored .local/')
    parser.add_argument('--shared-empty-pools', action='store_true', help='Fresh-world shared empty-room variant')
    args = parser.parse_args()
    build(args.output, args.shared_empty_pools)
