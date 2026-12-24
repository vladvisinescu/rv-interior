"""Private source review. Reads the archived mod and the generated candidate only."""
import hashlib
import io
import json
import re
import struct
from pathlib import Path
from difflib import SequenceMatcher
from build import HERE, ROOT, build, footprint, interior, template_bytes
from stage import pack

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def palette(path):
    data = io.BytesIO(path.read_bytes())
    magic, version, count = struct.unpack('<4sii', data.read(12))
    assert magic in (b'PZBY',b'LOTH') and version==1
    return {data.readline().decode('ascii').strip() for _ in range(count)}

def tokens(path, mask=False):
    text = re.sub(r'--\[\[.*?\]\]|--[^\n]*', '', path.read_text(errors='replace'),flags=re.S)
    values = re.findall(r"""'[^'\n]*'|"[^"\n]*"|[a-zA-Z_]\w*|\d+|==|~=|<=|>=|\S""", text)
    reserved=set('and break do else elseif end false for function if in local nil not or repeat return then true until while'.split())
    result=[]
    for i,v in enumerate(values):
        if v[0] in "'\"":
            v='STRING' if mask else v[1:-1]
        elif mask and v.isidentifier() and v not in reserved and (not i or values[i-1] not in ('.',':')):
            v='ID'
        result.append(v)
    return result

def overlap(old, new, mask):
    # A shared run anywhere in the function is enough. Find maximal exact token
    # runs via a sliding index, including repeated tokens and indented variants.
    n=8
    index={}
    for path in old:
        seq=tokens(path,mask)
        for i in range(len(seq)-n+1):
            index.setdefault(tuple(seq[i:i+n]),[]).append((path,seq,i))
    report={}
    for path in new:
        seq=tokens(path,mask)
        best=(0,'','')
        for i in range(len(seq)-n+1):
            for source,ref,j in index.get(tuple(seq[i:i+n]),[]):
                if i and j and seq[i-1]==ref[j-1]:continue
                k=n
                while i+k<len(seq) and j+k<len(ref) and seq[i+k]==ref[j+k]:
                    k+=1
                best=max(best,(k,source.name,' '.join(seq[i:i+k])))
        if best[0]:report[path.name]=list(best)
    return report

def review(stage,game):
    archive=ROOT/'upstream'
    old=json.loads((archive/'manifest.json').read_text())['files']
    for entry in old:
        assert sha(archive/entry['path'])==entry['sha256'],entry['path']
    old_digests={e['sha256'] for e in old}
    orig=[archive/e['path'] for e in old if e['path'].endswith('.lua')]
    mod=stage/'NomadWheels'
    files=sorted(p for p in mod.rglob('*') if p.is_file())
    current={str(f.relative_to(mod)):sha(f) for f in files}
    assert current==json.loads((stage/'manifest.json').read_text())
    assert old_digests.isdisjoint(current.values())
    for f in files:
        assert not any(word in f.read_bytes().lower() for word in
                       [b'rvinterior',b'rv_interior',b'2822286426',b'/users/',b'/home/deck/',b'upstream/']),f
    lua=[p for p in files if p.suffix=='.lua']
    definitions=set()
    for p in (game/'media/tile_definitions').glob('*.tiles.txt'):
        definitions.update(re.findall(r'(?m)^\s*//\s*([\w-]+_\d+)\s*$',p.read_text(errors='replace')))
    sprites=set()
    for p in files:
        if p.suffix in ('.pzby','.lotheader'):sprites.update(palette(p))
    assert definitions and not sprites-definitions, sorted(sprites-definitions)
    # Compare furniture at room-relative coordinates, ignoring walls, floors
    # and switches. Include both axes and reflections for same-size rooms.
    catalog=ROOT/'docs/nomad-layout-catalog-20261024/catalog.json'
    rooms=[x for x in json.loads(catalog.read_text())['layouts']
           if any(u['state']=='original' for u in x['uses'])]
    groups=json.loads((HERE/'vehicles.json').read_text())
    scores={}
    for g in groups:
        w,h,_=footprint(g)
        tiles=interior(g)
        key='nomad_'+g['key']
        assert template_bytes(tiles,w,h,key)==(mod/'common/media/binmap'/(key+'.pzby')).read_bytes()
        placed={(x,y,s) for (x,y),stack in tiles.items() for s in stack if not
                s.startswith(('floors_','walls_','lighting_indoor_'))}
        assert placed
        best=(0,'')
        for room in rooms:
            if room['size']!=[w,h]:continue
            for mx in (True,False):
                for my in (True,False):
                    old_set={(w-1-c['x'] if mx else c['x'], h-1-c['y'] if my else c['y'],s)
                             for c in room['cells'] if c['z']==0 for s in c['tiles']}
                    best=max(best,(len(placed & old_set),room['id']))
        scores[g['key']]=[best[0],len(placed),best[1]]
        assert best[0] < len(placed), (key,best)
    prior={}
    for p in lua:
        earlier=ROOT/'common/media/lua/server'/('rvInterior'+p.name)
        if earlier.is_file():
            prior[p.name]=round(SequenceMatcher(None,tokens(p),tokens(earlier),autojunk=False).ratio(),4)
    refs={s for g in groups for s in g['scripts']}
    old_ids={s for p in orig for s in re.findall(r"""['"]([\w]+\.[\w]+)['"]""",p.read_text(errors='replace'))}
    return dict(candidate=stage.name,zip_sha256=hashlib.sha256(pack(stage)).hexdigest(),
        archived_files=len(old),archived_lua=len(orig),files=len(files),lua=len(lua),
        identical_upstream_files=0,vanilla_sprites=sorted(sprites),
        exact_runs=overlap(orig,lua,False),masked_runs=overlap(orig,lua,True),
        project_module_token_similarity=prior,upstream_layouts=len(rooms),
        furniture_match_count_total_and_closest=scores,registered_ids=len(refs),
        shared_identifier_count=len(refs & old_ids))

if __name__=='__main__':
    import sys
    if not __debug__:raise SystemExit('Run with assertions enabled')
    game=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Applications/PZ Testing/Game/PZ Testing.app/Contents/Java'
    print(json.dumps(review(build(),game),indent=2))
