"""Stage opaque smoked window atlases without a Blender/contact rebake.

Only declared glass/privacy-glass color tiles change. --install copies reviewed
PNGs into this repository; asset-manifest records are reviewed separately.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import sys
import zlib

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tests'), str(ROOT/'tools/motorhome')]
from png_rgba import rgba8_png
from camper_materials import atlas_texel

EDITIONS = ('Nightcap', 'Sunbrew', 'CriticalBrew')
REFERENCE = Path(__file__).with_name('opaque-glass-reference.json')


def manifest(edition):
    name = 'native-assets.json' if edition == 'Nightcap' else 'assets-'+edition.lower()+'.json'
    return json.loads((ROOT/'tools/cortado'/name).read_text())


def windows(materials):
    return [t for t in materials if t['surface'] in ('glass', 'privacy_glass')]


def window_pixels(materials):
    out = set()
    for t in windows(materials):
        x0, y0 = t['tile'] % 8 * 128, t['tile'] // 8 * 64
        for y in range(y0, y0+64):
            for x in range(x0, x0+128):
                out.add((x, y)); out.add((x, 1023-y))
    return out


def nonwindow_digest(rows, materials):
    excluded = window_pixels(materials)
    digest = hashlib.sha256()
    for y, row in enumerate(rows):
        digest.update(b''.join(row[x*4:x*4+4] for x in range(1024) if (x, y) not in excluded))
    return digest.hexdigest()


def expected_windows(materials):
    pixels = {}
    for t in windows(materials):
        name = t['alias'].rsplit(' [', 1)[0]
        x0, y0 = t['tile'] % 8 * 128, t['tile'] // 8 * 64
        for y in range(64):
            for x in range(128):
                color = atlas_texel(name, [.055, .075, .085], True, (x+.5)/128, (y+.5)/64)
                rgba = bytes(round(c*255) for c in color[:3]) + b'\xff'
                pixels[x0+x, y0+y] = rgba
                pixels[x0+x, 1023-y0-y] = rgba
    return pixels


def check_atlas(rows, materials, reference):
    assert len(rows) == 1024 and all(len(r) == 4096 for r in rows), 'Atlas dimensions changed'
    assert nonwindow_digest(rows, materials) == reference['nonwindow_rgba_sha256'], 'Non-window palette texels changed'
    expected = expected_windows(materials)
    assert len(expected) == reference['window_texels'], 'Window material allocation changed'
    for (x, y), rgba in expected.items():
        assert rows[y][x*4:x*4+4] == rgba, 'Window tint/opacity changed at '+str((x, y))
    return len(expected)


def png(rows):
    def chunk(kind, data):
        return struct.pack('>I', len(data))+kind+data+struct.pack('>I', zlib.crc32(kind+data) & 0xffffffff)
    data = zlib.compress(b''.join(b'\0'+bytes(row) for row in rows), 9)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('>IIBBBBB', 1024, 1024, 8, 6, 0, 0, 0))+chunk(b'IDAT', data)+chunk(b'IEND', b'')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', type=Path, required=True, help='A fresh staging directory')
    parser.add_argument('--install', action='store_true', help='Verify and install an already staged atlas set')
    args = parser.parse_args()
    reference = json.loads(REFERENCE.read_text())
    assert reference['baseline_commit'] == 'e352b9f', 'Unreviewed opaque-glass baseline'
    if args.install:
        report = json.loads((args.stage/'manifest.json').read_text())
        plans = []
        for edition in EDITIONS:
            record = report['atlases'][edition]
            data = (args.stage/('Cortado_'+edition+'.png')).read_bytes()
            assert hashlib.sha256(data).hexdigest() == record['sha256'], 'Staged PNG changed'
            _, _, rows = rgba8_png(data)
            materials = manifest(edition)['materials']
            check_atlas(rows, materials, reference['editions'][edition])
            target = ROOT/record['path']
            assert target == (ROOT/'packages/Cortado')/'common/media/textures/Vehicles'/('Cortado_'+edition+'.png')
            _, _, current = rgba8_png(target.read_bytes())
            assert nonwindow_digest(current, materials) == reference['editions'][edition]['nonwindow_rgba_sha256']
            plans.append((target, data))
        for target, data in plans:
            target.write_bytes(data)
        print('Installed three opaque-window color PNGs; update reviewed asset-manifest hashes separately.')
        return
    assert not args.stage.exists(), 'Use a fresh staging directory'
    plans, report = [], {'baseline_commit': 'e352b9f', 'atlases': {}}
    for edition in EDITIONS:
        target = (ROOT/'packages/Cortado')/'common/media/textures/Vehicles'/('Cortado_'+edition+'.png')
        data = target.read_bytes(); _, _, rows = rgba8_png(data)
        materials = manifest(edition)['materials']
        ref = reference['editions'][edition]
        assert nonwindow_digest(rows, materials) == ref['nonwindow_rgba_sha256'], 'Current non-window texture drift'
        output = list(map(bytearray, rows))
        for (x, y), rgba in expected_windows(materials).items():
            output[y][x*4:x*4+4] = rgba
        output = list(map(bytes, output)); count = check_atlas(output, materials, ref)
        result = png(output)
        report['atlases'][edition] = {'path': str(target.relative_to(ROOT)),
            'source_sha256': hashlib.sha256(data).hexdigest(), 'sha256': hashlib.sha256(result).hexdigest(),
            'window_texels': count, 'nonwindow_rgba_sha256': ref['nonwindow_rgba_sha256']}
        plans.append((edition, result))
    args.stage.mkdir(parents=True)
    for edition, data in plans:
        (args.stage/('Cortado_'+edition+'.png')).write_bytes(data)
    (args.stage/'manifest.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
