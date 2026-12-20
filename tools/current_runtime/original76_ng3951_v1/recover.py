#!/usr/bin/env python3
"""Restore the sealed original76 execution and verify its recorded evidence.

All restored files have new physical identities. This command starts no native
image, compiler, or Torch process and grants no new numerical qualification.
"""
import argparse
import base64
import gc
import hashlib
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
LIVE_OUTPUT = None
EVIDENCE_OUTPUT = None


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


def save_file(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)
    need(read(path) == raw and stat.S_IMODE(path.lstat().st_mode) == mode,
         'whole restored bytes and mode')


def save(path, raw, mode=0o644):
    save_file(path, raw, mode)
    if EVIDENCE_OUTPUT is not None and path.is_relative_to(LIVE_OUTPUT):
        name = path.relative_to(LIVE_OUTPUT).as_posix()
        if name.split('/')[0] not in ('originals', 'temporary-cas'):
            encoded = lzma.compress(raw, format=lzma.FORMAT_XZ,
                                    check=lzma.CHECK_CRC64, preset=1)
            copy = EVIDENCE_OUTPUT / (name + '.xz')
            save_file(copy, encoded)
            need(decode_xz(read(copy)) == raw, 'complete durable metadata mirror')
            row = dict(path=name, mode=mode, original=pin(raw), compressed=pin(encoded),
                       recorded_output_physical=identity(path.lstat()),
                       mirror_physical=identity(copy.lstat()))
            with (EVIDENCE_OUTPUT / 'journal.jsonl').open('ab') as journal:
                journal.write((json.dumps(row, sort_keys=True) + '\n').encode())
                journal.flush()
                os.fsync(journal.fileno())


def decode_xz(raw):
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    result = decoder.decompress(raw)
    need(decoder.eof and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64,
         'complete single CRC64 XZ stream')
    return result


def file_pin(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'ordinary streamed file')
    digest = hashlib.sha256()
    size = 0
    with path.open('rb') as f:
        while True:
            block = f.read(65536)
            if not block:
                break
            size += len(block)
            digest.update(block)
    need(identity(before) == identity(path.lstat()), 'stable entire streamed file')
    return dict(bytes=size, sha256=digest.hexdigest())


def reconstruct_original(transport_path, original_path):
    """Check every raw tar byte while recreating the original XZ, without a raw tar copy."""
    before = identity(transport_path.lstat())
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    compressor = lzma.LZMACompressor(format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=1)
    digest = hashlib.sha256()
    size = 0
    with transport_path.open('rb') as source, original_path.open('xb') as destination:
        while True:
            encoded = source.read(65536)
            if not encoded:
                break
            need(not decoder.eof, 'no data following the one original XZ stream')
            while True:
                block = decoder.decompress(encoded, max_length=1048576)
                encoded = b''
                size += len(block)
                need(size <= RAW_TAR['bytes'], 'bounded complete raw tar length')
                digest.update(block)
                destination.write(compressor.compress(block))
                if decoder.eof or decoder.needs_input:
                    break
            need(not decoder.unused_data, 'no concatenated or trailing XZ bytes')
        need(decoder.eof and decoder.check == lzma.CHECK_CRC64,
             'complete single CRC64 transport stream')
        need(dict(bytes=size, sha256=digest.hexdigest()) == RAW_TAR,
             'whole raw tar including every padding byte')
        destination.write(compressor.flush())
        destination.flush()
        os.fsync(destination.fileno())
    original_path.chmod(0o644)
    need(identity(transport_path.lstat()) == before, 'stable complete transport during decoding')
    need(file_pin(original_path) == ORIGINAL, 'byte-exact reconstruction of original archive')


def audit(event, args):
    if event.startswith(('subprocess.', 'os.exec', 'os.spawn', 'os.fork', 'os.posix_spawn')) or event == 'os.system':
        raise RuntimeError('stored evidence reader forbids process execution')
    if event == 'import' and (args[0] == 'torch' or args[0].startswith('torch.')):
        raise RuntimeError('stored evidence reader forbids Torch import')


def recover(index_path, output, evidence_output=None):
    global LIVE_OUTPUT, EVIDENCE_OUTPUT
    started = time.monotonic()
    index_raw = read(index_path)
    index = json.loads(index_raw)
    need(index['schema'] == 'heptatorch.original76.NG3951.complete-transport.v1', 'index schema')
    need(index['transport'] == TRANSPORT and index['original_archive'] == ORIGINAL
         and index['raw_tar'] == RAW_TAR and index['manifest'] == MANIFEST,
         'fixed entire historical archive identities')
    need(not output.exists() and output.resolve() == output, 'fresh canonical output')
    if evidence_output is not None:
        need(not evidence_output.exists() and evidence_output.resolve() == evidence_output
             and not evidence_output.is_relative_to(output) and not output.is_relative_to(evidence_output),
             'separate fresh canonical durable evidence directory')
    output.mkdir(parents=True)
    if evidence_output is not None:
        evidence_output.mkdir(parents=True)
    LIVE_OUTPUT, EVIDENCE_OUTPUT = output, evidence_output
    save(output / 'source/transport-index.json', index_raw)
    save(output / 'source/recover.executed.py', read(Path(__file__).resolve(), index['restorer']))
    evidence = {}
    for item in index['evidence']:
        name = str(relative(item['path']))
        need(name not in evidence, 'unique evidence file')
        evidence[name] = read(index_path.parent / name, item)
        save(output / 'publication-inputs' / name, evidence[name])
    offset = 0
    need(len(index['parts']) == 243, 'complete transport part count')
    transport_path = output / 'transport.tar.xz'
    with transport_path.open('xb') as transport:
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
            need(hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()
                 == item['git_blob'], 'whole encoded transport Git blob identity')
            transport.write(decoded)
            offset += len(decoded)
        transport.flush()
        os.fsync(transport.fileno())
    transport_path.chmod(0o644)
    need(file_pin(transport_path) == TRANSPORT, 'whole transport XZ')
    reconstruct_original(transport_path, output / 'complete-originals.tar.xz')
    print(json.dumps(dict(phase='entire_raw_tar_and_original_archive_verified',
                         raw_tar=RAW_TAR, original_archive=ORIGINAL)), flush=True)
    logical = {}
    originals = {}
    names = set()
    transport_before = identity(transport_path.lstat())
    with lzma.LZMAFile(transport_path, 'rb') as stream, tarfile.open(fileobj=stream, mode='r|') as tar:
        manifest = None
        for member in tar:
            need(member.name not in names and member.isfile() and member.mode == 0o644
                 and member.uid == 0 and member.gid == 0, 'ordinary unique archive members')
            names.add(member.name)
            raw = tar.extractfile(member).read()
            need(len(raw) == member.size, 'whole archive member')
            if manifest is None:
                need(member.name == 'manifest.json' and pin(raw) == MANIFEST,
                     'entire original first manifest')
                manifest_raw = raw
                manifest = json.loads(manifest_raw)
                rows = manifest['files']
                need(manifest['schema'] == 'heptatorch.original76.NG3951.complete-originals.v1'
                     and len(rows) == manifest['logical_files'] == 5048
                     and sum(r['bytes'] for r in rows) == manifest['logical_bytes'] == 553256661,
                     'complete logical original population')
                cas = {}
                for row in rows:
                    name = str(relative(row['path']))
                    old = row['original_path']
                    need(name not in logical and old not in originals and PurePosixPath(old).is_absolute(),
                         'unique full original paths')
                    need(isinstance(row['mode'], int) and 0 <= row['mode'] <= 0o777,
                         'ordinary original mode')
                    logical[name] = row
                    originals[old] = row
                    cas.setdefault(row['sha256'], []).append(row)
                need(len(cas) == manifest['unique_blobs'] == 4013, 'entire distinct original CAS')
                need(sum(group[0]['bytes'] for group in cas.values()) == 188152018,
                     'entire unique content byte population')
                save(output / 'manifest.json', manifest_raw)
                continue
            need(member.name.startswith('blobs/') and member.name[6:] in cas,
                 'closed original CAS archive member')
            digest = member.name[6:]
            actual_pin = pin(raw)
            for row in cas[digest]:
                need(actual_pin == {k: row[k] for k in ('bytes', 'sha256')}, 'whole original CAS bytes')
            save(output / 'temporary-cas' / digest, raw)
        need(manifest is not None and set(names) == {'manifest.json'} | {'blobs/' + d for d in cas},
             'closed full original CAS member population')
    need(identity(transport_path.lstat()) == transport_before, 'stable original archive during restoration')
    need({p.name for p in (output / 'temporary-cas').iterdir()} == set(cas),
         'entire temporary CAS materialized exactly once')
    del raw, tar, stream
    gc.collect()
    print(json.dumps(dict(phase='all_unique_content_objects_restored_and_read_back',
                         unique_blobs=4013, unique_bytes=188152018)), flush=True)
    def get(name):
        row = logical[name]
        return read(output / 'temporary-cas' / row['sha256'], row)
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
    print(json.dumps(dict(phase='all_recorded_original76_evidence_verified',
                         verification=pin(proof_raw))), flush=True)
    del module, evidence
    gc.collect()
    restored = {}
    for digest, group in cas.items():
        cas_path = output / 'temporary-cas' / digest
        raw = read(cas_path, group[0])
        for row in group:
            name = row['path']
            destination = output / 'originals' / name
            save(destination, raw, row['mode'])
            fresh = identity(destination.lstat())
            need(fresh != row['physical'], 'new restoration physical identity')
            restored[name] = dict(path=name, original_path=row['original_path'],
                bytes=row['bytes'], sha256=row['sha256'], mode=row['mode'],
                old_physical=row['physical'], new_physical=fresh)
        cas_path.unlink()
    need(set(restored) == set(logical), 'all logical originals restored exactly once')
    need(not list((output / 'temporary-cas').iterdir()), 'every temporary CAS object retired after whole readback')
    (output / 'temporary-cas').rmdir()
    ledger = [restored[row['path']] for row in rows]
    del raw, restored
    ledger_raw = enc(ledger)
    save(output / 'physical-ledger.json', ledger_raw)
    print(json.dumps(dict(phase='all_logical_originals_restored_and_read_back',
                         logical_files=5048, logical_bytes=553256661, unique_blobs=4013)), flush=True)
    report = dict(schema='heptatorch.original76.NG3951.complete-recovery.v1',
        status='PASS_COMPLETE_ORIGINAL76_RECOVERY_AND_RECORDED_TRANSPORT_REPLAY',
        transport=TRANSPORT, original_archive=ORIGINAL, raw_tar=RAW_TAR, manifest=MANIFEST,
        logical_files=5048, logical_bytes=553256661, unique_blobs=4013,
        raw_tar_materialized=False, unique_CAS_verified_before_logical_expansion=True,
        temporary_CAS_retired_after_complete_logical_readback=True,
        streamed_raw_tar_max_chunk_bytes=1048576,
        durable_evidence_directory=None if evidence_output is None else str(evidence_output),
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
    parser.add_argument('--evidence-output', type=Path,
                        help='optional separate fresh directory for compressed metadata and a durable journal')
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated nonoptimized -I -S -B reader')
    sys.addaudithook(audit)
    output = args.output.absolute()
    try:
        recover(args.index.resolve(strict=True), output,
                None if args.evidence_output is None else args.evidence_output.absolute())
    except BaseException:
        if output.is_dir() and not (output / 'recovery-failure.json').exists():
            save(output / 'recovery-failure.json', enc(dict(status='FAIL_COMPLETE_RECOVERY',
                 error=traceback.format_exc(), original76_qualification=False)))
        raise


if __name__ == '__main__':
    main()
