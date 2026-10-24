#!/usr/bin/env python3
"""Private UV-matched livery; installed KI5 art is a read-only input."""
from pathlib import Path
import argparse, hashlib, json
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('source',type=Path);args=p.parse_args()
source=Image.open(args.source).convert('RGBA').resize((1024,1024),Image.Resampling.LANCZOS)
a=np.asarray(source).copy();rgb=a[:,:,:3].astype(float)
lo=rgb.min(axis=2);hi=rgb.max(axis=2);luma=rgb.mean(axis=2)
# Keep dark rubber/glass, signal colours and native alpha. Tint neutral paint.
w=np.clip((luma-65)/40,0,1)*(hi-lo<24)
tint=np.array([.72,.77,.65])
a[:,:,:3]=np.clip(rgb*(1-w[:,:,None])+rgb*tint*w[:,:,None],0,255)
im=Image.fromarray(a);W,H=im.size
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Narrow.ttf',350)
b=font.getbbox('nomad');label=Image.new('L',(b[2]-b[0],b[3]-b[1]),0)
ImageDraw.Draw(label).text((-b[0],-b[1]),'nomad',font=font,fill=255,stroke_width=0)
# Tall, tightly condensed lowercase, once per side. No extra lettering.
faces=json.loads((ROOT/'tools/nomad-exterior/side-uv.json').read_text())
for side in [-1,1]:
    verts=next(f['verts'] for f in faces if f['side']==side)
    yz=np.array([[v[1],v[2],1] for v in verts]);uv=np.array([[v[3],v[4]]for v in verts])
    affine=np.linalg.solve(yz,uv)
    # Read left-to-right from outside both sides, never a mirrored word.
    y0,y1=(-1.95,-.85) if side==1 else (-.85,-1.95)
    z0,z1=1.11,1.87
    corners=[np.array([yy,zz,1])@affine for yy,zz in [(y0,z1),(y1,z1),(y0,z0),(y1,z0)]]
    x0,x1=sorted([int(corners[0][0]*W),int(corners[1][0]*W)])
    py0,py1=sorted([int((1-corners[0][1])*H),int((1-corners[2][1])*H)])
    mask=label.resize((x1-x0,py1-py0),Image.Resampling.LANCZOS)
    if corners[0][0]>corners[1][0]:mask=ImageOps.mirror(mask)
    if corners[0][1]<corners[2][1]:mask=ImageOps.flip(mask)
    ink=Image.new('RGBA',mask.size,(53,59,48,255));im.paste(ink,(x0,py0),mask)
out=ROOT/'common/media/textures/Vehicles/NW_ANomad_Shell.png';im.save(out)
record={'source_name':args.source.name,'source_sha256':hashlib.sha256(args.source.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'size':list(im.size),'label':'nomad','count_per_side':1,'native_side_width_m':1.1,'native_label_height_m':.76,'ink_rgb':[53,59,48],'paint_tint':[.72,.77,.65]}
(ROOT/'tools/nomad-exterior/livery-manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print(out)
