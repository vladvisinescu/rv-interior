"""Closed-surface preservation across the four installed native rigid groups.

The immutable fused predecessor defines every face and corner attribute; the
accepted Run45 certificate independently pins the rig and self-contact bake.
"""
import copy,json,re,subprocess
from pathlib import Path
from contact_contract import digest,rgba8_png,rgb_signature,sample_roof
from door_geometry import ROOT,faces

def committed(revision,path):
    return subprocess.check_output(['git','show',revision+':'+path],cwd=ROOT)

def fit_position(point,label,large,armored):
    result=list(point);label=re.sub(r'\.\d+$','',label);factor=1.18 if large else 1
    if label=='Cab entrance step' and abs(point[0])>10.45:result[0]=10.45 if point[0]>0 else -10.45
    elif label=='Rear entrance step' and point[2]>26.8*factor:result[2]=26.8*factor
    elif label=='Closed cab door threshold':result[1]-=.14
    elif label=='Closed rear door threshold' and not armored:result[1]-=.16
    elif label=='Rear door' and armored and point[1]<2.1:result[1]+=.35
    return result

def same_face(actual,expected):
    if len(actual)!=len(expected):return False
    def same(a,b):
        return all(abs(x-y)<1e-12 for key in ('p','n') for x,y in zip(a[key],b[key])) and a['uv']==b['uv']
    return any(all(same(a,expected[(i+shift)%len(actual)]) for i,a in enumerate(actual)) for shift in range(len(actual)))

def check_assembly(payload,asset,guard=None):
    payload=Path(payload);name=asset['name'];family='large' if asset['large'] else 'compact'
    baseline=json.loads(committed('7f1816e','tools/motorhome/finished-native-assets.json'))
    previous=next(a for a in baseline['assets'] if a['name']==name)
    ownership=json.loads(committed('7f1816e',previous['ownership_path']))
    original,_=faces(committed('7f1816e','common/media/models_X/vehicles/'+name+'.fbx'))
    source=copy.deepcopy(original);groups=[None]*len(source);labels=[None]*len(source)
    for owner in ownership['owners']:
        for fi in range(*owner['faces']):
            assert groups[fi] is None;groups[fi]=owner['door_group'];labels[fi]=owner['name']
            for corner in source[fi]:corner['p']=fit_position(corner['p'],owner['name'],asset['large'],'Armored' in name)
    certificate=json.loads(committed('09fdbba','docs/evidence/motorhome-door-fit-20261027/'+family+'-rig-manifest.json'))
    accepted=next(a for a in certificate['assets'] if a['name']==name)
    assert set(groups)=={'fixed','left_cab','right_cab','rear'}
    counts={};fixed=None;selection=None
    for part in accepted['parts']:
        path=payload/'common/media/models_X/vehicles'/(part['name']+'.fbx');blob=path.read_bytes()
        extended=part['group']=='fixed' and guard is not None
        if not extended:assert digest(blob)==part['sha256'],'Accepted native rig changed'
        current,fields=faces(blob);selected=[i for i,g in enumerate(groups) if g==part['group']]
        assert len(selected)==part['faces'] and len(fields['PolygonVertexIndex'])<65000
        assert len(current)==len(selected)+(guard['faces'] if extended else 0)
        assert all(same_face(a,source[fi]) for a,fi in zip(current[:len(selected)],selected)),'Source face/normal/UV was lost, moved or duplicated'
        if extended:
            extra=current[len(selected):]
            assert corner_signature(extra)==guard['corner_signature'],'Guard geometry/normal/UV differs from pinned source export'
            assert all(c['uv'][1]==(-1.0,-1.0) for f in extra for c in f),'New guards must not read unrelated contact charts'
        counts[part['group']]=len(selected)
        if part['group']=='fixed':fixed=current[:len(selected)];selection=selected
    assert sum(counts.values())==len(original)==asset['faces']
    mask=payload/'common/media/textures/Vehicles'/(name+'_Mask.png');width,height,rows=rgba8_png(mask.read_bytes())
    old_mask=committed('7f1816e','common/media/textures/Vehicles/'+name+'_Mask.png')
    ow,oh,old_rows=rgba8_png(old_mask);assert (width,height)==(ow,oh)==(1024,1024)
    assert rgb_signature(rows)==rgb_signature(old_rows) and rows==list(reversed(rows)),'Material roles or V-safe mask changed'
    self_proof=json.loads(committed('09fdbba','docs/evidence/motorhome-door-fit-20261027/'+family+'-self-contact-checks.json'))
    assert digest(mask.read_bytes())==next(a for a in self_proof if a['name']==name)['mask_sha256']
    # Remap the two original physical owners into the fixed group's face order.
    remapped={'owners':[]}
    for owner in ownership['owners']:
        if not (owner['name'].startswith('Dead flat roof') or owner['name'].startswith('Small rooftop AC')):continue
        indices=[i for i,fi in enumerate(selection) if owner['faces'][0]<=fi<owner['faces'][1]]
        assert indices and indices==list(range(indices[0],indices[-1]+1))
        remapped['owners'].append(dict(name=owner['name'],faces=[indices[0],indices[-1]+1]))
    contact_faces=[[dict(p=c['p'],uv=c['uv'][1]) for c in face] for face in fixed]
    roof=sample_roof(rows,contact_faces,remapped)
    return dict(name=name,complete_closed_faces=sum(counts.values()),rigid_group_faces=counts,
        original_corner_attributes=True,bounded_fit_only=True,**roof)

def corner_signature(polygons):
    # Ignore FBX control-point numbering; bind actual ordered corner attributes.
    return digest(json.dumps([[[list(map(float,c['p'])),list(map(float,c['n'])),[list(map(float,u)) for u in c['uv']]] for c in f] for f in polygons],separators=(',',':')).encode())
