"""Build fresh damage shaders for offline/native staging, without installing.

Usage: python3 tools/cortado/stage-damage-shaders.py FRESH_DIRECTORY
Original positions/UVs, contact atlas and lamps are preserved.
"""
from pathlib import Path
import hashlib,json,re,sys
from bodywork_source import source_file

ROOT=Path(__file__).resolve().parents[2]
out=Path(sys.argv[1]).resolve();assert not out.exists();out.mkdir(parents=True)
block=Path(__file__).with_name('damage-fragment.glsl').read_text()
files={}
# Known native leaves use their own part condition over the WHOLE leaf, rather
# than reclassifying their upper trim as the adjacent fixed body. New cosmetic
# bumper/armour parts currently follow the underlying native collision sector.
programs={
    'CortadoBody':('CortadoBody',None),
    'CortadoSatinBody':('CortadoSatinBody',None),
    'CortadoDriverDoor':('CortadoDriverDoor','first[1][0]'),
    'CortadoPassengerDoor':('CortadoDriverDoor','first[0][2]'),
    'CortadoRearDoor':('CortadoDriverDoor','second[2][2]'),
    'CortadoFrontAssembly':('CortadoSatinBody','second[2][1]'),
    'CortadoRearBumper':('CortadoSatinBody','first[0][1]'),
    'CortadoServicePanels':('CortadoSatinBody','second[2][1]'),
    'CortadoBodyArmour':('CortadoSatinBody','first[0][1]'),
}
for name,(base,sector) in programs.items():
    fragment=source_file('shaders/'+base+'.frag').read_text()
    fragment=fragment.replace('// Driver-window native missing/smashed/open state; this shader draws only its door.\nuniform mat4 TextureUninstall1;\n','')
    fragment=fragment.replace('    if (glass > 0.5 && TextureUninstall1[2][0] > 0.5) discard;\n','')
    assert 'uniform mat4 TextureUninstall1;' not in fragment
    selected=block
    if sector:
        selected,count=re.subn(r'float cortadoPanelState\(mat4 first, mat4 second\) \{.*?\n\}',
            'float cortadoPanelState(mat4 first, mat4 second) {\n    return '+sector+';\n}',block,flags=re.S)
        assert count==1
    # A rigid animated leaf contains exactly one native window. Select its
    # known part directly, independently of any imported skin-space position.
    pane={'CortadoDriverDoor':'state[2][0]', 'CortadoPassengerDoor':'state[1][2]',
          'CortadoRearDoor':'state[2][3]'}.get(name)
    if pane:
        selected,count=re.subn(r'float cortadoGlassState\(mat4 state\) \{.*?\n\}',
            'float cortadoGlassState(mat4 state) {\n    return '+pane+';\n}',selected,flags=re.S)
        assert count==1
    fragment=fragment.replace('void main() {',selected+'\nvoid main() {')
    fragment=fragment.replace('vec3 paint = surface.rgb;','vec3 paint = cortadoDamage(surface.rgb, mask);')
    suffix='.vert' if base=='CortadoDriverDoor' else '_static.vert'
    vertex=source_file('shaders/'+base+suffix).read_text()
    vertex=vertex.replace('varying vec3 camperView;','varying vec3 camperView;\nvarying vec3 camperLocal;')
    # FileTask_LoadMesh.loadFBX includes MAKE_LEFT_HANDED. Recover authored
    # coordinates only for procedural damage; never alter render positions,
    # normals, bone palettes or model transforms to compensate for this.
    vertex=vertex.replace('    camperUV = uv;',
        '    camperLocal = vec3(vertex.x, vertex.y, -vertex.z);\n    camperUV = uv;')
    for filename,content in ((name+'.frag',fragment),(name+suffix,vertex)):
        (out/filename).write_text(content);files[filename]=hashlib.sha256(content.encode()).hexdigest()
(out/'manifest.json').write_text(json.dumps(dict(files=files,native_game_verified=False),indent=2)+'\n')
print('Staged',len(files),'shader sources; no installed files changed')
