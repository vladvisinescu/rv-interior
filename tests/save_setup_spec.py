"""Existing-save setup preserves character/world data and rejects unknown formats."""
import importlib.util
from pathlib import Path
import struct
import tempfile

spec = importlib.util.spec_from_file_location('save_setup', Path(__file__).parents[1] / 'scripts/prepare-existing-save.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


def header(maps, tail=b''):
    encoded = maps.encode('utf-16-be')
    return struct.pack('>ii', 249, len(encoded) // 2) + encoded + tail


maps = 'Other map;Rosewood, KY;Muldraugh, KY'
original = header(maps, b'\x00\x01future-fields')
updated = setup.prepare_header(original)
assert updated == header('vehicle_interior;' + maps, b'\x00\x01future-fields')
assert setup.prepare_header(updated) == updated
for invalid in [b'', struct.pack('>ii', 248, 1) + b'\x00a', header('Kingsmouth'),
                struct.pack('>ii', 249, -1), header(';Muldraugh, KY')]:
    try:
        setup.prepare_header(invalid)
    except (ValueError, UnicodeError):
        pass
    else:
        raise AssertionError('Unverified save format accepted')

with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    save = root / 'Sandbox/Disposable'
    save.mkdir(parents=True)
    (save / 'map_ver.bin').write_bytes(original)
    (save / 'players.db').write_bytes(b'character position, health and inventory')
    (save / 'mods.txt').write_bytes(b'preserve enabled mods')
    report = setup.prepare_save(save, root / 'Backups')
    assert report['verified_files'] == 3 and report['changed_files'] == ['map_ver.bin']
    assert (save / 'players.db').read_bytes() == b'character position, health and inventory'
    assert (save / 'mods.txt').read_bytes() == b'preserve enabled mods'
    assert (save / 'map_ver.bin').read_bytes() == updated
    assert Path(report['backup']).is_file()
    assert setup.prepare_save(save, root / 'Backups')['changed'] is False
print('existing-save backup, map setup and data preservation regressions passed')
