#!/usr/bin/env python3
"""Offline, backup-first B42.21 map setup. Does not enable mods or launch the game."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import struct
import tarfile
import tempfile


def prepare_header(data):
    if len(data) < 8:
        raise ValueError('Truncated map_ver.bin')
    version, units = struct.unpack('>ii', data[:8])
    if version != 249:
        raise ValueError(f'Only the verified B42.21 world version 249 is supported, found {version}')
    end = 8 + units * 2
    if units < 1 or end > len(data):
        raise ValueError('Invalid saved map-name length')
    maps = data[8:end].decode('utf-16-be')
    folders = maps.split(';')
    if 'Muldraugh, KY' not in folders or any(not folder for folder in folders):
        raise ValueError('Expected a standard Knox County map chain; custom/challenge worlds need separate review')
    if folders.count('vehicle_interior') > 1:
        raise ValueError('Duplicate interior map entries need separate review')
    if 'vehicle_interior' in folders:
        return data
    encoded = ('vehicle_interior;' + maps).encode('utf-16-be')
    return struct.pack('>ii', version, len(encoded) // 2) + encoded + data[end:]


def file_hashes(save):
    result = {}
    for path in save.rglob('*'):
        if path.is_symlink():
            raise ValueError('Save symlinks are not supported')
        if path.is_file():
            result[path.relative_to(save).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def prepare_save(save, backups):
    save = Path(save).resolve(strict=True)
    header = save / 'map_ver.bin'
    before = header.read_bytes()
    after = prepare_header(before)
    if before == after:
        return {'changed': False, 'save': str(save)}
    backups = Path(backups).resolve()
    if backups == save or save in backups.parents:
        raise ValueError('Backups must be outside the save')
    backups.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    run = Path(tempfile.mkdtemp(prefix=stamp + '-map-setup-', dir=backups))
    hashes = file_hashes(save)
    archive = run / (save.name + '.tar.gz')
    with tarfile.open(archive, 'w:gz') as stream:
        stream.add(save, arcname=save.name)
    with tarfile.open(archive, 'r:gz') as stream:
        archived = {str(Path(m.name).relative_to(save.name)):
                    hashlib.sha256(stream.extractfile(m).read()).hexdigest()
                    for m in stream.getmembers() if m.isfile()}
    if archived != hashes or file_hashes(save) != hashes:
        raise RuntimeError('Save changed during backup or archive verification failed; no map setup applied')
    # Atomic replacement. Refuse a game write between backup verification and replacement.
    fd, temporary = tempfile.mkstemp(prefix='.map_ver.rv-', dir=save)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(after)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, header.stat().st_mode & 0o777)
        if header.read_bytes() != before:
            raise RuntimeError('Map metadata changed during setup; leave the game closed')
        os.replace(temporary, header)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    expected = dict(hashes)
    expected['map_ver.bin'] = hashlib.sha256(after).hexdigest()
    if file_hashes(save) != expected:
        raise RuntimeError(f'Unexpected save change after setup; verified recovery archive: {archive}')
    report = {'changed': True, 'save': str(save), 'backup': str(archive),
              'backup_sha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
              'verified_files': len(hashes), 'changed_files': ['map_ver.bin']}
    (run / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path, required=True)
    parser.add_argument('--backups', type=Path, required=True)
    parser.add_argument('--game-closed', action='store_true', required=True,
                        help='Confirm the game is closed before modifying saved map metadata')
    args = parser.parse_args()
    print(json.dumps(prepare_save(args.save, args.backups), indent=2))
