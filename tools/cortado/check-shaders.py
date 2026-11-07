"""Execute all installed Cortado shaders in macOS OpenGL; no game launched.

Uses the installed B42 OpenGL-2.1 attribute/version translation convention.
Generated sources and executable stay under ignored .local/. Requires clang.
"""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
if sys.platform != 'darwin':
    raise SystemExit('This offscreen execution harness requires macOS OpenGL.')
stage = ROOT / '.local/cortado-shader-check'
stage.mkdir(parents=True, exist_ok=True)
exe = stage / 'check-shaders'
subprocess.run(['clang', '-Wno-deprecated-declarations', str(Path(__file__).with_suffix('.c')),
                '-framework', 'OpenGL', '-o', str(exe)], check=True)
for name in ('CortadoBody', 'CortadoWheel', 'CortadoSatinBody', 'CortadoSatinWheel'):
    shader = (ROOT/'packages/Cortado') / 'common/media/shaders' / name
    vertex = Path(str(shader) + '_static.vert').read_text().replace('#version 330', '#version 120')
    vertex = re.sub(r'layout\(location = \d+\) in ', 'attribute ', vertex)
    target = stage / (name + '.vert')
    target.write_text(vertex)
    subprocess.run([str(exe), str(target), str(shader.with_suffix('.frag'))], check=True)

# Moving doors use the same approved fragment/material response with native bones.
for name in ('CortadoDriverDoor',):
    shader = (ROOT/'packages/Cortado') / 'common/media/shaders' / name
    vertex = shader.with_suffix('.vert').read_text().replace('#version 330', '#version 120')
    vertex = re.sub(r'layout\(location = \d+\) in ', 'attribute ', vertex)
    target = stage / (name + '-skinned.vert')
    target.write_text(vertex)
    subprocess.run([str(exe), str(target), str(shader.with_suffix('.frag')), 'skinned'], check=True)
