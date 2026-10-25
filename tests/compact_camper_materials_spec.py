"""Spatial atlas regressions: material detail must survive export UV assignment."""
import importlib.util
import math
from pathlib import Path

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('camper_materials',
    root/'tools/motorhome/camper_materials.py')
materials = importlib.util.module_from_spec(spec)
spec.loader.exec_module(materials)

panel = [(1.087,-2.65,1.09),(1.087,2.65,1.09),
         (1.087,2.65,2.63),(1.087,-2.65,2.63)]
for tile in range(32):
    uv = materials.face_tile_uvs(panel,(1,0,0),tile)
    assert len(set(uv)) == 4, 'A constant texel cannot show paint grain or fading'
    px = [(u*512-tile%8*64,v*512-tile//8*64) for u,v in uv]
    assert all(2.5-1e-9 <= value <= 61.5+1e-9 for p in px for value in p)
    width = max(p[0] for p in px)-min(p[0] for p in px)
    height = max(p[1] for p in px)-min(p[1] for p in px)
    assert math.isclose(width/height,5.3/1.54), 'Panel detail must retain its aspect ratio'
    moved = [(x+19,y-48,z+6) for x,y,z in panel]
    translated = materials.face_tile_uvs(moved,(1,0,0),tile)
    assert all(math.isclose(a,b,abs_tol=1e-12) for p,q in zip(uv,translated) for a,b in zip(p,q))

# Roof and front/rear faces need spatial coordinates too, not only side panels.
for coords, normal in [
    ([(0,0,2),(2,0,2),(2,5,2),(0,5,2)],(0,0,1)),
    ([(0,2,0),(2,2,0),(2,2,2),(0,2,2)],(0,1,0)),
]:
    assert len(set(materials.face_tile_uvs(coords,normal,0))) == 4
short_glass = [(1,0,1),(1,.2,1),(1,.2,1.3),(1,0,1.3)]
glass = materials.face_tile_uvs(short_glass,(1,0,0),0,glass=True)
assert math.isclose((max(v for u,v in glass)-min(v for u,v in glass))*512,59), \
    'Short cab returns should retain the glass gradient'

palettes = [
    ('Forest paint',(41/255,62/255,50/255),True),
    ('Ivory paint',(216/255,205/255,182/255),True),
    ('Smoky panoramic cab glass',(36/255,57/255,65/255),False),
    ('Period steel rims',(.61,.59,.54),False),
    ('Tire rubber',(.145,.153,.145),False),
    ('Rolled canvas bedding',(.54,.50,.42),False),
]
for name, color, aged in palettes:
    pixels = [materials.atlas_texel(name,color,aged,(x+.5)/16,(y+.5)/16)
              for y in range(16) for x in range(16)]
    assert len({tuple(p[:3]) for p in pixels}) > 100, name+' has no spatial detail'
    assert all(p[3] == 1 and all(math.isfinite(v) and 0<=v<=1 for v in p) for p in pixels)
    assert pixels == [materials.atlas_texel(name,color,aged,(x+.5)/16,(y+.5)/16)
                      for y in range(16) for x in range(16)], 'Atlas must be reproducible'
    if 'paint' in name:
        mean = [sum(p[i] for p in pixels)/len(pixels) for i in range(3)]
        assert all(abs(a-b)<.025 for a,b in zip(mean,color)), 'Selected paint palette shifted'
print('Compact material UVs preserve spatial detail, tile borders, scale, palettes and deterministic texture output')
