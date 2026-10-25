#!/usr/bin/env python3
"""UV-matched paint options; installed KI5 art stays a read-only input."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PALETTES = {
    'moss-ochre': {'base': '#586448', 'dark': '#303C31', 'accent': '#8B9678', 'line': '#B49755'},
    'pine-verdigris': {'base': '#29473E', 'dark': '#282F2C', 'accent': '#548278', 'line': '#A2AC87'},
    'swamp-atlas': {'base': '#9AA58C', 'dark': '#263D33', 'accent': '#77866D', 'line': '#A57958'},
}
VARIANTS = {
    'moss-ochre': ('ANomadStepVan', 1, 'NW_ANomad_Shell', 'livery-manifest.json'),
    'pine-verdigris': ('ANomadStepVan2', 2, 'NW_ANomad_Shell_2', 'livery-2-manifest.json'),
    'swamp-atlas': ('ANomadStepVan3', 3, 'NW_ANomad_Shell_3', 'livery-3-manifest.json'),
}
def rgb(value):
    return np.array([int(value[i:i+2], 16) for i in (1, 3, 5)], dtype=float)

def paint(xyz, option):
    x, y, z = xyz[..., 0], xyz[..., 1], xyz[..., 2]
    palette = {key: rgb(value) for key, value in PALETTES[option].items()}
    result = np.broadcast_to(palette['base'], xyz.shape).copy()
    if option == 'swamp-atlas':
        # Quiet two-tone field with closed, irregular contour islands. Vehicle
        # coordinates keep the artwork aligned across adjacent UV triangles.
        result[z < .94] = palette['dark']
        field = ((y+1.95)/.88)**2 + ((z-1.48)/.60)**2
        field += .20*np.sin(7.2*y+1.4*np.cos(9*z))
        field += .12*np.cos(11.5*y-6.3*z)+.08*np.sin(21*y+12*z)
        distance = np.abs(np.mod(field+.12, .24)-.12)
        contour = np.clip((.010-distance)/.006, 0, 1)
        # Fewer lines at the cab keep the large side readable at game scale.
        fade = np.clip((-y-.15)/1.15, 0, 1)*(z>1.02)
        ink = (contour*fade*.68)[..., None]
        result = result*(1-ink)+palette['accent']*ink
        result[np.abs(z-.952)<.009] = palette['line']
        # Rear doors and hood echo the contours without A/B's racing ribbons.
        hood = (y>1.25)&(z>.65)
        result[hood] = palette['base']
        hood_field = ((x-.30)/.55)**2+((y-1.80)/.78)**2+.14*np.sin(17*x+8*y)
        hood_line = np.abs(np.mod(hood_field+.14,.28)-.14)<.010
        result[hood&hood_line] = palette['accent']*.55+palette['base']*.45
        rear = (y<-3.08)&(z>1.01)
        rear_field = (x/.83)**2+((z-1.52)/.48)**2+.12*np.sin(13*x+6*z)
        rear_line = np.abs(np.mod(rear_field+.14,.28)-.14)<.012
        result[rear&rear_line] = palette['accent']*.65+palette['base']*.35
        # Small cab frame/fastener accents, rather than broad copper panels.
        fittings = (np.abs(x)>.95)&(np.abs(y-.35)<.027)&(np.abs(z-1.15)<.10)
        result[fittings] = palette['line']
        return result
    result[z < .60] = palette['dark']
    travel = np.clip((1.25-y)/4.35, 0, 1)
    if option == 'moss-ochre':
        center = .40+1.08*travel + np.where(travel>.62, .10, 0) - np.where(travel>.77, .07, 0)
        band = z-center
        result[(band>-.09)&(band<.23)] = palette['accent']
        line = z-(.24+.72*travel)
        result[np.abs(line)<.025] = palette['line']
    else:
        band = z-(.35+.82*np.sin(travel*1.55))
        result[(band>-.06)&(band<.24)] = palette['accent']
        result[(band>.27)&(band<.295)] = palette['line']
    hood = (y>1.25)&(z>.65)
    offset = np.abs(x+.18)
    result[hood&(offset<.18)] = palette['accent']
    result[hood&(offset>.205)&(offset<.25)] = palette['line']
    rear = y<-3.08
    diagonal = z-(.9+.60*x)
    result[rear&(np.abs(diagonal)<.15)] = palette['accent']
    result[rear&(diagonal>-.23)&(diagonal<-.19)] = palette['line']
    return result

def build(source, option):
    native = np.array(Image.open(source).convert('RGBA').resize((1024, 1024), Image.Resampling.LANCZOS))
    colors = native[..., :3].astype(float)
    luma = colors.mean(axis=2)
    paintable = (colors.max(axis=2)-colors.min(axis=2)<24)&(luma>65)
    shade = np.clip(luma/160, .45, 1.35)
    output = native.copy()
    output[..., :3][paintable] = np.clip(rgb(PALETTES[option]['base'])*shade[..., None], 0, 255)[paintable]
    for triangle in json.loads((ROOT/'tools/nomad-exterior/paint-uv.json').read_text()):
        verts = np.array(triangle['verts'])
        uv = np.column_stack((verts[:, 3]*1024, (1-verts[:, 4])*1024))
        matrix = np.column_stack((uv[1]-uv[0], uv[2]-uv[0]))
        if abs(np.linalg.det(matrix))<.01: continue
        low = np.maximum(np.floor(uv.min(axis=0)).astype(int), 0)
        high = np.minimum(np.ceil(uv.max(axis=0)).astype(int), 1023)
        if np.any(high<low): continue
        yy, xx = np.mgrid[low[1]:high[1]+1, low[0]:high[0]+1]
        bary = np.stack((xx+.5-uv[0, 0], yy+.5-uv[0, 1]), axis=-1)@np.linalg.inv(matrix).T
        chosen = (bary[..., 0]>=0)&(bary[..., 1]>=0)&(bary.sum(axis=-1)<=1)&paintable[yy, xx]
        xyz = verts[0, :3]+bary[..., :1]*(verts[1, :3]-verts[0, :3])+bary[..., 1:]*(verts[2, :3]-verts[0, :3])
        panel = 1+.025*np.sin(np.floor(xyz[..., 1]*2.4)*2.1)
        values = np.clip(paint(xyz, option)*(shade[yy, xx]*panel)[..., None], 0, 255).astype(np.uint8)
        output[yy[chosen], xx[chosen], :3] = values[chosen]
    assert np.array_equal(native[..., 3], output[..., 3]), 'Native alpha changed'
    assert np.array_equal(native[..., :3][~paintable], output[..., :3][~paintable]), 'Signal/trim pixels changed'
    return Image.fromarray(output)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('--option', choices=PALETTES, default='moss-ochre')
    parser.add_argument('--all', action='store_true', help='Build all three fixed, numbered paint variants')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--manifest', type=Path)
    args = parser.parse_args()
    if args.all and (args.output or args.manifest):
        parser.error('--output/--manifest apply to a single --option, not --all')
    for option in PALETTES if args.all else [args.option]:
        script, number, texture, manifest = VARIANTS[option]
        output = args.output or ROOT/'common/media/textures/Vehicles'/(texture+'.png')
        manifest_path = args.manifest or ROOT/'tools/nomad-exterior'/manifest
        image = build(args.source, option)
        output.parent.mkdir(parents=True, exist_ok=True)
        image.save(output)
        record = {'source_name': args.source.name, 'source_sha256': hashlib.sha256(args.source.read_bytes()).hexdigest(),
                  'output_sha256': hashlib.sha256(output.read_bytes()).hexdigest(), 'size': list(image.size),
                  'option': option, 'palette': PALETTES[option], 'label': None, 'count_per_side': 0,
                  'script': 'Base.'+script, 'display_name': 'A Nomad Step-Van '+str(number),
                  'texture': 'Vehicles/'+texture, 'alpha_preserved': True, 'signals_and_dark_trim_preserved': True}
        manifest_path.write_text(json.dumps(record, indent=2)+'\n')
        print(output)
