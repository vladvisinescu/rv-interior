"""Build Nomad-only native state shaders in a fresh ignored stage; no install."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve();assert not out.exists();out.mkdir(parents=True)
block=(HERE/'damage-fragment.glsl').read_text();files={}
for name,side,sector in [('NW_MotorhomeBody',None,None),('NW_MotorhomeLargeBody',None,None),('NW_MotorhomeDriverDoor','Driver','first[1][0]'),
                         ('NW_MotorhomePassengerDoor','Passenger','first[0][2]'),('NW_MotorhomeRearDoor','Rear','second[2][2]')]:
    door=side is not None;source=HERE/'prototype-shaders' if door else ROOT/'common/media/shaders'
    base='NW_MotorhomeDoor' if door else 'NW_MotorhomeBody';suffix='.vert' if door else '_static.vert'
    def original(filename):
        if door:return (source/filename).read_text()
        return subprocess.check_output(['git','show','7f1816e:common/media/shaders/'+filename],cwd=ROOT).decode()
    vertex=original(base+suffix);fragment=original(base+'.frag');selected=block
    if name=='NW_MotorhomeLargeBody':
        selected=selected.replace('nomadLocal.z > -24.15','nomadLocal.z > -28.497').replace('nomadLocal.z < -9.0','nomadLocal.z < -10.62')
        selected=selected.replace('float nomadLengthScale() { return 1.0; }','float nomadLengthScale() { return 1.18; }')
    if door:
        selected,n=re.subn(r'float nomadPanel\(mat4 first, mat4 second\) \{.*?\n\}',
            'float nomadPanel(mat4 first, mat4 second) { return '+sector+';\n}',selected,flags=re.S);assert n==1
        selected=selected.replace('float exterior=step(10.0,abs(nomadLocal.x))+step(22.0,nomadLocal.y);','float exterior=1.0;')
        # Cab entry leaves are opaque in the approved Nomad design. The only
        # glazed moving leaf is the rear; use its identity, never bone-space XYZ.
        pane='state[2][3]' if side=='Rear' else '0.0'
        selected,n=re.subn(r'float nomadWindow\(mat4 state\) \{.*?\n\}',
            'float nomadWindow(mat4 state) { return '+pane+';\n}',selected,flags=re.S);assert n==1
        if side=='Rear':
            selected,n=re.subn(r'vec2 nomadCrackPoint\(\) \{.*?\n\}',
                'vec2 nomadCrackPoint() { return nomadLocal.xy/10.0-vec2(0.05,1.59);\n}',selected,flags=re.S);assert n==1
    vertex=vertex.replace('varying vec3 camperView;','varying vec3 camperView;\nvarying vec3 nomadLocal;')
    assert vertex.count('    camperUV = uv;')==1
    # FileTask_LoadMesh imports with MAKE_LEFT_HANDED: native vertex Z is
    # opposite the approved FBX source. Keep procedural ownership in source space.
    vertex=vertex.replace('    camperUV = uv;','    nomadLocal = vec3(vertex.x, vertex.y, -vertex.z);\n    camperUV = uv;')
    fragment=fragment.replace('void main() {',selected+'\nvoid main() {')
    assert fragment.count('vec3 paint = surface.rgb;')==1
    fragment=fragment.replace('vec3 paint = surface.rgb;','vec3 paint = nomadDamage(surface.rgb, mask);')
    for fn,text in [(name+suffix,vertex),(name+'.frag',fragment)]:
        (out/fn).write_text(text);files[fn]=hashlib.sha256(text.encode()).hexdigest()
(out/'manifest.json').write_text(json.dumps(dict(files=files,scope='offline candidate; native acceptance pending'),indent=2)+'\n')
print('Staged',len(files),'Nomad shader sources; installed payload untouched')
