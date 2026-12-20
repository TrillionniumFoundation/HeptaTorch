#!/usr/bin/env python3
"""Restore the sealed original76 execution and verify its recorded evidence.

All restored files have new physical identities. This command starts no native
image, compiler, or Torch process and grants no new numerical qualification.
"""
import argparse
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import time
import traceback
import types

TRANSPORT = dict(bytes=11658084, sha256='c3a962002cd0c7daf519d93779d39a91f1913255265173555e3981071e36c7b6')
ORIGINAL = dict(bytes=20153128, sha256='16b9164bc1d8648d2c0cb3d697fdf155ad00f99f3cfeb5cb8f34ccbeadd79c05')
RAW_TAR = dict(bytes=194129920, sha256='a44f2fc3f83ed5c36f0a7430f4a772040175c7af58c7ed8de7bbd0a2ba9f2de9')
MANIFEST = dict(bytes=2927466, sha256='8aa58779f90c95de8be9fa240aec049a357ffe7b6169d5c14bec8714299d8a4a')


def need(value, message):
    if not value:
        raise ValueError('original76 complete recovery: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def identity(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def relative(name):
    need(isinstance(name, str) and name, 'nonempty relative path')
    p = PurePosixPath(name)
    need(not p.is_absolute() and '..' not in p.parts and p.as_posix() == name,
         'closed relative path')
    return p


def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, 'canonical file')
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'regular single-link file')
    raw = path.read_bytes()
    need(identity(before) == identity(path.lstat()), 'stable full read')
    if expected is not None:
        need(pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}, 'complete input pin')
    return raw


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)
    need(read(path) == raw and stat.S_IMODE(path.lstat().st_mode) == mode,
         'whole restored bytes and mode')


def decode_xz(raw):
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    result = decoder.decompress(raw)
    need(decoder.eof and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64,
         'complete single CRC64 XZ stream')
    return result


def audit(event, args):
    if event.startswith(('subprocess.', 'os.exec', 'os.spawn', 'os.fork', 'os.posix_spawn')) or event == 'os.system':
        raise RuntimeError('stored evidence reader forbids process execution')
    if event == 'import' and (args[0] == 'torch' or args[0].startswith('torch.')):
        raise RuntimeError('stored evidence reader forbids Torch import')


def recover(index_path, output):
    started = time.monotonic()
    index_raw = read(index_path)
    index = json.loads(index_raw)
    need(index['schema'] == 'heptatorch.original76.NG3951.complete-transport.v1', 'index schema')
    need(index['transport'] == TRANSPORT and index['original_archive'] == ORIGINAL
         and index['raw_tar'] == RAW_TAR and index['manifest'] == MANIFEST,
         'fixed entire historical archive identities')
    need(not output.exists() and output.resolve() == output, 'fresh canonical output')
    output.mkdir(parents=True)
    save(output / 'source/transport-index.json', index_raw)
    save(output / 'source/recover.executed.py', read(Path(__file__).resolve(), index['restorer']))
    evidence = {}
    for item in index['evidence']:
        name = str(relative(item['path']))
        need(name not in evidence, 'unique evidence file')
        evidence[name] = read(index_path.parent / name, item)
        save(output / 'publication-inputs' / name, evidence[name])
    pieces = []
    offset = 0
    need(len(index['parts']) == 243, 'complete transport part count')
    for number, item in enumerate(index['parts']):
        name = str(relative(item['path']))
        need(name == 'transport/part-%04d.b64' % number and item['offset'] == offset,
             'exact contiguous transport order')
        raw = read(index_path.parent / name, item)
        need(raw.endswith(b'\n') and raw.count(b'\n') == 1, 'whole base64 text part')
        decoded = base64.b64decode(raw[:-1], validate=True)
        need(base64.b64encode(decoded) + b'\n' == raw
             and len(decoded) == item['raw_bytes']
             and hashlib.sha256(decoded).hexdigest() == item['raw_sha256'], 'whole decoded part')
        pieces.append(decoded)
        offset += len(decoded)
    transport = b''.join(pieces)
    need(pin(transport) == TRANSPORT, 'whole transport XZ')
    save(output / 'transport.tar.xz', transport)
    raw_tar = decode_xz(transport)
    need(pin(raw_tar) == RAW_TAR, 'whole raw tar including padding')
    original = lzma.compress(raw_tar, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=1)
    need(pin(original) == ORIGINAL, 'byte-exact reconstruction of original archive')
    save(output / 'complete-originals.tar.xz', original)
    del original, transport, pieces
    with tarfile.open(fileobj=io.BytesIO(raw_tar), mode='r:') as tar:
        members = tar.getmembers()
        names = [m.name for m in members]
        need(len(names) == len(set(names)) and all(m.isfile() and m.mode == 0o644
             and m.uid == 0 and m.gid == 0 for m in members), 'ordinary unique archive members')
        manifest_raw = tar.extractfile('manifest.json').read()
        need(pin(manifest_raw) == MANIFEST, 'entire original manifest')
        manifest = json.loads(manifest_raw)
        rows = manifest['files']
        need(manifest['schema'] == 'heptatorch.original76.NG3951.complete-originals.v1'
             and len(rows) == manifest['logical_files'] == 5048
             and sum(r['bytes'] for r in rows) == manifest['logical_bytes'] == 553256661,
             'complete logical original population')
        cas = {r['sha256'] for r in rows}
        need(len(cas) == manifest['unique_blobs'] == 4013
             and set(names) == {'manifest.json'} | {'blobs/' + d for d in cas}, 'closed full CAS')
        blobs = {digest: tar.extractfile('blobs/' + digest).read() for digest in cas}
    del raw_tar
    save(output / 'manifest.json', manifest_raw)
    ledger = []
    logical = {}
    originals = {}
    for row in rows:
        name = str(relative(row['path']))
        old = row['original_path']
        need(name not in logical and old not in originals and PurePosixPath(old).is_absolute(),
             'unique full original paths')
        raw = blobs[row['sha256']]
        need(pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}, 'whole original CAS bytes')
        need(isinstance(row['mode'], int) and 0 <= row['mode'] <= 0o777, 'ordinary original mode')
        destination = output / 'originals' / name
        save(destination, raw, row['mode'])
        fresh = identity(destination.lstat())
        need(fresh != row['physical'], 'new restoration physical identity')
        ledger.append(dict(path=name, original_path=old, bytes=row['bytes'], sha256=row['sha256'],
                           mode=row['mode'], old_physical=row['physical'], new_physical=fresh))
        logical[name] = row
        originals[old] = row
    del blobs
    ledger_raw = enc(ledger)
    save(output / 'physical-ledger.json', ledger_raw)
    def get(name):
        row = logical[name]
        return read(output / 'originals' / str(relative(name)), row)
    def get_original(name):
        return get(originals[name]['path'])
    verifier_path = index_path.parent / str(relative(index['verifier']['path']))
    verifier_raw = read(verifier_path, index['verifier'])
    save(output / 'source/verify.executed.py', verifier_raw)
    module = types.ModuleType('complete_original76_stored_evidence')
    module.__file__ = str(verifier_path)
    module.__dict__.update(need=need, pin=pin, enc=enc, save=save, decode_xz=decode_xz)
    exec(compile(verifier_raw, str(verifier_path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    proof = module.verify(get, get_original, logical, evidence, output)
    proof_raw = enc(proof)
    save(output / 'verification.json', proof_raw)
    report = dict(schema='heptatorch.original76.NG3951.complete-recovery.v1',
        status='PASS_COMPLETE_ORIGINAL76_RECOVERY_AND_RECORDED_TRANSPORT_REPLAY',
        transport=TRANSPORT, original_archive=ORIGINAL, raw_tar=RAW_TAR, manifest=MANIFEST,
        logical_files=5048, logical_bytes=553256661, unique_blobs=4013,
        physical_ledger=pin(ledger_raw), verification=pin(proof_raw),
        all_original_bytes_and_modes_restored=True, all_restored_physical_identities_new=True,
        original76_historical_execution_verified=True, restored_image_numerical_qualification=False,
        native_executed_by_recovery=False, Torch_executed=False, source33_complete=False,
        whole_original35_qualified=False, default_runtime_promoted=False, full_rewrite_complete=False,
        source_index=pin(index_raw), python_version=sys.version, elapsed_seconds=time.monotonic() - started)
    save(output / 'report.json', enc(report))
    print(json.dumps(report, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated nonoptimized -I -S -B reader')
    sys.addaudithook(audit)
    output = args.output.absolute()
    try:
        recover(args.index.resolve(strict=True), output)
    except BaseException:
        if output.is_dir() and not (output / 'recovery-failure.json').exists():
            save(output / 'recovery-failure.json', enc(dict(status='FAIL_COMPLETE_RECOVERY',
                 error=traceback.format_exc(), original76_qualification=False)))
        raise


if __name__ == '__main__':
    main()
