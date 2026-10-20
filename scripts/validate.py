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

files = sorted((ROOT / 'common').rglob('*.lua')) + sorted((ROOT / '42').rglob('*.lua'))
translations = sorted((ROOT / 'common/media/lua/shared/Translate').rglob('*.txt'))
for path in files + translations:
    subprocess.run([str(LUAC), '-p', str(path)], check=True)
for path in sorted((ROOT / 'scripts').glob('*.sh')):
    subprocess.run(['/bin/bash', '-n', str(path)], check=True)
specs = sorted((ROOT / 'tests').glob('*_spec.lua'))
for path in specs:
    subprocess.run([str(LUA), '-e', 'unpack = unpack or table.unpack', str(path)],
                   cwd=ROOT, check=True)
print(f'[RVInteriorRepair] Upstream hashes verified; {len(files)} Lua files parsed; '
      f'{len(translations)} translation tables parsed; {len(specs)} host specs passed. Native checks remain separate.')
