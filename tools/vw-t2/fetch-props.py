"""Download the selected CC0 Poly Haven sources for the offline T2 review.

Python THIS OUTPUT. Uses official published file manifests and checks MD5.
These unmodified sources and texture maps stay under ignored .local/.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import sys
import urllib.request

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
models = ['medical_box', 'portable_generator', 'metal_jerrycan_green', 'small_lpg_tank']
textures = ['blue_metal_plate', 'rust_coarse_01', 'denim_fabric_06', 'rubber_tiles']
headers = {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://polyhaven.com/'}

def get(url):
    assert url.startswith(('https://api.polyhaven.com/', 'https://dl.polyhaven.org/'))
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        return r.read()

def download(name):
    root = out / name
    root.mkdir(exist_ok=True)
    raw = get('https://api.polyhaven.com/files/' + name)
    (root / 'official-files.json').write_bytes(raw)
    data = json.loads(raw)
    tasks = []
    if name in models:
        item = data['gltf']['2k']['gltf']
        tasks.append((item['url'].rsplit('/', 1)[-1], item))
        tasks += list(item.get('include', {}).items())
    else:
        for channel in ('Diffuse', 'Rough', 'nor_gl', 'Displacement'):
            item = data[channel]['2k']['jpg']
            tasks.append((item['url'].rsplit('/', 1)[-1], item))
    files = []
    for relative, record in tasks:
        target = root / relative
        assert target.resolve().is_relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = target.read_bytes() if target.exists() else get(record['url'])
        assert hashlib.md5(payload).hexdigest() == record['md5'], relative
        target.write_bytes(payload)
        files.append(dict(path=str(target.relative_to(out)), url=record['url'],
                          bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest()))
    print('ACQUIRED', name, len(files), 'verified files', flush=True)
    return dict(name=name, source_url='https://polyhaven.com/a/' + name,
                license_url='https://polyhaven.com/license', license='CC0', resolution='2k', files=files)

with ThreadPoolExecutor(max_workers=4) as pool:
    records = list(pool.map(download, models + textures))
(out / 'manifest.json').write_text(json.dumps(dict(scope='Offline Blender source assets only', assets=records), indent=2) + '\n')
