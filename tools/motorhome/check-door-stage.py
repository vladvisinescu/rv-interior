"""Independent exact assembly checks against the committed pre-door Nomads."""
import copy,hashlib,json,math,re,subprocess,sys
from pathlib import Path
from door_geometry import faces,ROOT

COMMIT='7f1816e'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda path:subprocess.check_output(['git','show',COMMIT+':'+str(path)],cwd=ROOT)
baseline=json.loads(read('tools/motorhome/finished-native-assets.json'))


def signature(face):
    corners=[json.dumps([c['p'],c['n'],c['uv']],separators=(',',':')) for c in face]
    return min(tuple(corners[i:]+corners[:i]) for i in range(len(corners)))


def verify(row,actual,source,owners,pivot_reference=None):
    assert row['source_commit']==COMMIT
    groups=['fixed','left_cab','right_cab','rear']
    assert [p['group'] for p in row['parts']]==groups
    provenance=[None]*len(source);names=[None]*len(source)
    for o in owners['owners']:
        for i in range(*o['faces']):
            assert provenance[i] is None
            provenance[i]=o['door_group'];names[i]=o['name']
    coverage=[]
    for part in row['parts']:
        expected=[i for i,g in enumerate(provenance) if g==part['group']]
        assert part['source_faces']==expected,'Wrong native ownership/duplicate/omitted face'
        assert part['owners']==[names[i] for i in expected]
        polys=actual[part['name']]
        assert len(polys)==part['faces']==len(expected),'Lost or additional source surfaces'
        assert [signature(f) for f in polys]==[signature(source[i]) for i in expected], 'Position/winding/normal/UV protection failed'
        coverage+=expected
        for poly in polys:
            for c in poly:assert abs(sum(n*n for n in c['n'])-1)<1e-4
        if part['group']=='fixed':continue
        group=part['group'];side,angle={'left_cab':('Driver',-75),'right_cab':('Passenger',75),'rear':('Rear',-80)}[group]
        assert part['side']==side and part['open_degrees']==angle
        family=row.get('animation_family','')
        assert family==('Motorhome' if 'Motorhome' in row['name'] else 'Compact') or not family
        assert part['clip']=='NWNomad'+family+side+'Closing' and part['hinge_bone']=='NWNomad'+side+'Hinge'
        skin=[o for o in owners['owners'] if o['door_group']==group and
            (re.sub(r'\.\d+$','',o['name'])=='Rear door' if group=='rear' else o['name'].startswith('Cab door seam') and 'trim' not in o['name'])]
        assert len(skin)==1
        pivot_faces=source if pivot_reference is None else pivot_reference
        skin_points=[c['p'] for f in pivot_faces[slice(*skin[0]['faces'])] for c in f]
        sign=-1 if group=='left_cab' else 1
        pins=[o for o in owners['owners'] if o['name'].startswith('Rear fixed hinge pin' if group=='rear' else 'Cab fixed hinge pin')]
        pin_points=[]
        for o in pins:
            pp=[c['p'] for f in pivot_faces[slice(*o['faces'])] for c in f]
            if group=='rear' or sum(p[0] for p in pp)*sign>0:pin_points+=pp
        assert pin_points
        expected_pivot=[sum(p[0] for p in pin_points)/len(pin_points),
            (min(p[1] for p in skin_points)+max(p[1] for p in skin_points))/2,
            sum(p[2] for p in pin_points)/len(pin_points)]
        assert max(abs(a-b) for a,b in zip(part['pivot_fbx'],expected_pivot))<1e-5,'Pivot does not match original hinge pins/skin center'
    assert sorted(coverage)==list(range(len(source)))
    return dict(source_faces=len(source),fixed_faces=len(actual[row['parts'][0]['name']]),
        moving_faces=sum(len(actual[p['name']]) for p in row['parts'][1:]),protected_channels=['position','winding','normal','UV0','UV2'])


stage=Path(sys.argv[1]).resolve();manifest=json.loads((stage/'manifest.json').read_text());reports=[]
fit_stage=Path(manifest['fit_source_stage']) if manifest.get('fit_source_stage') else None
if fit_stage:
    from door_fit_contract import check_stage
    fit_checked=check_stage(fit_stage);fit_manifest=json.loads((fit_stage/'manifest.json').read_text())
    assert fit_checked['source_sha256']==manifest['source_master_sha256']
assert len(manifest['assets'])==4
for row in manifest['assets']:
    asset=next(a for a in baseline['assets'] if a['name']==row['name'])
    blob=read('common/media/models_X/vehicles/'+row['name']+'.fbx')
    assert sha(blob)==asset['fbx_sha256'];pivot_reference=faces(blob)[0]
    owners_blob=read(asset['ownership_path']);assert sha(owners_blob)==asset['ownership_sha256']
    if fit_stage:
        fit_asset=next(a for a in fit_manifest['assets'] if a['name']==row['name'])
        blob=(fit_stage/'models'/(row['name']+'.fbx')).read_bytes()
        owners_blob=(fit_stage/fit_asset['ownership_file']).read_bytes()
        assert sha(blob)==fit_asset['fbx_sha256'] and sha(owners_blob)==fit_asset['ownership_sha256']
    assert sha(blob)==row['source_sha256'] and sha(owners_blob)==row['source_ownership_sha256']
    owners=json.loads(owners_blob);source,_=faces(blob);actual={}
    for part in row['parts']:
        blob=(stage/'models'/(part['name']+'.fbx')).read_bytes();assert sha(blob)==part['sha256']
        actual[part['name']]=faces(blob)[0]
    checked=verify(row,actual,source,owners,pivot_reference);controls=[]
    if '--negative-controls' in sys.argv and not reports:
        for fault in ('ownership','missing surface','position','normal','primary UV','contact UV'):
            rr=copy.deepcopy(row);aa=copy.deepcopy(actual);p=rr['parts'][1];f=aa[p['name']][0]
            if fault=='ownership':p['source_faces'][0]=rr['parts'][0]['source_faces'][0]
            elif fault=='missing surface':aa[p['name']].pop()
            elif fault=='position':f[0]['p']=[f[0]['p'][0]+.01,*f[0]['p'][1:]]
            elif fault=='normal':f[0]['n']=[f[0]['n'][0]+.01,*f[0]['n'][1:]]
            elif fault=='primary UV':f[0]['uv'][0]=[f[0]['uv'][0][0]+.01,f[0]['uv'][0][1]]
            else:f[0]['uv'][1]=[f[0]['uv'][1][0]+.01,f[0]['uv'][1][1]]
            try:verify(rr,aa,source,owners,pivot_reference)
            except AssertionError:controls.append(fault)
            else:raise AssertionError('Accepted corrupt '+fault)
    reports.append(dict(name=row['name'],source_sha256=row['source_sha256'],negative_controls=controls,**checked))
report=dict(source_commit=COMMIT,scope='exact complete closed assembly and original hinge ownership; actual native import/runtime separate',assets=reports)
(stage/'assembly-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
