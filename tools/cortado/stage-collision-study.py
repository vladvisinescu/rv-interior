"""Stage a rejected-for-gameplay static blade study, never install it.

Usage: python3 THIS FRESH_DIRECTORY
Two original rotated box proxies accompany the unchanged chassis. They are a
diagnostic candidate for researching static/removable-part behaviour, not an
accepted contact envelope. KI5 is a read-only pattern reference.
"""
from pathlib import Path
import json,sys
import review_contract as rc

out=Path(sys.argv[1]).resolve();assert not out.exists();out.mkdir(parents=True)
boxes='''        /* Development-only static contact study; never canonical. */
        physics box
        {
            offset = -0.65 0.36 3.27,
            extents = 1.38 0.80 0.18,
            rotate = 0 -15 0,
        }
        physics box
        {
            offset = 0.65 0.36 3.27,
            extents = 1.38 0.80 0.18,
            rotate = 0 15 0,
        }
'''
files={}
for edition in ('Nightcap','Sunbrew','CriticalBrew'):
    name='Cortado65'+edition+'.txt';source=rc.MOD_ROOT/'common/media/scripts/vehicles'/name
    text=source.read_text();at=text.rfind('    }\n}')
    assert at>0 and 'physics box' not in text
    target=out/name;target.write_text(text[:at]+boxes+text[at:]);files[name]=rc.sha(target)
(out/'manifest.json').write_text(json.dumps(files,indent=2)+'\n')
print('Staged three static-box studies; no canonical/runtime changes')
