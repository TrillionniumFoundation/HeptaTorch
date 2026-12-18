#!/usr/bin/env python3
"""Preserve and independently read every new ordinary public192 result byte."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import tarfile

SOURCE = Path('/tmp/HeptaTorch-fma3395-public-protocol192-source-admission-v2')
EXECUTION = Path('/tmp/HeptaTorch-fma3395-public-protocol192-native-and-pure-v1')
CODE = Path('/tmp/HeptaTorch-fma3395-public-protocol192-source-v2/repository/tests/training_fma3395_public_protocol192_v1')
NATIVE_SHA = 'cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5'
SOURCE_SHA = '0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad'
FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')


def need(value, message):
    if not value:
        raise ValueError('public192 custody: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path):
    need(path.is_absolute() and path.resolve(strict=True) == path, 'literal input path')
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1, 'regular single-link input')
    raw = path.read_bytes()
    b = path.lstat()
    need(all(getattr(a, key) == getattr(b, key) for key in FIELDS), 'stable complete read')
    return raw, dict(path=str(path), **pin(raw), mode=stat.S_IMODE(b.st_mode),
                     physical={key: getattr(b, key) for key in FIELDS})


def frames(raw, magic):
    at = count = 0
    while at < len(raw):
        need(at+16 <= len(raw) and raw[at:at+8] == magic, 'whole original public envelope')
        size = struct.unpack_from('<Q', raw, at+8)[0]
        need(32 <= size <= 1 << 20 and at+16+size <= len(raw), 'whole frame extent')
        at += 16+size
        count += 1
    need(at == len(raw), 'complete public stream consumption')
    return count


def semantic(files):
    source = json.loads(files['source/source-result/report.json'])
    source_outer = json.loads(files['source/report.json'])
    outer = json.loads(files['execution/report.json'])
    native = json.loads(files['execution/native/report.json'])
    pure = json.loads(files['execution/pure/report.json'])
    need(source['status'] == 'PASS_SOURCE_AND_COMPLETE_ARCHIVED_REFERENCE_ONLY'
         and source_outer['status'] == 'PASS_PUBLIC_PROTOCOL192_SOURCE_REFERENCE_ONLY', 'source/reference original result')
    need(outer['status'] == 'PASS_PUBLIC_PROTOCOL192_NATIVE_AND_PURE'
         and native['status'] == 'PASS_PUBLIC_PROTOCOL192_NATIVE'
         and pure['status'] == 'PASS_PUBLIC_PROTOCOL192_PURE', 'original whole gate result')
    need(len(native['cases']) == 192 and native['cases'] == pure['cases'], 'all native/pure case dictionaries')
    need(native['scope'] == pure['scope'] == source['scope']
         and native['scope']['original35_qualification'] is False
         and native['scope']['original_Owner_qualification'] is False
         and native['scope']['family_capture_qualification'] is False, 'unchanged independent scope')
    for report in (source, native, pure):
        need(report['source_sha256'] == SOURCE_SHA and report['native_sha256'] == NATIVE_SHA
             and report['Torch_executed'] is False, 'one actual image and no Torch execution')
    need(source['native_executed'] is False and pure['native_executed'] is False
         and native['native_executed'] is True, 'actual process execution scope')
    total_frames = total_checks = accepted = errors = 0
    for i, row in enumerate(native['cases']):
        prefix = 'execution/native/case-%03d/' % i
        saved = json.loads(files[prefix+'result.json'])
        transport = json.loads(files[prefix+'transport.json'])
        need(row == saved and row['index'] == i and row['status'] == 'PASS'
             and row['process'] == transport, 'whole case/result/transport join')
        need(transport['started'] is True and transport['exit_code'] == 0
             and transport['stdout_EOF'] is True and transport['stderr_EOF'] is True
             and transport['forced_cleanup'] is False
             and transport['actual_executable'] == dict(bytes=12525568, sha256=NATIVE_SHA), 'complete actual child terminal')
        need(set(transport['streams']) == {'requests.frames.bin', 'responses.frames.bin', 'stdout.tail.bin', 'stderr.bin'}, 'whole stream census')
        for name, expected in transport['streams'].items():
            need(pin(files[prefix+name]) == expected, 'every complete raw stream pin')
        need(files[prefix+'stdout.tail.bin'] == files[prefix+'stderr.bin'] == b'', 'whole final streams empty')
        n = frames(files[prefix+'requests.frames.bin'], b'HTOWNR01')
        need(n == frames(files[prefix+'responses.frames.bin'], b'HTOWNS01')
             == row['frames'] == transport['frames'], 'all 192 original frame counts')
        birth = files[prefix+'birth.proc-stat.bin']
        fields = birth[birth.rfind(b')')+2:].split()
        need(pin(birth) == transport['birth'] and int(birth.split(b' ', 1)[0]) == transport['pid']
             and int(fields[1]) == transport['parent_pid']
             and int(fields[19]) == transport['start_ticks'], 'original process identity')
        total_frames += n
        total_checks += row['checks']
        accepted += int(row['observation']['accepted'])
        errors += int(not row['observation']['accepted'])
    for report in (native, pure, outer):
        need(report['frames'] == total_frames and report['checks'] == total_checks
             and report['accepted'] == accepted and report['expected_errors'] == errors, 'whole population counters')
    return dict(cases=192, frames=total_frames, checks=total_checks, accepted=accepted, expected_errors=errors,
                source_report=pin(files['source/source-result/report.json']),
                native_report=pin(files['execution/native/report.json']), pure_report=pin(files['execution/pure/report.json']),
                new_numerical_execution=False, Torch_executed=False, original35_qualification=False,
                original_Owner_qualification=False, family_capture_qualification=False)


def verify(raw):
    need(len(raw) < 128 << 20, 'bounded archive')
    complete = gzip.decompress(raw)
    need(len(complete) < 256 << 20, 'bounded whole uncompressed archive')
    members = {}
    with tarfile.open(fileobj=io.BytesIO(complete), mode='r:') as archive:
        for item in archive.getmembers():
            path = PurePosixPath(item.name)
            need(item.isfile() and not path.is_absolute() and '..' not in path.parts
                 and str(path) == item.name and item.name not in members, 'regular unique non-escaping archive member')
            value = archive.extractfile(item).read()
            need(len(value) == item.size, 'whole member bytes')
            members[item.name] = (value, item.mode)
    need('archive-manifest.json' in members, 'complete archive manifest')
    manifest = json.loads(members.pop('archive-manifest.json')[0])
    rows = manifest['files']
    need(len(rows) == len({r['member'] for r in rows}) == len(members), 'exact all-member census')
    for row in rows:
        value, mode = members[row['member']]
        need(pin(value) == {key: row[key] for key in ('bytes', 'sha256')} and mode == row['mode'], 'all complete member pins and modes')
    result = semantic({name: pair[0] for name, pair in members.items()})
    result.update(schema='heptatorch.public192.complete-archive-readback.v1', status='PASS_COMPLETE_RAW_READBACK',
                  compressed=pin(raw), uncompressed=pin(complete), members=len(members)+1,
                  manifest_sha256=manifest['source_manifest_sha256'] if 'source_manifest_sha256' in manifest else None,
                  external_historical_reference=manifest['external_historical_reference'])
    return result


def pack(output):
    need(output.is_absolute() and output.resolve() == output and not output.exists(), 'new custody output')
    output.mkdir()
    files = {}
    rows = []
    for label, root in (('source', SOURCE), ('execution', EXECUTION), ('code', CODE)):
        for path in sorted(root.rglob('*')):
            relative = path.relative_to(root)
            if label == 'source' and relative.parts[:2] == ('source-result', 'reference'):
                continue
            if path.is_dir() and not path.is_symlink():
                continue
            raw, row = read(path)
            member = label+'/'+relative.as_posix()
            need(member not in files, 'unique source member')
            files[member] = raw
            rows.append(dict(member=member, **row))
    result = semantic(files)
    manifest = dict(schema='heptatorch.public192.complete-archive.v1', files=rows,
                    external_historical_reference=dict(
                        reason='Already preserved full original sixteen-member archive; copied reference objects are fixed inputs, not new execution outputs.',
                        package_path='/tmp/HeptaTorch-I64-full35-complete-materialization-v2/materialized/candidate/validation/public-f64-logical192-reference/complete.tar.xz',
                        bytes=2185904, sha256='08d4487ff3e3134a8b02683cc11e91b7729d8fa97fe64ed74fd3e5aa51fbd905'),
                    qualification=result)
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w', format=tarfile.PAX_FORMAT) as archive:
        values = [('archive-manifest.json', encode(manifest), 0o644)]
        values.extend((row['member'], files[row['member']], row['mode']) for row in rows)
        for name, raw, mode in values:
            item = tarfile.TarInfo(name)
            item.size, item.mode, item.mtime = len(raw), mode, 0
            archive.addfile(item, io.BytesIO(raw))
    compressed = gzip.compress(buffer.getvalue(), compresslevel=9, mtime=0)
    with (output/'complete.tar.gz').open('xb') as stream:
        stream.write(compressed)
    for row in rows:
        again, physical = read(Path(row['path']))
        need(physical == {key: value for key, value in row.items() if key != 'member'}
             and again == files[row['member']], 'all complete original files unchanged after archive')
    report = verify((output/'complete.tar.gz').read_bytes())
    report['all_physical_inputs_rechecked'] = len(rows)
    with (output/'report.json').open('xb') as stream:
        stream.write(encode(report))
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument('--pack', type=Path)
    ap.add_argument('--verify', type=Path)
    ap.add_argument('--report', type=Path)
    args = ap.parse_args()
    need(bool(args.pack) != bool(args.verify), 'one custody mode')
    report = pack(args.pack) if args.pack else verify(args.verify.read_bytes())
    if args.report:
        with args.report.open('xb') as stream:
            stream.write(encode(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
