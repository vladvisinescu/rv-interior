"""Execute motorhome framebuffer regressions on macOS, without a game.

Optional --baseline-negative-control runs the prior committed shader and
requires its unsupported reflection sampler dependency to fail the new check.
"""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
if sys.platform != 'darwin':
    raise SystemExit('Requires macOS OpenGL')
stage = ROOT / '.local/motorhome-transfer-20261026/shaders'
stage.mkdir(parents=True, exist_ok=True)
exe = stage / 'check-shaders'
subprocess.run(['clang', '-Wno-deprecated-declarations', str(Path(__file__).with_suffix('.c')),
                '-framework', 'OpenGL', '-o', str(exe)], check=True)


def run(vertex, fragment, prefix):
    translated = vertex.replace('#version 330', '#version 120')
    translated = re.sub(r'layout\(location = \d+\) in ', 'attribute ', translated)
    vert = stage / (prefix + '.vert')
    frag = stage / (prefix + '.frag')
    vert.write_text(translated)
    frag.write_text(fragment)
    arguments=[str(exe),str(vert),str(frag)]
    if '--door' in sys.argv:arguments.append('--door')
    elif '--contact' in sys.argv:arguments.append('--contact')
    return subprocess.run(arguments, capture_output=True, text=True)


base = (Path(sys.argv[sys.argv.index('--shader-dir')+1]) if '--shader-dir' in sys.argv
        else ROOT/'common/media/shaders')/('NW_MotorhomeDoor' if '--door' in sys.argv else 'NW_MotorhomeBody')
result = run(Path(str(base) + ('.vert' if '--door' in sys.argv else '_static.vert')).read_text(), base.with_suffix('.frag').read_text(), 'candidate')
(stage / 'candidate.txt').write_text(result.stdout + result.stderr)
assert result.returncode == 0, result.stdout + result.stderr
print(result.stdout, end='')
if '--baseline-negative-control' in sys.argv:
    prefix = '1074c22:common/media/shaders/NW_MotorhomeBody'
    old = [subprocess.check_output(['git', 'show', prefix + suffix], cwd=ROOT, text=True)
           for suffix in ('_static.vert', '.frag')]
    result = run(*old, 'baseline')
    (stage / 'baseline-negative.txt').write_text(result.stdout + result.stderr)
    assert result.returncode != 0 and 'skybox units' in result.stderr, result.stdout + result.stderr
    print('PASS negative control: previous motorhome shader fails the unavailable-sampler guard')
if '--contact' in sys.argv:
    prefix='788c7bc:common/media/shaders/NW_MotorhomeBody'
    old=[subprocess.check_output(['git','show',prefix+suffix],cwd=ROOT,text=True) for suffix in ('_static.vert','.frag')]
    result=run(*old,'pre-contact')
    (stage/'pre-contact-negative.txt').write_text(result.stdout+result.stderr)
    assert result.returncode!=0 and 'active contact UV2' in result.stderr,result.stdout+result.stderr
    print('PASS negative control: pre-contact motorhome shader cannot satisfy the new secondary-UV contract')
