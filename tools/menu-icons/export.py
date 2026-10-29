#!/usr/bin/env python3
"""Extract the approved board without redrawing; Pillow is development-only.

Run with a Python installation containing Pillow. Default output is ignored
.local/menu-icons-final; --install writes the reviewed PNGs to common/.
"""
from collections import deque
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/menu-icons-20261029/nomad-wheels-menu-icons-concept-v1.png'
SOURCE_SHA256 = 'b1b3315a22f752b7c68aded607d0aece72e0f3c2ef27d9b9c0e7c5db71846f42'
# These boxes exclude the presentation captions and include each whole symbol.
ICONS = {
    'rvInteriorEnter': (80, 198, 340, 478),
    'rvInteriorEnterGrey': (430, 198, 710, 478),
    'rvInteriorExit': (810, 198, 1080, 478),
    'rvInteriorTools': (1195, 198, 1480, 478),
    'rvInteriorRoomNumber': (125, 570, 320, 870),
    'rvInteriorTeleport': (475, 570, 748, 870),
    'rvInteriorAssign': (865, 570, 1110, 870),
    'rvInteriorReset': (1185, 570, 1490, 870),
}


def extract(source, box):
    image = source.crop(box).convert('RGBA')
    pixels = image.load()
    width, height = image.size
    # The board is neutral charcoal (~24/25/26), distinct from the near-black
    # drawn contour. Flood only from the exterior: preserve enclosed doorway
    # openings, windows, black outlines and every retained source RGB value.
    def background(x, y):
        rgb = pixels[x, y][:3]
        return min(rgb) >= 14 and max(rgb) <= 55 and max(rgb) - min(rgb) <= 12

    pending = deque((x, y) for x in range(width) for y in (0, height - 1))
    pending.extend((x, y) for y in range(height) for x in (0, width - 1))
    seen = set()
    while pending:
        x, y = pending.popleft()
        if (x, y) in seen:
            continue
        seen.add((x, y))
        if not background(x, y):
            continue
        pixels[x, y] = (*pixels[x, y][:3], 0)
        for nx, ny in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
            if 0 <= nx < width and 0 <= ny < height:
                pending.append((nx, ny))
    bounds = image.getbbox()
    assert bounds and bounds[0] > 0 and bounds[1] > 0
    assert bounds[2] < width and bounds[3] < height, 'Source crop clips artwork'
    return image, bounds


def resize(master, bounds, size=64):
    art = master.crop(bounds)
    # One proportional scale, with two pixels of clear padding on the long side.
    scale = (size - 4) / max(art.size)
    dimensions = tuple(max(1, round(v * scale)) for v in art.size)
    # Premultiplied-alpha filtering prevents presentation background colour
    # leaking into antialiased edges. No geometry/palette is regenerated.
    art = art.convert('RGBa').resize(dimensions, Image.Resampling.LANCZOS).convert('RGBA')
    result = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    result.paste(art, ((size-dimensions[0])//2, (size-dimensions[1])//2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install', action='store_true')
    args = parser.parse_args()
    stage = ROOT / '.local/menu-icons-final'
    stage.mkdir(parents=True, exist_ok=True)
    master_dir = ROOT / 'docs/menu-icons-20261029/masters'
    master_dir.mkdir(exist_ok=True)
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == SOURCE_SHA256, 'Approved board changed'
    source = Image.open(SOURCE).convert('RGB')
    manifest = {'source': str(SOURCE.relative_to(ROOT)),
                'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                'method': 'exterior-alpha-only; proportional premultiplied-alpha Lanczos; 64px with 2px padding',
                'icons': []}
    for name, box in ICONS.items():
        master, bounds = extract(source, box)
        master_path = master_dir / (name + '.png')
        master.save(master_path)
        image = resize(master, bounds)
        destination = (ROOT / 'common/media/textures' if args.install else stage) / (name + '.png')
        image.save(destination)
        manifest['icons'].append({'path': str((ROOT/'common/media/textures'/(name+'.png')).relative_to(ROOT)),
            'master': str(master_path.relative_to(ROOT)), 'source_box': box,
            'art_bounds_in_master': bounds, 'size': list(image.size),
            'master_sha256': hashlib.sha256(master_path.read_bytes()).hexdigest(),
            'sha256': hashlib.sha256(destination.read_bytes()).hexdigest()})
        print(name, bounds, image.getbbox())
    (ROOT / 'docs/menu-icons-20261029/textures.json').write_text(json.dumps(manifest, indent=2)+'\n')


if __name__ == '__main__':
    main()
