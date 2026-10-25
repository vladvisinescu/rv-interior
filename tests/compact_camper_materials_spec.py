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

# Electrical roles belong to authored lens objects, never similarly named trim
# or unrelated amber parts. Rear amber lenses and roof markers follow the tail
# circuit; the upper red rear lens combines tail/brake through the native shader.
lamp_cases = [
    ('Round sealed beam',(-.86,2.76,.96),'headLeft'),
    ('Round sealed beam.127',(.86,2.76,.96),'headRight'),
    ('Roof marker',(-.91,2.55,2.62),'headLeft'),
    ('Roof marker.045',(.91,2.55,2.62),'headRight'),
    ('Roof marker.087',(-.91,-2.52,2.62),'tailLeft'),
    ('Roof marker.088',(.91,-2.52,2.62),'tailRight'),
    ('Rear light',(-.94,-2.724,1.38),'tailLeft'),
    ('Rear light.111',(.94,-2.724,1.38),'tailRight'),
    ('Rear light.112',(-.94,-2.724,1.52),'brakeLeft'),
    ('Rear light.113',(.94,-2.724,1.52),'brakeRight'),
    ('Front indicator',(.88,2.744,.705),None),
    ('Headlight bezel',(-.86,2.73,.95),None),
    ('Rear door handle',(.25,-2.744,1.27),None),
    ('Ivory roof and AC',(0,.5,2.8),None),
]
for name, center, expected in lamp_cases:
    assert materials.light_role_for_object(name,center) == expected, (name,center)
for circuit in ('head','tail','brake'):
    left_zone,left_mask = materials.LIGHT_ZONES[circuit+'Left']
    right_zone,right_mask = materials.LIGHT_ZONES[circuit+'Right']
    assert left_zone != right_zone and left_mask != right_mask, \
        'One failed bulb must not enable the opposite-side lens'
    for mask in (left_mask,right_mask):
        # RGBA8 rounding must still match the native shader's .01 RGB radius.
        quantized = [round(value*255)/255 for value in mask]
        assert math.dist(quantized,mask) < .01

for material, role, color in [
    ('Headlight glass','headLeft',[216/255,212/255,184/255]),
    ('Amber marker lenses','headRight',[186/255,96/255,23/255]),
    ('Rear lamp lenses','brakeLeft',[151/255,29/255,25/255]),
]:
    original = list(color)
    unlit = materials.atlas_texel(material,color,False,.37,.62)
    lit = materials.lit_lens_texel(material,role,.37,.62)
    assert color == original, 'Lamp emission must not mutate its original unlit palette'
    assert materials.atlas_texel(material,color,False,.37,.62) == unlit
    assert lit != unlit and lit[0] > .9, 'Native enable needs a distinct bright lens'
    assert all(0<=value<=1 for value in lit)
    assert lit[0] > lit[1] > lit[2], 'Keep the selected warm/amber/red emission families'
    if material.startswith('Rear'):
        assert lit[1] < .1 and lit[2] < .05
print('Compact material UVs preserve detail, borders, scale, palettes and deterministic output; native lamp roles remain independent and preserve unlit colors')
