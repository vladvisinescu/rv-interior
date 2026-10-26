"""Small strict RGBA8 PNG reader shared by native asset checks."""
import struct
import zlib

def rgba8_png(blob, max_size=1024):
    """Decode support atlases without Pillow, checking CRCs and PNG filters."""
    assert blob[:8] == b'\x89PNG\r\n\x1a\n'
    chunks, position = [], 8
    while position < len(blob):
        size = struct.unpack_from('>I',blob,position)[0]
        kind = blob[position+4:position+8]
        data = blob[position+8:position+8+size]
        crc = struct.unpack_from('>I',blob,position+8+size)[0]
        assert zlib.crc32(kind+data) & 0xffffffff == crc, 'Invalid PNG chunk'
        chunks.append((kind,data))
        position += size+12
    assert position == len(blob) and chunks[0][0] == b'IHDR' and chunks[-1][0] == b'IEND'
    width,height,depth,color,compression,filtering,interlace = struct.unpack('>IIBBBBB',chunks[0][1])
    assert 0 < width <= max_size and 0 < height <= max_size
    assert (depth,color,compression,filtering,interlace) == (8,6,0,0,0)
    scanlines = zlib.decompress(b''.join(data for kind,data in chunks if kind == b'IDAT'))
    stride = width*4
    assert len(scanlines) == height*(stride+1)
    previous = bytearray(stride)
    rows = []
    for y in range(height):
        start = y*(stride+1)
        method = scanlines[start]
        assert method in range(5)
        row = bytearray(scanlines[start+1:start+1+stride])
        if method:
            for x in range(stride):
                left = row[x-4] if x >= 4 else 0
                up = previous[x]
                upper_left = previous[x-4] if x >= 4 else 0
                if method == 4:
                    estimate = left+up-upper_left
                    distances = (abs(estimate-left),abs(estimate-up),abs(estimate-upper_left))
                    predictor = (left,up,upper_left)[distances.index(min(distances))]
                else:
                    predictor = (0,left,up,(left+up)//2)[method]
                row[x] = (row[x]+predictor) & 255
        rows.append(bytes(row))
        previous = row
    return width,height,rows
