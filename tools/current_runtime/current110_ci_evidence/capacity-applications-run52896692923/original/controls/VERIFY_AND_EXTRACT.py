#!/usr/bin/env python3
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import time
import zipfile

ARCHIVE = Path('/tmp/heptatorch-precision-capacity-sgd-failure-v1/complete.zip')
OUTPUT = Path('/dev/shm/heptatorch-precision-capacity-sgd-failure-v1')
ZIP_BYTES = 72220107
ZIP_SHA256 = '1b27e4d18c83f7c7ae4b62759bf7b0d1d6397619575bad081ecdd61192658236'

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    assert path.read_bytes() == raw

def main():
    started = time.monotonic()
    assert ARCHIVE.is_file() and not ARCHIVE.is_symlink()
    assert ARCHIVE.stat().st_size == ZIP_BYTES
    h = hashlib.sha256()
    with ARCHIVE.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    assert h.hexdigest() == ZIP_SHA256
    OUTPUT.mkdir(mode=0o700, parents=True, exist_ok=False)
    rows = []
    extracted = []
    names = set()
    with zipfile.ZipFile(ARCHIVE) as z:
        infos = z.infolist()
        assert len(infos) == 11283
        assert sum(i.file_size for i in infos) == 508864074
        for i in infos:
            p = PurePosixPath(i.filename)
            assert not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename
            assert str(p) == i.filename and i.filename not in names
            names.add(i.filename)
            assert not i.is_dir() and not stat.S_ISLNK(i.external_attr >> 16)
            digest = hashlib.sha256()
            n = 0
            keep = (
                (i.filename.startswith('capacity-sgd-lifecycle/') and '/candidate110/' not in i.filename)
                or i.filename.startswith('service-launch-records/capacity-sgd-lifecycle.')
                or i.filename.startswith('_capacity-collection/')
                or i.filename in {
                    'capacity-api112/REPORT.json', 'capacity-copy112/REPORT.json',
                    'capacity-fixed208/REPORT.json', 'capacity-api112/result/REPORT.json',
                    'capacity-copy112/result/REPORT.json', 'capacity-fixed208/result/REPORT.json',
                    'capacity-application-controls.json', 'capacity-application-controls.log',
                    'capacity-readback/result/REPORT.json', 'capacity-machine/result/REPORT.json',
                    'capacity-native/result/REPORT.json'
                }
            )
            # Keep the genuine small results; the entire ZIP remains the source of every other member.
            keep = keep and i.file_size <= 4 * 1024 * 1024
            chunks = [] if keep else None
            with z.open(i, 'r') as f:
                while True:
                    chunk = f.read(1024 * 1024)
                    if not chunk:
                        break
                    digest.update(chunk)
                    n += len(chunk)
                    assert n <= i.file_size
                    if chunks is not None:
                        chunks.append(chunk)
            assert n == i.file_size
            row = {'name': i.filename, 'bytes': n, 'sha256': digest.hexdigest(),
                   'zip_crc32': f'{i.CRC:08x}', 'compressed_bytes': i.compress_size}
            rows.append(row)
            if keep:
                raw = b''.join(chunks)
                put(OUTPUT / 'actual' / p, raw)
                extracted.append(row)
    manifest = {'schema': 'r56.capacity-applications-failure.complete-zip-readback.v1',
                'artifact_id': 18302591121, 'run_id': 52896692923, 'job_id': 163761457244,
                'zip': {'path': str(ARCHIVE), 'bytes': ZIP_BYTES, 'sha256': ZIP_SHA256},
                'member_count': len(rows), 'member_bytes': sum(r['bytes'] for r in rows),
                'all_members_fully_crc_and_sha256_read': True, 'members': rows,
                'original_selected_members': extracted, 'native_started': False,
                'elapsed_seconds': time.monotonic() - started}
    put(OUTPUT / 'COMPLETE_ZIP_READBACK.json', enc(manifest))
    print(json.dumps({'status': 'PASS_COMPLETE_ZIP_CUSTODY', 'members': len(rows),
                      'member_bytes': manifest['member_bytes'], 'selected': len(extracted),
                      'selected_bytes': sum(r['bytes'] for r in extracted),
                      'output': str(OUTPUT), 'elapsed_seconds': manifest['elapsed_seconds']}))

if __name__ == '__main__':
    main()
