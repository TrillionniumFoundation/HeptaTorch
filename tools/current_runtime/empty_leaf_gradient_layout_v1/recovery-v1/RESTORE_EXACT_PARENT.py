#!/usr/bin/env python3
"""Restore the complete fixed CP156 package under a new physical identity."""
import hashlib
import json
from pathlib import Path
import resource
import signal
import time
import types
import zlib

ROOT = Path(__file__).resolve().parent
PRIOR = Path('/workspace/scratch/d5c0a953b5f8/owner-fusion-cp148-v1/local-preflight-v1/package')
ARCHIVE = Path('/workspace/scratch/d5c0a953b5f8/empty-zero-linux-cp151-v1/actual-zero-strides-v1/runtime.candidate.hepta.gz')


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def need(value, message):
    if not value:
        raise AssertionError(message)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))
    signal.alarm(120)
    start = time.monotonic()
    inputs = json.loads((ROOT / 'RECOVERY_INPUTS.json').read_bytes())
    rows = inputs['rows']
    need(len(rows) == 113 and len({r['path'] for r in rows}) == 113, 'whole113 unique logical roles')
    restored = ROOT / 'restored-git'
    packed = ARCHIVE.read_bytes()
    decoder = zlib.decompressobj(31)
    ee60 = decoder.decompress(packed) + decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail, 'single complete original gzip stream')
    need(pin(ee60) == {'bytes': 15674964, 'sha256': 'ee60db8a9d188540dea6ab39c65a09a91ea0697a37271a01a4fa092a84de95e2'}, 'exact original ee60 runtime')
    before = (restored / 'tb221_contiguous.before.hepta').read_bytes()
    after = (restored / 'tb221_contiguous.after.hepta').read_bytes()
    need(pin(before) == {'bytes': 1910, 'sha256': 'e525afebac519dea2ed5be95e78a39e96476c3d4642daf4d9297c2d7aa7aa69c'}, 'exact before function')
    need(pin(after) == {'bytes': 1910, 'sha256': '93990ca0dff524924a4a36096759e164b53a189b5cef4ef68e4f19a950cf5985'}, 'exact after function')
    need(ee60.count(before) == 1, 'one complete original function')
    candidate = ee60.replace(before, after, 1)
    need(candidate.replace(after, before, 1) == ee60, 'whole runtime inverse')
    need(pin(candidate) == {'bytes': 15674964, 'sha256': '6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd'}, 'exact CP156 runtime')
    destination = ROOT / 'parent-package'
    destination.mkdir(exist_ok=False)
    inventory = []
    for row in rows:
        name = row['path']
        relative = Path(name)
        need(not relative.is_absolute() and '..' not in relative.parts, 'relative logical path')
        wanted = {k: row[k] for k in ('bytes', 'sha256')}
        old = PRIOR / name
        raw = old.read_bytes() if old.is_file() else b''
        origin = 'whole-matched-surviving-local-original'
        if pin(raw) != wanted:
            if name.endswith('/runtime.hepta'):
                raw = candidate
                origin = 'exact-original-ee60-gzip-and-complete-function-inverse'
            else:
                raw = (restored / relative.name).read_bytes()
                origin = 'whole-fixed-Git-body'
        need(pin(raw) == wanted, 'whole pinned role ' + name)
        git_sha = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        need(git_sha == row['git_blob_sha'], 'exact Git identity ' + name)
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(raw)
        need(target.read_bytes() == raw, 'whole output readback ' + name)
        st = target.stat()
        inventory.append({'path': name, **pin(raw), 'git_blob_sha': git_sha, 'origin': origin,
                          'new_physical_version': [st.st_dev, st.st_ino, st.st_mode, st.st_nlink,
                                                   st.st_uid, st.st_gid, st.st_size,
                                                   st.st_mtime_ns, st.st_ctime_ns]})
    need({p.relative_to(destination).as_posix() for p in destination.rglob('*') if p.is_file()} == {r['path'] for r in rows}, 'exact physical113 membership')
    entry_raw = (restored / 'ORIGINAL_ENTRY.py').read_bytes()
    need(pin(entry_raw) == {'bytes': 11421, 'sha256': '20935db543c8eafe3a6e5825d6dc8bb23e00a9a919a8a8a2225f5d6af7c56320'}, 'fixed original complete entry')
    entry = types.ModuleType('_restored_exact_parent')
    entry.__file__ = str(restored / 'ORIGINAL_ENTRY.py')
    exec(compile(entry_raw, entry.__file__, 'exec', dont_inherit=True), entry.__dict__)
    state = entry.load(destination)
    check = entry.check(state)
    entry.recheck(state)
    report = {'schema': 'heptatorch.exact113.new-entity-restoration.v1',
              'status': 'PASS_EXACT113_AND_COMPLETE64_SOURCE',
              'original_binding': inputs['original_complete_binding'],
              'new_root': str(destination), 'old_physical_identity_inherited': False,
              'complete_inventory': inventory, 'source_check': check,
              'source_gzip_observed': pin(packed), 'runtime_parent': pin(ee60),
              'runtime_restored': pin(candidate), 'whole_runtime_inverse': True,
              'original_files_modified': False, 'model_execution': False, 'native_execution': False,
              'Core_grant': False, 'full_SOURCE_admission': None,
              'elapsed_seconds': time.monotonic() - start, 'program': pin(Path(__file__).read_bytes())}
    raw = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    (ROOT / 'EXACT113_RESTORATION_REPORT.json').write_bytes(raw)
    need((ROOT / 'EXACT113_RESTORATION_REPORT.json').read_bytes() == raw, 'whole restoration report')
    signal.alarm(0)
    print(json.dumps({'status': report['status'], 'files': len(inventory), 'report': pin(raw),
                      'elapsed_seconds': report['elapsed_seconds']}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
