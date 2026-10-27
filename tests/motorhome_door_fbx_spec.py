"""A native position patch cannot rewrite UVs/normals/rig data or lose vertices."""
from pathlib import Path
import copy,sys

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools/motorhome'))
from door_fbx import rewrite_geometry
from door_geometry import nodes,walk

blob=(ROOT/'common/media/models_X/vehicles/NW_FinishedCompactIvoryBase.fbx').read_bytes()
original=nodes(blob);values=next(n for n in walk(original) if n[0]=='Vertices')[1][0]
positions=[list(values[i:i+3]) for i in range(0,len(values),3)]
positions[0][0]+=.005
patched=nodes(rewrite_geometry(blob,positions));expected=copy.deepcopy(original)
next(n for n in walk(expected) if n[0]=='Vertices')[1][0]=tuple(v for p in positions for v in p)
assert patched==expected,'A position-only patch changed unrelated decoded FBX data'
for fault in ('lost vertex','nonfinite position'):
    broken=copy.deepcopy(positions)
    if fault=='lost vertex':broken.pop()
    else:broken[0][0]=float('nan')
    try:rewrite_geometry(blob,broken)
    except AssertionError:pass
    else:raise AssertionError('Accepted '+fault)
print('Nomad rigid export writer preserves all unrelated FBX data and rejects weight-count/nonfinite corruption')
