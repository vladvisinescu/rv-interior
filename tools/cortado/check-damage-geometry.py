"""Check six families' source-space corners against glass selector boundaries.

Usage: python3 tools/cortado/check-damage-geometry.py FRESH_REPORT_DIRECTORY
This raw FBX check does not establish B42 imported vertex space. Use
check-native-glazing.py for actual flags and the native-space GPU point fixture.
"""
from pathlib import Path
import json,sys
import review_contract as rc

out=Path(sys.argv[1]).resolve();assert not out.exists();out.mkdir(parents=True)
expected={'Split windshield -1 glass':10,'Split windshield 1 glass':10,
    'Rear door divided glass glass':14,'Driver cab door glass':2,'Passenger cab door glass':9,
    'Driver living window glass':6,'Passenger living window glass':13}
def selector(p):
    x,y,z=p
    if abs(x)<10.5:return 10 if z<0 else 14
    if z<-12:return 2 if x<0 else 9
    return 6 if x<0 else 13

samples=[];reports=[]
for edition in rc.EDITIONS:
    ref=rc.reference()['editions'][edition];coverage={};count=0
    for model,contract in ref['models'].items():
        path=rc.MOD_ROOT/'common/media/models_X/vehicles'/(model+'.fbx')
        faces,_=rc.assembly()['geometry'](path)
        for owner in contract['owners']:
            name=owner['owner']
            if name not in expected:continue
            group=faces[owner['start']:owner['start']+owner['count']]
            assert all(selector(c['p'])==expected[name] for f in group for c in f), (edition,name,'Mixed or wrong selector')
            vertices=sorted({tuple(c['p']) for f in group for c in f});coverage[name]=len(vertices);count+=sum(map(len,group))
            for vertex in vertices:samples.append(str(path)+'\t'+'\t'.join(str(v) for v in vertex)+'\t'+str(expected[name]))
    assert set(coverage)==set(expected), (edition,'Missing real window geometry')
    reports.append(dict(edition=edition,owners=coverage,classified_corners=count))
# Moving the front glass across a boundary must be detected by this contract.
assert selector([1.9,12.2,-25])==10 and selector([12,12.2,-25])!=10
(out/'native-window-points.tsv').write_text('\n'.join(samples)+'\n')
(out/'geometry.json').write_text(json.dumps(dict(editions=reports,native_import_verified=False),indent=2)+'\n')
print('PASS 42 source-space glass owners across six FBX families;',sum(r['classified_corners'] for r in reports),'corners classified; B42 import is a separate check')
