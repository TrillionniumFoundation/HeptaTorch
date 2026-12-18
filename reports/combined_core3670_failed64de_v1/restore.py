#!/usr/bin/env python3
"""Restore and verify every byte of the completed failed64de build; execute no archived product."""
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

TRANSPORT = {'bytes': 47240, 'sha256': '8241d2b97a72d0866ebc20879606259d7446bbb1fb9578064bb9f27acfd69be4'}
SOURCE = {'bytes': 11813908, 'sha256': 'a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5'}
NATIVE_REPORT = {'bytes': 42716, 'sha256': '709f747582f285bc0ff0ef49edf07515edf119cc132e42a5a6dd308445062580'}
ORIGINAL_ROOT = '/tmp/HeptaTorch-combined-core3670-native-H-v1/'
JOB = '1a28ad92643-774e-64de'
DIGEST = '3633044c828ef9d546e834ac74dec8e03d32a124fc4bae7feb2b669e26a1a742'


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, 'unique JSON key')
        value[key] = item
    return value


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         'ordinary complete input: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in
         ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'stable complete input: ' + str(path))
    return raw


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as handle:
        handle.write(raw)
    path.chmod(mode)
    need(read(path) == raw and stat.S_IMODE(path.stat().st_mode) == mode,
         'whole restored bytes and mode: ' + str(path))


def js(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'invoke Python -I -S -B')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    archive = args.archive.resolve()
    output = args.output.resolve()
    inputs = {}
    transport_raw = read(archive / 'transport.json')
    need(pin(transport_raw) == TRANSPORT, 'complete frozen transport')
    inputs[archive / 'transport.json'] = TRANSPORT
    transport = json.loads(transport_raw, object_pairs_hook=unique)
    need(transport['status'] == 'PASS_COMPLETE_FAILED_BUILD_ARCHIVE_ONLY' and
         transport['source'] == SOURCE and transport['job_id'] == JOB and
         transport['file_count'] == 231 and transport['original_bytes'] == 95755911 and
         transport['original_failure_status_retained'] == 'FAIL' and
         transport['complete_inputs_unchanged'] and
         all(transport[k] is False for k in ('runtime_executed', 'torch_executed',
             'compiler_or_linker_executed', 'numerical_qualification_granted')),
         'full original failure archive scope')
    need(len(transport['parts']) == 132, 'all132 transport parts')
    chunks = []
    offset = 0
    for index, row in enumerate(transport['parts']):
        need(row['path'] == 'parts/part-%04d.base64' % index and row['offset'] == offset,
             'complete contiguous ordered parts')
        path = archive / row['path']
        encoded = read(path)
        need(pin(encoded) == row['encoded'] and encoded.endswith(b'\n'), 'whole encoded part')
        raw = base64.b64decode(encoded[:-1], validate=True)
        need(pin(raw) == row['decoded'] and base64.b64encode(raw) + b'\n' == encoded,
             'whole canonical decoded part')
        inputs[path] = row['encoded']
        chunks.append(raw)
        offset += len(raw)
    xz_raw = b''.join(chunks)
    need(pin(xz_raw) == transport['xz'], 'complete XZ bytes')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    tar_raw = decoder.decompress(xz_raw, max_length=transport['tar']['bytes'] + 1)
    need(decoder.eof and decoder.check == lzma.CHECK_CRC64 and not decoder.unused_data and
         pin(tar_raw) == transport['tar'], 'whole XZ CRC64 EOF and complete TAR hash')
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode='r:') as tar:
        members = tar.getmembers()
        need(len(members) == 232 and len({m.name for m in members}) == 232,
             'all original231 files plus one complete index, with unique names')
        for member in members:
            path = PurePosixPath(member.name)
            need(member.isfile() and not path.is_absolute() and '..' not in path.parts and
                 str(path) == member.name, 'ordinary canonical archive member')
        index_raw = tar.extractfile('archive-index.json').read()
        need(pin(index_raw) == transport['index'], 'complete original archive index')
        index = json.loads(index_raw, object_pairs_hook=unique)
        need(index['job_id'] == JOB and index['request_digest'] == DIGEST and
             index['source'] == SOURCE and index['status'] == 'FAIL_RETAINED' and
             index['file_count'] == 231 and len(index['files']) == 231 and
             index['original_bytes'] == 95755911 and
             sum(row['bytes'] for row in index['files']) == 95755911,
             'exact original failure and entire population')
        need({m.name for m in members} == {'archive-index.json'} | {r['member'] for r in index['files']},
             'archive and entire original index population agree')
        os.umask(0o022)
        output.mkdir(parents=True, exist_ok=False)
        save(output / 'complete-failed-build.tar.xz', xz_raw)
        save(output / 'complete-failed-build.tar', tar_raw)
        save(output / 'archive-index.json', index_raw)
        recovered = []
        for row in index['files']:
            need(row['path'].startswith(ORIGINAL_ROOT) and
                 row['member'] == 'original/' + row['path'][len(ORIGINAL_ROOT):],
                 'complete original absolute path to archive member binding')
            member = tar.getmember(row['member'])
            raw = tar.extractfile(member).read()
            need(member.mode == row['mode'] and pin(raw) == {k: row[k] for k in ('bytes', 'sha256')},
                 'whole original archived bytes and mode')
            destination = output / row['member']
            save(destination, raw, row['mode'])
            recovered.append({**row, 'restored_path': str(destination), 'whole_bytes_and_mode_equal': True})
    native = output / 'original/native-sampled-v1/build/native-first/build.json'
    native_raw = read(native)
    need(pin(native_raw) == NATIVE_REPORT, 'complete original failed native report')
    report = json.loads(native_raw, object_pairs_hook=unique)
    need(report['status'] == 'FAIL' and report['error'] == 'native tool refused: link' and
         len(report['processes']) == 33 and len(report['units']) == 32,
         'failed32-unit production build remains failed')
    processes = report['processes']
    need(all(p['started'] and p['exit_code'] == 0 and p['stderr_bytes'] == 0 and
             p['stdout_EOF'] and p['stderr_EOF'] for p in processes[:-1]),
         'all32 original compiler terminal records')
    last = processes[-1]
    need(last['name'] == 'link' and last['exit_code'] == 2 and last['input_bytes'] == 16858764 and
         last['stdout_bytes'] == 0 and last['stderr_bytes'] == 0 and
         last['stdout_EOF'] and last['stderr_EOF'], 'complete link exit2 with both empty EOF streams')
    source = output / 'original/native-sampled-v1/build/source/aggregate.hepta'
    need(pin(read(source)) == SOURCE, 'entire original3670 aggregate source')
    package = output / 'original/package'
    source_manifest_raw = read(package / 'native-source-manifest.json')
    need(pin(source_manifest_raw) == {'bytes': 8049, 'sha256':
         '5ba9b7f7b9158dac296727007fd376d4bf7a831f5880ce903a1a22b45ea10a20'},
         'entire original51-source package manifest')
    source_manifest = json.loads(source_manifest_raw, object_pairs_hook=unique)
    need(len(source_manifest['files']) == 50 and source_manifest['source'] == SOURCE and
         source_manifest['functions'] == 3670, 'original source population')
    for name, want in source_manifest['files'].items():
        need(pin(read(package / name)) == want, 'entire original production source: ' + name)
    for row in recovered:
        path = Path(row['restored_path'])
        need(pin(read(path)) == {k: row[k] for k in ('bytes', 'sha256')} and
             stat.S_IMODE(path.stat().st_mode) == row['mode'], 'all231 restored inputs reread')
    for path, want in inputs.items():
        need(pin(read(path)) == want, 'all133 original transport inputs reread')
    result = {'schema': 'heptatorch.core3670.failed-build.complete-primary-recovery.v1',
              'status': 'PASS_COMPLETE_FAILED_BUILD_RECOVERY_ONLY',
              'original_failure_status_retained': 'FAIL', 'job_id': JOB, 'request_digest': DIGEST,
              'source': SOURCE, 'original_files': 231, 'original_bytes': 95755911,
              'transport_parts': 132, 'complete_transport_inputs': 133,
              'transport': TRANSPORT, 'xz': transport['xz'], 'tar': transport['tar'],
              'index': transport['index'], 'whole_XZ_CRC64_and_EOF': True,
              'all_original_bytes_and_modes_equal': True, 'all_inputs_unchanged': True,
              'original_compilers_succeeded': 32, 'original_link_exit_code': 2,
              'original_link_stdout_bytes': 0, 'original_link_stderr_bytes': 0,
              'original_link_both_EOF': True, 'original_production_source_files': 51,
              'complete_original_source_manifest': pin(source_manifest_raw),
              'files': recovered, 'compiler_executed': False, 'linker_executed': False,
              'runtime_executed': False, 'Torch_executed': False,
              'numerical_qualification_granted': False, 'known_ND_numerical_failure_remains_open': True}
    save(output / 'recovery-report.json', js(result))
    print(json.dumps({k: result[k] for k in ('status', 'original_files', 'original_bytes',
                     'original_failure_status_retained', 'original_compilers_succeeded',
                     'original_link_exit_code')}, sort_keys=True))


if __name__ == '__main__':
    main()
