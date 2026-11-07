#!/usr/bin/env python3
"""Host validation only: does not reproduce the PZ runtime."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
LUA = Path('/opt/homebrew/bin/lua')
LUAC = Path('/opt/homebrew/bin/luac')
for tool in (LUA, LUAC):
    if not tool.is_file():
        raise SystemExit(f'Missing local Lua tool: {tool}')

manifest = json.loads((ROOT / 'upstream/manifest.json').read_text())
expected = {row['path'] for row in manifest['files']}
actual = {f.relative_to(ROOT / 'upstream').as_posix()
          for f in (ROOT / 'upstream').rglob('*')
          if f.is_file() and f.name not in ('manifest.json', '.DS_Store')}
if actual != expected:
    raise SystemExit('Upstream reference inventory changed')
for row in manifest['files']:
    data = (ROOT / 'upstream' / row['path']).read_bytes()
    if len(data) != row['bytes'] or hashlib.sha256(data).hexdigest() != row['sha256']:
        raise SystemExit(f"Upstream reference changed: {row['path']}")

map_manifest_path = ROOT / 'docs/map-conversion.json'
if map_manifest_path.is_file():
    converted = json.loads(map_manifest_path.read_text())
    map_root = ROOT / 'common/media/maps/vehicle_interior'
    authored = [('docs/ford-workshop-map.json', 'scripts/build-ford-interior.py'),
                ('docs/stepvan-survival-map.json', 'scripts/build-stepvan-interior.py'),
                ('docs/nomad-interiors-map.json', 'tools/motorhome/interiors/build-maps.py')]
    extra = [row for manifest_name, _ in authored
             if (ROOT / manifest_name).is_file()
             for row in json.loads((ROOT / manifest_name).read_text())['files']]
    curations = [('docs/semi-interiors-map.json', 'scripts/curate-semi-interiors.py'),
                 ('docs/stepvan-interiors-map.json', 'scripts/curate-stepvan-interiors.py')]
    if (ROOT / 'docs/interior-curation-map.json').is_file():
        # This single overlay includes and supersedes both earlier curations.
        curations = [('docs/interior-curation-map.json', 'scripts/curate-interiors.py')]
    curated = [row for manifest_name, _ in curations
               if (ROOT / manifest_name).is_file()
               for row in json.loads((ROOT / manifest_name).read_text())['files']]
    overlays = {row['path']: row for row in curated}
    if len(overlays) != len(curated):
        raise SystemExit('Map curations overlap; combine their builders explicitly')
    if not overlays.keys() <= {row['path'] for row in converted['files']}:
        raise SystemExit('Map curation includes a non-converted map file')
    if {p.name for p in map_root.iterdir() if p.is_file()} != {r['path'] for r in converted['files'] + extra}:
        raise SystemExit('Converted map inventory changed')
    for row in [overlays.get(row['path'], row) for row in converted['files']] + extra:
        data = (map_root / row['path']).read_bytes()
        if len(data) != row['bytes'] or hashlib.sha256(data).hexdigest() != row['sha256']:
            raise SystemExit(f"Converted map checksum mismatch: {row['path']}")
    for manifest_name, builder in authored:
        if (ROOT / manifest_name).is_file():
            subprocess.run(['python3', str(ROOT / builder), '--check'], check=True)
    for manifest_name, builder in curations:
        if (ROOT / manifest_name).is_file():
            subprocess.run(['python3', str(ROOT / builder), '--check'], check=True)
payloads = [mod / version for mod in (ROOT, ROOT / 'packages/Cortado')
            for version in ('common', '42')]
for payload in payloads:
    for path in payload.rglob('*'):
        if path.is_file() and path.suffix in ('.java', '.class', '.jar'):
            raise SystemExit(f'Development Java tooling leaked into runtime payload: {path}')

files = sorted(path for payload in payloads for path in payload.rglob('*.lua'))
translations = sorted(path for payload in payloads
                      for path in (payload / 'media/lua/shared/Translate').rglob('*.json'))
for path in translations:
    entries = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(entries, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in entries.items()):
        raise SystemExit(f'Invalid translation dictionary: {path}')
for path in files:
    subprocess.run([str(LUAC), '-p', str(path)], check=True)
for path in sorted((ROOT / 'scripts').glob('*.sh')):
    subprocess.run(['/bin/bash', '-n', str(path)], check=True)
specs = sorted((ROOT / 'tests').glob('*_spec.lua'))
for path in specs:
    subprocess.run([str(LUA), '-e', 'unpack = unpack or table.unpack', str(path)],
                   cwd=ROOT, check=True)
python_specs = sorted((ROOT / 'tests').glob('*_spec.py'))
for path in python_specs:
    subprocess.run(['python3', str(path)], cwd=ROOT, check=True)
print(f'[RVInteriorRepair] Upstream hashes verified; {len(files)} Lua files parsed; '
      f'{len(translations)} translation tables parsed; {len(specs)} Lua and {len(python_specs)} Python host specs passed. Native checks remain separate.')
