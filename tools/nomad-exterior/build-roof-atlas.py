"""Small native opaque atlas from Blender's linear material colours; stdlib only."""
from pathlib import Path
import json, struct, zlib

ROOT = Path(__file__).resolve().parents[2]
colors = json.loads(Path(__file__).with_name('roof-geometry.json').read_text())['materials_linear']
def srgb(value):
    return round(255*(12.92*value if value<=.0031308 else 1.055*value**(1/2.4)-.055))
palette = [bytes([*(srgb(c) for c in color), 255]) for color in colors]
palette += [bytes((0, 0, 0, 255))]*(16-len(palette))
def chunk(kind, payload):
    return struct.pack('>I', len(payload))+kind+payload+struct.pack('>I', zlib.crc32(kind+payload)&0xffffffff)
row = b''.join(color*16 for color in palette)
data = b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('>2I5B', 256, 16, 8, 6, 0, 0, 0))
data += chunk(b'IDAT', zlib.compress((b'\0'+row)*16))+chunk(b'IEND', b'')
output = ROOT/'common/media/textures/Vehicles/NW_NomadSolar.png'
output.write_bytes(data)
print(output)
