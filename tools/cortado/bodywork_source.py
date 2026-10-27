"""Pinned custom Cortado inputs from before the native bodywork revision."""
from pathlib import Path
import hashlib,json
DIRECTORY=Path(__file__).with_name('sources-before-bodywork')
MANIFEST_SHA='d1d0aef161efddb10f9f90df4b597f58a6e8316c3414a9bbbf19729f0e2669d4'
def source_file(relative):
    manifest=DIRECTORY/'manifest.json'
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha(manifest)==MANIFEST_SHA, 'Pre-bodywork source inventory changed'
    record=json.loads(manifest.read_text());assert record['baseline_commit']=='3cb9d8e'
    path=DIRECTORY/relative
    assert relative in record['files'] and sha(path)==record['files'][relative], 'Pre-bodywork source changed'
    return path
