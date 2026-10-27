"""Original vector-style workshop cover and native inventory/world textures.

Usage: bundled workspace Python build-manual-cover.py FRESH_DIRECTORY
No external art, fonts or KI5 assets are copied into the mod.
"""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont

out=Path(sys.argv[1]).resolve();assert not out.exists();out.mkdir(parents=True)
paper='#e5dfce';ink='#20292c';grey='#707a7d';accent='#814b36';white='#f3efe3'
image=Image.new('RGBA',(512,768),paper);draw=ImageDraw.Draw(image);commands=[]
font_root=Path('/System/Library/Fonts/Supplemental')
def font(size,bold=False):return ImageFont.truetype(str(font_root/('Arial Bold.ttf' if bold else 'Arial.ttf')),size)
def rect(box,fill,outline=None,width=1):
    draw.rectangle(box,fill=fill,outline=outline,width=width);commands.append(dict(kind='rect',box=box,fill=fill,outline=outline,width=width))
def line(points,fill=ink,width=2):
    draw.line(points,fill=fill,width=width,joint='curve');commands.append(dict(kind='line',points=points,fill=fill,width=width))
def poly(points,fill,outline=ink):
    draw.polygon(points,fill=fill,outline=outline,width=2);commands.append(dict(kind='polygon',points=points,fill=fill,outline=outline))
def ellipse(box,fill,outline=ink,width=2):
    draw.ellipse(box,fill=fill,outline=outline,width=width);commands.append(dict(kind='ellipse',box=box,fill=fill,outline=outline,width=width))
def text(x,y,value,size,fill=ink,bold=False):
    draw.text((x,y),value,font=font(size,bold),fill=fill);commands.append(dict(kind='text',x=x,y=y,text=value,size=size,fill=fill,bold=bold))
rect((18,18,493,749),None,ink,3)
text(37,36,'1965 / FIELD WORKSHOP SERIES',17,bold=True)
rect((32,76,479,153),ink)
text(43,77,'CORTADO',66,white,True)
text(37,174,'BODYWORK',43,bold=True);text(37,222,'& ARMOUR',43,bold=True)
text(39,281,'FABRICATION  /  FITTING  /  REPAIR',17,accent,True)
line([(38,318),(474,318)],ink,2)
# Original side-elevation illustration: crowned cab, split windshield, stout
# plough, five roof lights, thick guards, service hatches and four road tyres.
poly([(63,501),(63,405),(80,387),(132,381),(166,389),(392,389),(417,402),(423,512),(402,526),(82,526)],grey)
poly([(69,419),(79,398),(126,394),(128,443),(69,443)],'#354348')
poly([(136,398),(163,402),(163,444),(136,444)],'#354348')
rect((187,408,278,446),'#354348',ink,3);rect((294,408,383,446),'#354348',ink,3)
for x in (198,218,238,258,306,326,346,366):line([(x,410),(x,444)],paper,4)
line([(65,455),(420,455)],white,8)
for box in ((187,475,229,500),(239,475,281,500),(296,473,329,504)):
    rect(box,grey,ink,2)
line([(169,398),(169,515)],ink,3);line([(389,402),(389,514)],ink,3)
rect((137,466,148,469),ink);rect((391,466,402,469),ink)
for x in (119,354):
    ellipse((x-28,497,x+28,553),ink);ellipse((x-14,511,x+14,539),paper);ellipse((x-5,520,x+5,530),grey)
line([(85,382),(155,382)],ink,5)
for x in (91,105,119,133,147):ellipse((x-5,365,x+5,375),paper,ink,2)
line([(91,380),(91,389)],ink,3);line([(147,380),(147,389)],ink,3)
poly([(43,456),(58,449),(65,508),(55,532),(34,532)],'#435055')
line([(35,533),(62,533)],ink,5)
line([(39,573),(473,573)],ink,2)
text(39,588,'ONE FAMILY. THREE FINISHES.',20,bold=True)
text(39,621,'Pewter  /  Sunbrew  /  Critical Brew',19)
text(39,654,'Doors, glazing, panels, bumpers,',18)
text(39,679,'snowplough and heavy guard kits.',18)
rect((38,716,473,733),accent)
image.save(out/'cover.png')
(out/'cover-vectors.json').write_text(json.dumps(dict(size=[512,768],background=paper,commands=commands),indent=2)+'\n')
atlas=Image.new('RGBA',(1024,1024),paper);atlas.paste(image,(0,0))
back=Image.new('RGBA',(512,768),ink);bd=ImageDraw.Draw(back)
bd.text((36,56),'CORTADO',font=font(51,True),fill=paper)
bd.text((38,133),'BODYWORK AND ARMOUR',font=font(21,True),fill=paper)
bd.text((38,665),'FIELD WORKSHOP / 1965',font=font(19),fill=paper)
atlas.paste(back,(512,0))
ad=ImageDraw.Draw(atlas)
for y in range(780,1020,8):ad.line((2,y,1022,y),fill='#b7b09e',width=1)
atlas.save(out/'CortadoManual.png')
icon=Image.new('RGBA',(128,128));icon.paste(image.resize((78,117),Image.Resampling.LANCZOS),(25,4));icon.save(out/'Item_CortadoBodyworkManual.png')
print('Original cover, inventory icon and world atlas generated:',out)
