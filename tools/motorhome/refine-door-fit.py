"""Bounded door-fit authoring and exact native derivation; background only.

Blender PINNED_MASTER.blend --python THIS -- FRESH_DIRECTORY
Writes a new editable master and full-body stage; never installs a payload.
"""
from pathlib import Path
import copy,hashlib,json,re,shutil,subprocess,sys
import bpy
from mathutils import Vector

assert bpy.app.background
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(HERE))
from model_geometry import model_matrix
from door_geometry import faces
from door_fbx import rewrite_geometry

COMMIT='7f1816e';read=lambda p:subprocess.check_output(['git','show',COMMIT+':'+str(p)],cwd=ROOT)
master=Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={'cdbeface4f29ed4059a8b3c5540692312ee789c257f828fc0fae96242a3327b2':'compact',
      '2ddb1326ef867f9471deb15db852c9e6bca5c88cbc4badb989a9714425fe5de6':'large'}
master_sha=sha(master);assert master_sha in pins
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve();assert not OUT.exists()
OUT.mkdir(parents=True);native=OUT/'native';(native/'models').mkdir(parents=True);(native/'textures').mkdir()
baseline=json.loads(read('tools/motorhome/finished-native-assets.json'));records=[];changes=[]
stem=lambda s:re.sub(r'\.\d+$','',s)


def vehicle_point(label,p,factor,armored):
    p=list(p)
    if label=='Cab entrance step':p[0]=min(abs(p[0]),1.045)*(1 if p[0]>=0 else -1)
    elif label=='Rear entrance step':p[1]=max(p[1],-2.68*factor)
    elif label=='Closed cab door threshold':p[2]-=.014
    elif label=='Closed rear door threshold' and not armored:p[2]-=.016
    elif label=='Rear door' and armored and p[2]<.61:p[2]+=.035
    return p


for scene_name,suffix in (('01 Ivory Base','IvoryBase'),('02 Forest Base','ForestBase'),('03 Ivory Armored','IvoryArmored'),('04 Forest Armored','ForestArmored')):
    scene=bpy.data.scenes[scene_name];bpy.context.window.scene=scene;scene.frame_set(1)
    large=bool(scene.get('large_review'));factor=1.18 if large else 1;armored='Armored' in suffix
    name='NW_Finished'+('Motorhome' if large else 'Compact')+suffix
    revised=[]
    for obj in bpy.data.collections[scene_name].objects:
        if obj.type!='MESH':continue
        label=stem(obj.name);matrix=model_matrix(obj);inverse=matrix.inverted();count=0
        for vertex in obj.data.vertices:
            original=matrix@vertex.co;new=vehicle_point(label,original,factor,armored)
            if max(abs(a-b) for a,b in zip(original,new))>1e-8:
                vertex.co=inverse@Vector(new);count+=1
        if count:
            obj.data.update();obj['door_fit_revision']='internal-clearance-v1'
            revised.append(dict(owner=obj.name,changed_raw_vertices=count))
    assert len(revised)==6,(scene_name,revised)
    changes.append(dict(scene=scene_name,owners=revised))
    asset=copy.deepcopy(next(a for a in baseline['assets'] if a['name']==name))
    blob=read('common/media/models_X/vehicles/'+name+'.fbx')
    assert hashlib.sha256(blob).hexdigest()==asset['fbx_sha256']
    ownership=json.loads(read(asset['ownership_path']));polys,fields=faces(blob)
    positions=[fields['Vertices'][i:i+3] for i in range(0,len(fields['Vertices']),3)]
    for owner in ownership['owners']:
        for vi in range(*owner['vertices']):
            x,y,z=positions[vi];p=vehicle_point(stem(owner['name']),(x/10,-z/10,y/10+.4),factor,armored)
            original=(x/10,-z/10,y/10+.4);updated=[x,y,z]
            for axis,native_axis,scale,offset in ((0,0,10,0),(1,2,-10,0),(2,1,10,-4)):
                if abs(p[axis]-original[axis])>1e-8:updated[native_axis]=p[axis]*scale+offset
            positions[vi]=updated
    output=native/'models'/(name+'.fbx');output.write_bytes(rewrite_geometry(blob,positions))
    asset['fit_source_fbx_sha256']=asset['fbx_sha256'];asset['fbx_sha256']=sha(output)
    for suffix,key in (('','texture'),('_Mask','mask'),('_Lights','lights')):
        path='common/media/textures/Vehicles/'+name+suffix+'.png';data=read(path)
        assert hashlib.sha256(data).hexdigest()==asset['texture_sha256'][key]
        (native/'textures'/(name+suffix+'.png')).write_bytes(data)
    for key in ('files','ownership_path','native_imported_vertices'):asset.pop(key,None)
    asset['fit_revision']='internal-clearance-v1';records.append((asset,ownership))
    scene['motorhome_door_fit']='internal-clearance-v1'
target=OUT/('Nomad_'+pins[master_sha]+'_DoorFit_v1.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(target));new_sha=sha(target)
for asset,ownership in records:
    asset['source_sha256']=new_sha;ownership['source_sha256']=new_sha
    path=native/asset['ownership_file'];path.write_text(json.dumps(ownership,indent=2)+'\n')
    asset['ownership_sha256']=sha(path)
manifest=dict(source_commit=COMMIT,source_blend=str(target),source_sha256=new_sha,
    parent_blend=str(master),parent_sha256=master_sha,fit_revision='internal-clearance-v1',
    changes=changes,assets=[a for a,o in records],scope='bounded authoring/full-body stage; contact rebake and native moving-part acceptance pending')
(native/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
assert sha(master)==master_sha
print('NOMAD_DOOR_FIT_SOURCE',target,new_sha,flush=True)
