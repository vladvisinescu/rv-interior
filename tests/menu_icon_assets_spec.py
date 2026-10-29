"""Independent PNG/provenance checks; no Pillow or game required."""
from pathlib import Path
import hashlib
import json
import struct
import zlib
from png_rgba import rgba8_png

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT/'docs/menu-icons-20261029/textures.json').read_text())
source = (ROOT/manifest['source']).read_bytes()
assert hashlib.sha256(source).hexdigest() == manifest['source_sha256']


def original_rgb(blob):
    """Read the pinned RGB8 presentation source, independently of the exporter."""
    assert blob[:8] == b'\x89PNG\r\n\x1a\n'
    offset, compressed = 8, []
    while offset < len(blob):
        length = struct.unpack_from('>I', blob, offset)[0]
        kind = blob[offset+4:offset+8]
        data = blob[offset+8:offset+8+length]
        if kind == b'IHDR':
            width, height, depth, color, comp, filt, interlace = struct.unpack('>IIBBBBB', data)
            assert (depth, color, comp, filt, interlace) == (8, 2, 0, 0, 0)
        if kind == b'IDAT':
            compressed.append(data)
        offset += length+12
    raw = zlib.decompress(b''.join(compressed))
    stride = width*3
    assert len(raw) == (stride+1)*height
    rows, previous = [], bytearray(stride)
    for y in range(height):
        method = raw[y*(stride+1)]
        assert method in range(5)
        row = bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
        for x in range(stride):
            left = row[x-3] if x >= 3 else 0
            up = previous[x]
            ul = previous[x-3] if x >= 3 else 0
            if method == 4:
                p = left+up-ul
                distances = (abs(p-left), abs(p-up), abs(p-ul))
                predictor = (left, up, ul)[distances.index(min(distances))]
            else:
                predictor = (0, left, up, (left+up)//2)[method]
            row[x] = (row[x]+predictor) & 255
        rows.append(bytes(row)); previous = row
    return width, height, rows


sw, sh, original = original_rgb(source)
assert (sw, sh) == (1536, 1024)
assert len(manifest['icons']) == 8
for record in manifest['icons']:
    blob = (ROOT/record['path']).read_bytes()
    assert hashlib.sha256(blob).hexdigest() == record['sha256']
    width, height, rows = rgba8_png(blob, max_size=64)
    assert (width, height) == (64, 64)
    alpha = [row[3::4] for row in rows]
    assert all(v == 0 for row in (alpha[0], alpha[-1]) for v in row)
    assert all(row[0] == row[-1] == 0 for row in alpha), 'Artwork touches texture border'
    assert 500 < sum(v > 128 for row in alpha for v in row) < 3000, 'Missing icon or opaque background'
    assert any(0 < v < 255 for row in alpha for v in row), 'Missing filtered alpha edges'
    master_blob = (ROOT/record['master']).read_bytes()
    assert hashlib.sha256(master_blob).hexdigest() == record['master_sha256']
    mw, mh, master = rgba8_png(master_blob)
    x0, y0, x1, y1 = record['source_box']
    assert (mw, mh) == (x1-x0, y1-y0)
    assert all(v == 0 for row in (master[0], master[-1]) for v in row[3::4])
    for y, row in enumerate(master):
        assert row[3] == row[-1] == 0, 'Master clips source silhouette'
        expected = original[y0+y][x0*3:x1*3]
        # Even transparent texels retain the exact original RGB. This catches
        # reimagined door leaves/windows, palette edits and accidental flips.
        assert bytes(v for x, v in enumerate(row) if x % 4 != 3) == expected, \
            record['master'] + ': source artwork changed'
    # The original door interior and its window must remain dark/opaque, not
    # disappear during background removal. Probe anchors on the active door.
    if record['path'].endswith('/rvInteriorEnter.png'):
        for x, y in ((185, 280), (290, 290)):
            start = (x-x0)*4
            assert master[y-y0][start+3] == 255, 'Door opening/window was erased'

print('Eight menu PNGs: exact approved-source RGB, preserved doorway/window anchors, RGBA8, padding, alpha edges and hashes pass')
