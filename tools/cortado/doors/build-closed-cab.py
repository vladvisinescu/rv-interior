"""Background-only whole-owner cab omission from an accepted driver assembly.

Reproducibly reads the approved Git baseline, writes a fresh ignored stage, and
copies the animated leaf byte-for-byte. It never opens a master or installs.
"""
from pathlib import Path
import argparse,base64,copy,hashlib,importlib.util,json,subprocess,sys,zlib
import bpy

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(ROOT/'tools/cortado'))
from cab_contents import CAB_CONTENT_OWNERS,omit_cab_contents
from fbx_normals import normalize_native_normals
spec=importlib.util.spec_from_file_location('assembly',Path(__file__).with_name('check-assembly.py'))
assembly=importlib.util.module_from_spec(spec);spec.loader.exec_module(assembly)

def sha(blob):return hashlib.sha256(blob).hexdigest()

def git_bytes(revision,path):
    return subprocess.run(['git','show',revision+':'+path],cwd=ROOT,check=True,capture_output=True).stdout

def data_vector(point):return (point[0],-point[2],point[1])

def write_static(path,name,polygons):
    scene=bpy.data.scenes.new('Cortado opaque cab exterior')
    bpy.context.window.scene=scene
    vertices=[];faces=[];lookup={};uvs=[[],[]]
    for polygon in polygons:
        face=[]
        for corner in polygon:
            point=data_vector(corner['p'])
            if point not in lookup:lookup[point]=len(vertices);vertices.append(point)
            face.append(lookup[point])
            for layer in range(2):uvs[layer].append(corner['uv'][layer])
        faces.append(face)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update()
    for i in range(2):
        uv=mesh.uv_layers.new(name='UVMap' if i==0 else 'ContactSurface')
        for corner,value in zip(uv.data,uvs[i]):corner.uv=value
    for face in mesh.polygons:face.use_smooth=True
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    assert obj.name==mesh.name==name
    with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],active_object=obj,object=obj,selected_objects=[obj],selected_editable_objects=[obj]):
        bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},
            global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',
            bake_space_transform=True,axis_forward='-Z',axis_up='Y',add_leaf_bones=False,bake_anim=False)
    normalize_native_normals(path)
    exported,_=assembly.geometry(path)
    assert len(exported)==len(polygons)
    exact=[]
    for actual,original in zip(exported,polygons):
        assert len(actual)==len(original)
        matches=[]
        for shift in range(len(original)):
            if all(actual[i]['p']==original[(i+shift)%len(original)]['p'] and actual[i]['uv']==original[(i+shift)%len(original)]['uv'] for i in range(len(actual))):matches.append(shift)
        assert matches,'Export changed retained position/UV attributes'
        for i in range(len(actual)):exact.extend(original[(i+matches[0])%len(original)]['n'])
    normalize_native_normals(path,exact)
    final,fields=assembly.geometry(path)
    assert assembly.digest(final)==assembly.digest(polygons),'Retained corner attributes changed'
    split={(tuple(c['p']),tuple(c['n']),tuple(c['uv'][0]),tuple(c['uv'][1])) for polygon in final for c in polygon}
    mesh.calc_loop_triangles()
    return dict(name=name,vertices=len(fields['Vertices'])//3,faces=len(final),
        triangles=len(mesh.loop_triangles),split_vertices=len(split),discarded_degenerate=0,
        min_m=[min(p[i] for p in vertices)/10 for i in range(3)],
        max_m=[max(p[i] for p in vertices)/10 for i in range(3)])

def build(edition,output,revision):
    assert bpy.app.background
    assert not output.exists(),'Use a fresh staging directory'
    output.mkdir(parents=True);(output/'models').mkdir();(output/'reference').mkdir()
    prefix='Cortado_'+edition
    source_manifest='tools/cortado/'+('native-assets.json' if edition=='Nightcap' else 'assets-'+edition.lower()+'.json')
    accepted=json.loads(git_bytes(revision,source_manifest));parent=accepted['driver_door']
    reference=json.loads(git_bytes(revision,'tools/cortado/doors/closed-reference-'+edition.lower()+'.json'))
    body_rel='common/media/models_X/vehicles/'+prefix+'.fbx'
    leaf_rel='common/media/models_X/vehicles/'+prefix+'_DriverDoor.fbx'
    body=git_bytes(revision,body_rel);leaf=git_bytes(revision,leaf_rel)
    known={f['path']:f['sha256'] for f in accepted['files']}
    assert sha(body)==known[body_rel] and sha(leaf)==known[leaf_rel]
    source=output/'reference'/(prefix+'.fbx');source.write_bytes(body)
    old_leaf=output/'models'/(prefix+'_DriverDoor.fbx');old_leaf.write_bytes(leaf)
    # Read the immutable original output ownership, independent of current files.
    owners=json.loads(zlib.decompress(base64.b85decode(reference['output_provenance_zlib85'])).decode())
    polygons,_=assembly.geometry(source)
    new,labels,ids,kept,omission=omit_cab_contents(polygons,owners['fixed'],owners['fixed_source_faces'])
    assert not CAB_CONTENT_OWNERS.intersection(owners['moving'])
    owners['fixed']=labels;owners['fixed_source_faces']=ids
    geometry=write_static(output/'models'/(prefix+'.fbx'),prefix,new)
    assert old_leaf.read_bytes()==leaf,'Animated driver leaf changed'
    report=copy.deepcopy(parent)
    report.update(omission)
    report.update(edition=edition,source_static_fbx=str(source),source_static_sha256=sha(body),
        source_static_revision=revision,parent_driver_leaf_sha256=sha(leaf),fixed_faces=len(new))
    report['geometry']['fixed']=geometry
    remap={old:i for i,old in enumerate(kept)}
    report['new_relief_faces']=[remap[i] for i in report['new_relief_faces']]
    for owner in omission['omitted_cab_owners']:
        record=report['objects'][owner];record['omitted']=record['fixed'];record['fixed']=0
    report['notes'].append('31 decorative exterior cab-content objects /522 whole source faces omitted; retained corner data exact and animated leaf byte-identical.')
    (output/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    (output/'face-owners.json').write_text(json.dumps(owners,separators=(',',':'))+'\n')
    print('CORTADO_CLOSED_CAB',edition,len(new),'fixed faces',len(omission['omitted_cab_source_faces']),'omitted; leaf byte-identical',sha(leaf),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edition',choices=('Nightcap','Sunbrew','CriticalBrew'),required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--baseline-revision',default='e352b9f')
    options=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    build(options.edition,options.output.resolve(),options.baseline_revision)
