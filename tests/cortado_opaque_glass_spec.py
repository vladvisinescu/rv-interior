"""Actual window texels are opaque/dark; every non-window texel stays approved."""
from pathlib import Path
import hashlib
import json
import os
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
CORTADO_MOD = ROOT / 'packages/Cortado'
sys.path.insert(0,str(ROOT/'tools/cortado'))
import review_contract
tools = runpy.run_path(str(ROOT/'tools/cortado/derive-opaque-glass.py'))
reference = json.loads((ROOT/'tools/cortado/opaque-glass-reference.json').read_text())
stage = os.environ.get('CORTADO_OPAQUE_GLASS_STAGE')
for edition in tools['EDITIONS']:
    name = 'Cortado_'+edition
    path = (Path(stage)/(name+'.png') if stage else CORTADO_MOD/'common/media/textures/Vehicles'/(name+'.png'))
    _, _, rows = tools['rgba8_png'](path.read_bytes())
    manifest = tools['manifest'](edition)
    materials = manifest['materials']
    expected = (review_contract.reference()['editions'][edition]['optical_reference']
                if manifest.get('revision') == review_contract.REVISION else reference['editions'][edition])
    allocation = [{k: t[k] for k in ('alias', 'tile', 'surface')} for t in tools['windows'](materials)]
    assert allocation == expected['window_tiles'], edition+': optical material identities changed'
    assert tools['check_atlas'](rows, materials, expected) == 32768
    # Independent visual bounds catch a shared exporter/helper palette mistake.
    for x, y in tools['window_pixels'](materials):
        pixel = rows[y][x*4:x*4+4]
        assert pixel[3] == 255 and max(pixel[:3]) <= 50, edition+': clear or bright window texel'
    for suffix, digest in expected['unchanged_support_pngs'].items():
        source = CORTADO_MOD/'common/media/textures/Vehicles'/(name+suffix+'.png')
        assert hashlib.sha256(source.read_bytes()).hexdigest() == digest, edition+': mask/lamp texture changed'
    # Prove both defects are caught using actual staged/installed image bytes.
    def reject(x, y, channel, value):
        changed = list(rows); row = bytearray(changed[y]); row[x*4+channel] = value; changed[y] = bytes(row)
        try:
            tools['check_atlas'](changed, materials, expected)
        except AssertionError:
            return
        raise AssertionError('Opaque-window regression accepted a corrupt pixel')
    x, y = min(tools['window_pixels'](materials))
    reject(x, y, 3, 148)
    reject(0, 0, 0, rows[0][0] ^ 1)
    print(edition+': all 32768 window texels opaque/dark; non-window palette, mirrors, masks and lamps unchanged')
