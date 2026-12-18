#!/usr/bin/env python3
"""Preserve and independently read every complete ordinary cumsum224 result byte."""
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

SOURCE = Path('/tmp/HeptaTorch-public-cumsum224-metadata3607-source-H-v1/source-execution')
EXECUTION = Path('/tmp/HeptaTorch-public-cumsum224-metadata3607-native-H-v1')
CODE = Path('/tmp/HeptaTorch-public-cumsum224-metadata3607-source-H-v1/repository/tests/public_float_cumsum_v2/native')
NATIVE_SHA = 'ade22732741aec99f7a64f1a82f9b2ed3e1c9b5e6fcbd430bafdd3ebf2b7e756'
SOURCE_SHA = 'b1fbc335bc28135e89211bf99328786d4a7cd0129de33cc85c225179f16d0eed'
FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')


def need(value, message):
    if not value:
        raise ValueError('cumsum224 custody: ' + message)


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
    reference_raw = files['reference/cumsum-report.json']
    need(pin(reference_raw) == dict(bytes=664627, sha256='94ae9c4b69ff3856b15f715d8afcc340c3dfadc92daf248d74ce720357e81f2f'), 'complete unchanged fixed224 reference')
    need(len(json.loads(reference_raw)['rows']) == 224, 'entire original reference population')
    source = json.loads(files['source/source-result/report.json'])
    source_outer = json.loads(files['source/report.json'])
    outer = json.loads(files['execution/report.json'])
    native = json.loads(files['execution/native/report.json'])
    pure = json.loads(files['execution/pure/report.json'])
    need(source['status'] == 'PASS_SOURCE_AND_COMPLETE_ARCHIVED_REFERENCE_ONLY'
         and source_outer['status'] == 'PASS_PUBLIC_CUMSUM224_SOURCE_REFERENCE_ONLY', 'source/reference original result')
    need(outer['status'] == 'PASS_PUBLIC_CUMSUM224_NATIVE_AND_PURE'
         and native['status'] == 'PASS_PUBLIC_CUMSUM224_NATIVE'
         and pure['status'] == 'PASS_PUBLIC_CUMSUM224_PURE', 'original whole gate result')
    need(len(native['cases']) == 224 and native['cases'] == pure['cases'], 'all native/pure case dictionaries')
    need(native['scope'] == pure['scope'] == source['scope'] == json.loads('{"I64_controls":12,"autograd_qualification":false,"cases":224,"derived_leaf_fields":false,"direct_is_leaf_query":true,"expected_errors":12,"explicit_dtype_or_out_qualification":false,"float_cases":212,"full35_qualification":false,"metadata_opcode":96,"operation":"cumsum","original_Owner_qualification":false,"public_opcode":193,"public_stdio_only":true,"public_tensor_fields":["dtype","element_size","is_leaf","logical_hex","numel","requires_grad","shape","storage_bytes","storage_offset","strides","version"],"query147_word10":"view_flag","raw_memory_access":false,"reference_snapshots":660,"unobserved_reference_fields":["is_view","retains_grad","storage_hex"]}'), 'complete original cumsum224 scope')
    need(native['scope']['full35_qualification'] is False
         and native['scope']['original_Owner_qualification'] is False
         and native['scope']['raw_memory_access'] is False
         and native['scope']['autograd_qualification'] is False
         and native['scope']['derived_leaf_fields'] is False
         and native['scope']['direct_is_leaf_query'] is True, 'actual direct metadata and unchanged independent scope')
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
             and transport['actual_executable'] == dict(bytes=13139968, sha256=NATIVE_SHA), 'complete actual child terminal')
        need(set(transport['streams']) == {'requests.frames.bin', 'responses.frames.bin', 'stdout.tail.bin', 'stderr.bin'}, 'whole stream census')
        for name, expected in transport['streams'].items():
            need(pin(files[prefix+name]) == expected, 'every complete raw stream pin')
        need(files[prefix+'stdout.tail.bin'] == files[prefix+'stderr.bin'] == b'', 'whole final streams empty')
        n = frames(files[prefix+'requests.frames.bin'], b'HTOWNR01')
        need(n == frames(files[prefix+'responses.frames.bin'], b'HTOWNS01')
             == row['frames'] == transport['frames'], 'all 224 original frame counts')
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
    return dict(cases=224, frames=total_frames, checks=total_checks, accepted=accepted, expected_errors=errors,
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
    result.update(schema='heptatorch.public-cumsum224.complete-archive-readback.v1', status='PASS_COMPLETE_RAW_READBACK',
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
    reference_path = Path('/tmp/HeptaTorch-public-float-cumsum224-reference-v1/actual-provenance/cumsum-report.json')
    reference_raw, reference_record = read(reference_path)
    files['reference/cumsum-report.json'] = reference_raw
    rows.append(dict(member='reference/cumsum-report.json', **reference_record))
    result = semantic(files)
    manifest = dict(schema='heptatorch.public-cumsum224.complete-archive.v1', files=rows,
                    external_historical_reference=dict(
                        reason='The unchanged complete fixed224 reference is included byte-for-byte; its original11 and full17467/12567 custody were rechecked by source/native/pure admissions.',
                        package_path=str(reference_path), member='reference/cumsum-report.json',
                        bytes=664627, sha256='94ae9c4b69ff3856b15f715d8afcc340c3dfadc92daf248d74ce720357e81f2f'),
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
