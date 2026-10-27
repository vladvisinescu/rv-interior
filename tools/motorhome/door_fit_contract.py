"""Independent bounded-fit contract against complete bodies at 7f1816e."""
import copy,hashlib,json,re,subprocess
from pathlib import Path
from door_geometry import ROOT,faces,nodes,walk

COMMIT='7f1816e'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:subprocess.check_output(['git','show',COMMIT+':'+str(p)],cwd=ROOT)
baseline=json.loads(read('tools/motorhome/finished-native-assets.json'))


def verify_tree(candidate,original,owners,large,armored):
    candidate=copy.deepcopy(candidate)
    current=next(n for n in walk(candidate) if n[0]=='Vertices')[1][0]
    previous=next(n for n in walk(original) if n[0]=='Vertices')[1][0]
    assert len(current)==len(previous)
    factor=1.18 if large else 1;changed=[]
    for owner in owners['owners']:
        label=re.sub(r'\.\d+$','',owner['name']);count=0
        for vi in range(*owner['vertices']):
            old=list(previous[vi*3:vi*3+3]);new=list(current[vi*3:vi*3+3]);expected=old.copy()
            if label=='Cab entrance step' and abs(old[0])>10.45:expected[0]=10.45 if old[0]>0 else -10.45
            elif label=='Rear entrance step' and old[2]>26.8*factor:expected[2]=26.8*factor
            elif label=='Closed cab door threshold':expected[1]-=.14
            elif label=='Closed rear door threshold' and not armored:expected[1]-=.16
            elif label=='Rear door' and armored and old[1]<2.1:expected[1]+=.35
            assert max(abs(a-b) for a,b in zip(new,expected))<1e-12,(owner['name'],vi,'Unbounded or wrong fit change',new,expected)
            if new!=old:count+=1
        if count:changed.append(dict(owner=owner['name'],changed_native_vertices=count))
    assert len(changed)==6,changed
    next(n for n in walk(candidate) if n[0]=='Vertices')[1][0]=previous
    assert candidate==original,'Any non-position FBX data changed'
    return changed


def check_stage(stage):
    stage=Path(stage);m=json.loads((stage/'manifest.json').read_text())
    assert m['source_commit']==COMMIT and m['fit_revision']=='internal-clearance-v1'
    assert sha(Path(m['source_blend']).read_bytes())==m['source_sha256']
    reports=[];articulated=m.get('articulated_contact_revision')=='self-parts-v1'
    if articulated:
        from contact_contract import rgba8_png,rgb_signature,corners,sample_roof
        proof=json.loads((stage/'articulation-checks.json').read_text());assert len(proof)==4
        independence=proof[0]['independence_control']
        assert independence.get('self_max_delta',0)<=1 and independence['coupled_negative_changed_pixels']>30
    for asset in m['assets']:
        old=next(a for a in baseline['assets'] if a['name']==asset['name'])
        original=read('common/media/models_X/vehicles/'+asset['name']+'.fbx')
        assert sha(original)==asset['fit_source_fbx_sha256']==old['fbx_sha256']
        owners=json.loads(read(old['ownership_path']))
        owner_blob=(stage/asset['ownership_file']).read_bytes();assert sha(owner_blob)==asset['ownership_sha256']
        new_owners=json.loads(owner_blob);new_owners['source_sha256']=owners['source_sha256']
        assert new_owners==owners,'Semantic spans/roles changed'
        blob=(stage/'models'/(asset['name']+'.fbx')).read_bytes();assert sha(blob)==asset['fbx_sha256']
        changed=verify_tree(nodes(blob),nodes(original),owners,asset['large'],'Armored' in asset['name'])
        for suffix,key in (('','texture'),('_Mask','mask'),('_Lights','lights')):
            data=(stage/'textures'/(asset['name']+suffix+'.png')).read_bytes()
            if key=='mask' and articulated:
                width,height,rows=rgba8_png(data);ow,oh,old_rows=rgba8_png(read('common/media/textures/Vehicles/'+asset['name']+'_Mask.png'))
                assert (width,height)==(ow,oh)==(1024,1024) and rows==list(reversed(rows))
                assert rgb_signature(rows)==rgb_signature(old_rows),'Optical/lamp/material RGB changed'
                assert sha(data)==asset['texture_sha256']['mask']==asset['articulated_contact']['mask_sha256']
                p=next(p for p in proof if p['name']==asset['name']);assert p['mask_sha256']==sha(data) and p['model_sha256']==sha(blob)
                assert set(p['groups'])=={'fixed','left_cab','right_cab','rear'}
                assert asset['articulated_contact']['only_local'] and asset['articulated_contact']['added_texture_memory_bytes']==0
                sample_roof(rows,corners(blob)[2],owners)
            else:assert sha(data)==old['texture_sha256'][key]
        reports.append(dict(name=asset['name'],fbx_sha256=asset['fbx_sha256'],changed_owners=changed,articulated_contact=articulated))
    return dict(source_sha256=m['source_sha256'],revision=m['fit_revision'],assets=reports)
