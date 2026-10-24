#!/usr/bin/env python3
"""Development only: invoke PZ's native converter, verify, then optionally install."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
SUPPORTED_GAME_JAR_SHA256 = 'e1a69eb743ede60b213a0fe7f8b83d4fcab773036d256cc4543a336f3b058a33'
COMPILER_VERSION = '3.44.0'
COMPILER_SHA256 = '14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--game', type=Path, default=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app'))
parser.add_argument('--install', action='store_true', help='Replace only this project\'s working interior map after verification')
args = parser.parse_args()
game = args.game.resolve()
architecture = 'aarch64' if platform.machine() == 'arm64' else 'x86_64'
java = game / f'Contents/PlugIns/jre-{architecture}/Contents/Home/bin/java'
game_jar = game / 'Contents/Java/projectzomboid.jar'
if not java.is_file() or not game_jar.is_file():
    raise SystemExit('Expected the isolated Mac game bundle with its existing runtime and projectzomboid.jar')
if hashlib.sha256(game_jar.read_bytes()).hexdigest() != SUPPORTED_GAME_JAR_SHA256:
    raise SystemExit('Converter wrapper verified only against the recorded B42.21.0 game archive')
source = ROOT / 'upstream/RV_Interior/media/maps/vehicle_interior'
active = ROOT / 'common/media/maps/vehicle_interior'
local = ROOT / '.local'
tools = local / 'tools'
tools.mkdir(parents=True, exist_ok=True)
compiler = tools / f'ecj-{COMPILER_VERSION}.jar'
if not compiler.exists():
    url = f'https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/{COMPILER_VERSION}/{compiler.name}'
    with urllib.request.urlopen(url, timeout=30) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != COMPILER_SHA256:
        raise SystemExit('Compiler download checksum mismatch')
    compiler.write_bytes(payload)
if hashlib.sha256(compiler.read_bytes()).hexdigest() != COMPILER_SHA256:
    raise SystemExit('Cached compiler checksum mismatch')

run = Path(tempfile.mkdtemp(prefix='map-conversion-', dir=local))
classes = run / 'classes'
classes.mkdir()
subprocess.run([str(java), '-jar', str(compiler), '-25', '-cp', str(game_jar),
                '-d', str(classes), str(ROOT / 'tools/RVMapConvert.java')], check=True)
output = run / 'output'
log = run / 'converter.log'
with log.open('w') as stream:
    subprocess.run([str(java), '-Xmx2g', '-Djava.awt.headless=true', '-cp', f'{classes}:{game_jar}',
                    'zombie.pot.RVMapConvert', str(source), str(output), str(run / 'cache')],
                   cwd=run, stdout=stream, stderr=subprocess.STDOUT, check=True)

headers = sorted(output.glob('*.lotheader'))
cells = {path.stem for path in headers}
if not cells or any(path.read_bytes()[:8] != b'LOTH\x01\x00\x00\x00' for path in headers):
    raise SystemExit(f'Missing/invalid B42 headers; see {log}')
if {path.name[6:-8] for path in output.glob('world_*.lotpack')} != cells:
    raise SystemExit(f'Lotpack inventory mismatch; see {log}')
if {path.name[10:-4] for path in output.glob('chunkdata_*.bin')} != cells:
    raise SystemExit(f'Chunkdata inventory mismatch; see {log}')
for path in output.glob('*.lotpack'):
    if path.read_bytes()[:12] != b'LOTP\x01\x00\x00\x00\x08\x00\x00\x00':
        raise SystemExit(f'Invalid B42 lotpack: {path.name}')
# Every tile of every original cell must have a B42 cell, including the edges.
expected = set()
for header in source.glob('*.lotheader'):
    x, y = map(int, header.stem.split('_'))
    for nx in range(x * 300 // 256, ((x + 1) * 300 - 1) // 256 + 1):
        for ny in range(y * 300 // 256, ((y + 1) * 300 - 1) // 256 + 1):
            expected.add(f'{nx}_{ny}')
if not expected.issubset(cells):
    raise SystemExit(f'Converter omitted source coverage: {sorted(expected - cells)}')
shutil.copy2(source / 'map.info', output / 'map.info')
manifest = {
    'game_build': '42.21.0',
    'converter': 'zombie.pot.POT stages with full source-cell bounds',
    'game_jar_sha256': hashlib.sha256(game_jar.read_bytes()).hexdigest(),
    'source': 'upstream/RV_Interior/media/maps/vehicle_interior',
    'source_cells': len(list(source.glob('*.lotheader'))),
    'output_cells': len(cells),
    'files': [{'path': path.name, 'bytes': path.stat().st_size,
               'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
              for path in sorted(output.iterdir()) if path.is_file()],
}
(run / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
if args.install:
    # No source maps, Workshop downloads, game files or saved worlds are changed.
    previous = run / 'previous-map'
    active.rename(previous)
    try:
        output.rename(active)
    except BaseException:
        previous.rename(active)
        raise
    (ROOT / 'docs/map-conversion.json').write_text(json.dumps(manifest, indent=2) + '\n')
    # Authored native cells have a separate source/manifest and must survive a
    # rebuild of the immutable upstream conversion.
    if (ROOT / 'docs/ford-workshop-map.json').is_file():
        subprocess.run(['python3', str(ROOT / 'scripts/build-ford-interior.py')], check=True)
    if (ROOT / 'docs/stepvan-survival-map.json').is_file():
        subprocess.run(['python3', str(ROOT / 'scripts/build-stepvan-interior.py')], check=True)
    if (ROOT / 'tools/semi-interiors/selection.json').is_file():
        subprocess.run(['python3', str(ROOT / 'scripts/curate-semi-interiors.py')], check=True)
    if (ROOT / 'tools/stepvan-interiors/selection.json').is_file():
        subprocess.run(['python3', str(ROOT / 'scripts/curate-stepvan-interiors.py')], check=True)
    if (ROOT / 'tools/interior-curation/selection.json').is_file():
        subprocess.run(['python3', str(ROOT / 'scripts/curate-interiors.py')], check=True)
print(f'[RVInteriorRepair] Verified {len(cells)} B42 map cells. Installed={args.install}. Log: {log}')
