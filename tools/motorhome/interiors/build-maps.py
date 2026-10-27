"""Stage new independent Nomad room pools with the existing B42 cell encoder.

Usage: python3 THIS FRESH_STAGE. Never writes to installed maps or old rooms.
"""
from pathlib import Path
import hashlib,importlib.util,json,sys,tempfile,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('nomad_native_encoder',ROOT/'scripts/build-ford-interior.py')
encoder=importlib.util.module_from_spec(spec);spec.loader.exec_module(encoder)
checking='--check' in sys.argv
temporary=tempfile.TemporaryDirectory(prefix='nomad-map-check-') if checking else None
out=Path(temporary.name)/'stage' if checking else Path(sys.argv[1]).resolve()
assert not out.exists();out.mkdir(parents=True)
mapdir=out/'common/media/maps/vehicle_interior';mapdir.mkdir(parents=True)
existing={p.name for p in (ROOT/'common/media/maps/vehicle_interior').iterdir() if p.is_file()};allassets={};records=[]
if checking:
    installed=json.loads((ROOT/'docs/nomad-interiors-map.json').read_text())
    existing-=set(r['path'] for r in installed['files'])
for family in ('compact','large'):
    p=HERE/(family+'-layout.json');layout=json.loads(p.read_text());width,length=layout['size'];ox,oy=layout['origin']
    assert width==3 and length==(5 if family=='compact' else 8) and layout['grid']==5 and layout['stride']==60
    assert ox+240+width<256 and oy+240+length+1<256
    passage={(r['x'],r['y']+dy) for r in layout['clear_floor_runs'] for dy in range(r['length'])}
    assert tuple(layout['entry']) in passage and passage=={(1,y) for y in range(length)}
    background={(x,y,0):['f_rvinterior1_0'] for x in range(256) for y in range(256)};squares={p:list(v) for p,v in background.items()};rooms=[]
    for row in range(5):
        for column in range(5):
            x,y=ox+column*60,oy+row*60;rooms.append((x,y,width,length))
            for dx in range(width):
                for dy in range(length):
                    tile=['floors_interior_tilesandwood_01_42']
                    if dx==0:tile.append('f_rvinterior1_62' if dy==0 else 'f_rvinterior1_60')
                    elif dy==0:tile.append('f_rvinterior1_61')
                    if [dx,dy]==layout['entry']:tile.append('lighting_indoor_01_0')
                    squares[x+dx,y+dy,0]=tile;squares[x+dx,y+dy,1]=['floors_exterior_street_01_14']
            for dy in range(length):squares[x+width,y+dy,0]+=['f_rvinterior1_40','overlay_grime_wall_01_0']
            for dx in range(width+1):squares[x+dx,y+length,0]+=['f_rvinterior1_43' if dx==width else 'f_rvinterior1_41','overlay_grime_wall_01_3' if dx==width else 'overlay_grime_wall_01_1']
            for item in layout['floor_overlays']:
                assert (item['x'],item['y']) in passage;squares[x+item['x'],y+item['y'],0].append(item['sprite'])
            for item in layout['furniture']:
                assert (item['x'],item['y']) not in passage;squares[x+item['x'],y+item['y'],0].append(item['sprite'])
    assets=encoder.encode_cell(layout['cell'],squares,rooms,layout['room_name'])
    for dx in range(-1,2):
        for dy in range(-1,2):
            if dx or dy:assets.update(encoder.encode_cell([layout['cell'][0]+dx,layout['cell'][1]+dy],background,[],layout['room_name']))
    assert not set(assets)&existing,'New pool overwrites an existing/converted cell'
    assert not set(assets)&set(allassets),'Nomad pools/black halos overlap'
    allassets.update(assets)
    records.append(dict(family=family,layout_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),size=layout['size'],instances=25,
        origin=[layout['cell'][0]*256+ox,layout['cell'][1]*256+oy],entry=[layout['cell'][0]*256+ox+1,layout['cell'][1]*256+oy,0],
        generator_offset=[3,length+2,0],files=sorted(assets)))
for name,blob in allassets.items():(mapdir/name).write_bytes(blob)
lines=['require "rvInteriorShared"','-- New original vehicle IDs only; prior pools/allocations remain untouched.',
    'local function registerNomadHomes()']
for record in records:
    prefix='NWNomadCompact' if record['family']=='compact' else 'NWNomadMotorhome';canonical='Base.'+prefix+'Ivory'
    entry=', '.join(map(str,record['entry']));generator=', '.join(map(str,record['generator_offset']))
    lines += ['if not RVInterior.interior["'+canonical+'"] then',
        '    RVInterior.addInterior("'+canonical+'", {'+entry+'}, {'+generator+'})',
        'else',
        '    local p = RVInterior.getInteriorParameters("'+canonical+'")',
        '    local entry, generator = {'+entry+'}, {'+generator+'}',
        '    for axis = 1, 3 do assert(p.entryPoint[axis] == entry[axis] and p.generatorOffset[axis] == generator[axis], "Nomad room remap requires a migration") end',
        'end','RVInterior.canEnterFromBack("'+canonical+'", true)']
    for suffix in ('Forest','IvoryArmored','ForestArmored'):
        lines.append('if not RVInterior.interior["Base.'+prefix+suffix+'"] then RVInterior.shareInterior("Base.'+prefix+suffix+'", "'+canonical+'") else assert(RVInterior.getVehicleName("Base.'+prefix+suffix+'") == "'+canonical+'", "Nomad alias changed") end')
        lines.append('RVInterior.canEnterFromBack("Base.'+prefix+suffix+'", true)')
lines += ['end','Events.OnGameBoot.Add(registerNomadHomes)']
script=out/'common/media/lua/shared/rvInteriorNomadLiving.lua';script.parent.mkdir(parents=True);script.write_text('\n'.join(lines)+'\n')
manifest=dict(scope='new staged rooms only; exact native interactions/light/ownership/save tests pending',pools=records,
    files={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()})
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if checking:
    assert set(manifest['files'])==set(installed['payload_files'])
    for relative,digest in manifest['files'].items():
        assert digest==installed['payload_files'][relative]
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==digest,'Installed Nomad map/registration differs from deterministic source: '+relative
    subprocess.run([sys.executable,str(HERE/'check-maps.py'),str(out)],check=True,stdout=subprocess.DEVNULL)
    subprocess.run(['/opt/homebrew/bin/lua',str(HERE/'check-registration.lua'),str(ROOT)],cwd=ROOT,check=True)
    temporary.cleanup()
    print('PASS deterministic installed Nomad maps/registration, native footprints, roofs and preserved pool contracts')
    raise SystemExit
print('STAGED two new 25-room pools,',len(allassets),'native map files; no installed or saved room changed')
