#!/usr/bin/env python3
"""Copy and independently reread the complete, already terminal source-only proofs."""
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tarfile
import time

ROOT = Path('/tmp/HeptaTorch-joint3395-full35-actual-inputs-v1')
OUT = Path('/tmp/HeptaTorch-joint3395-full35-input-proof-custody-v1')
PINS = {
    'complete-source-inverse.json': (291889, '8da766fe41bf2cc1eb4167b3e908349a660a84a0ee98475d5beb3ae044f01fe5'),
    'complete-selected-functions.json': (348984, 'd51ed918ac4b9638f138642076b29a59d79a15376860c96ef17dd764957c991e'),
    'report.json': (351893, 'c3f03e1b1d0930fa1a8d59e8ed74250e005dc5113fb1548859de48e739e1dd47'),
}


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def identity(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size, st.st_mtime_ns, st.st_ctime_ns)


def read(path, expected):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         'original ordinary physical file')
    raw = path.read_bytes()
    need(identity(before) == identity(path.lstat()), 'original unchanged during complete read')
    need((len(raw), sha(raw)) == expected, 'whole original pin: ' + str(path))
    json.loads(raw)
    return raw, identity(before)


def memory_available():
    lines = [line.split() for line in Path('/proc/meminfo').read_text().splitlines()
             if line.startswith('MemAvailable:')]
    need(len(lines) == 1 and lines[0][2] == 'kB', 'actual memory units')
    return int(lines[0][1]) * 1024


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'use unoptimized Python -I -S -B')
    started = time.monotonic()
    need(memory_available() >= 1 << 30, 'new small custody profile memory start')
    fs = os.statvfs(OUT.parent)
    need(fs.f_bavail * fs.f_frsize >= 1 << 30, 'new small custody profile disk start')
    OUT.mkdir(exist_ok=False)
    def audit(event, args):
        need(event not in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty')
             and not event.startswith('socket.'), 'no child, native, compiler or network execution')
    sys.addaudithook(audit)
    original, identities = {}, {}
    for name, pin in PINS.items():
        original[name], identities[name] = read(ROOT / name, pin)
    manifest = dict(schema='heptatorch.full35.actual3395.input-proof-custody.v1',
        scope='complete original source-only proofs; no numerical qualification',
        original_root=str(ROOT), source_job_id='1a2873c5267-774e-4277',
        original_files={name: dict(bytes=pin[0], sha256=pin[1], physical_identity=identities[name])
                        for name, pin in PINS.items()})
    members = {'archive-manifest.json': encoded(manifest), **original}
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode='w', format=tarfile.PAX_FORMAT) as archive:
        for name, raw in sorted(members.items()):
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(raw), 0o644, 0
            archive.addfile(info, io.BytesIO(raw))
    tar_raw = output.getvalue()
    packed = gzip.compress(tar_raw, compresslevel=9, mtime=0)
    destination = OUT / 'complete-input-proofs.tar.gz'
    with destination.open('xb') as stream:
        stream.write(packed)
        stream.flush()
        os.fsync(stream.fileno())
    need(destination.read_bytes() == packed and gzip.decompress(packed) == tar_raw,
         'whole compressed file and complete expanded bytes independently reread')
    with tarfile.open(fileobj=io.BytesIO(gzip.decompress(destination.read_bytes())), mode='r:') as archive:
        entries = archive.getmembers()
        need(len(entries) == len(members) and {entry.name for entry in entries} == set(members),
             'exact complete archive census without duplicate names')
        for entry in entries:
            need(entry.isfile() and entry.mode == 0o644 and '/' not in entry.name,
                 'regular normalized archive member; no path traversal')
            need(archive.extractfile(entry).read() == members[entry.name], 'whole member bytes identical')
    for name, pin in PINS.items():
        raw, current = read(ROOT / name, pin)
        need(raw == original[name] and current == identities[name], 'all original inputs unchanged')
    result = dict(schema='heptatorch.full35.actual3395.input-proof-custody-result.v1',
        status='PASS_COMPLETE_SOURCE_PROOF_BYTES_ONLY', archive=str(destination),
        archive_bytes=len(packed), archive_sha256=sha(packed), tar_bytes=len(tar_raw), tar_sha256=sha(tar_raw),
        members=len(members), original_files=manifest['original_files'], all_originals_unchanged=True,
        all_members_independently_reread=True, numerical_qualification_transferred=False,
        native_executed=False, compiler_executed=False, Torch_executed=False,
        elapsed_seconds=time.monotonic()-started)
    report_raw = encoded(result)
    (OUT / 'report.json').write_bytes(report_raw)
    print(json.dumps(dict(status=result['status'], archive=result['archive'], archive_bytes=len(packed),
        archive_sha256=sha(packed), report_bytes=len(report_raw), report_sha256=sha(report_raw)), sort_keys=True))


if __name__ == '__main__':
    main()
