#!/usr/bin/env python3
"""Freeze the complete existing donor and two actual-reference directories.

Every original byte and historical invocation stays unchanged. This one-time
capture executes neither Torch nor HIA and transfers no numerical qualification.
"""
from pathlib import Path
import hashlib
import io
import json
import lzma
import os
import stat
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DONOR = Path('/tmp/HeptaTorch-isfinite2547-source-restored-v2/aggregate.hepta')
LOGICAL = Path('/tmp/HeptaTorch-logical-not60026-reference-v2')
FINITE = Path('/tmp/HeptaTorch-isfinite2547-recovery-v2/actual-torch-v1')


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'complete ordinary input: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(before, key) == getattr(after, key) for key in fields), 'input unchanged during full read')
    return dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode))


def collect():
    paths = {'donor2547/aggregate.hepta': DONOR}
    for prefix, root in [('logical_not_reference', LOGICAL), ('finite_reference', FINITE)]:
        need(root.is_dir() and not root.is_symlink(), 'complete original reference directory')
        for p in sorted(root.rglob('*')):
            need(not p.is_symlink(), 'no symlink in actual-reference capture')
            if p.is_file():
                paths[prefix + '/' + p.relative_to(root).as_posix()] = p
    rows = {name: dict(identity(path), original_path=str(path)) for name, path in sorted(paths.items())}
    need(len(rows) == 42 and sum(x['bytes'] for x in rows.values()) == 16081108,
         'complete donor, all32 logical and all9 finite original reference files')
    need(rows['donor2547/aggregate.hepta']['bytes'] == 7901524
         and rows['donor2547/aggregate.hepta']['sha256'] == '021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb',
         'whole fixed2547 donor parent')
    process = json.loads((LOGICAL / 'process.json').read_bytes())
    report = json.loads((LOGICAL / 'report.json').read_bytes())
    need(process['argv'][1:] == ['-I', '-B', str(ROOT / 'tests/rankn_logical_not_v2/reference.py'),
                                '--output', str(LOGICAL)], 'literal original actual collector invocation')
    resolved = str(Path(process['argv'][0]).resolve(strict=True))
    need(resolved == report['interpreter'], 'actual original interpreter-resolution relation')
    need(process['exit_code'] == 0 and process['stderr_bytes'] == 0
         and process['stdout_EOF'] is True and process['stderr_EOF'] is True and not process['timed_out'],
         'successful original collector with complete terminal streams')
    for name, expected in report['source_files'].items():
        need(sha((ROOT / name).read_bytes()) == expected == sha((LOGICAL / 'producer' / name).read_bytes()),
             'every complete original reference producer')
    need(len(report['source_files']) == 25 and report['cases'] == report['calls'] == 731,
         'entire fixed original731 source/case population')
    finite_report = json.loads((FINITE / 'report.json').read_bytes())
    need(finite_report['fixtures'] == 648 and finite_report['primary_calls'] == 2592,
         'all original finite exploratory inputs retained')
    need(rows['finite_reference/report.json']['sha256'] == 'ffd67f4b3bf3f855c7c3c4659361e0e9299b3c1b671c4843d3bf48aba8b74ae3'
         and rows['finite_reference/observations.jsonl.gz']['sha256'] == '97887c6c2daa6d78aa46d39c1f8613fc90eac3727ae50e3067be501380a4cb8b',
         'whole unchanged fixed648/2592 actual reference')
    invocation = dict(argv=process['argv'], resolved_interpreter=resolved,
                      original_repository=str(ROOT), original_reference_directory=str(LOGICAL),
                      original_collector=str(ROOT / 'tests/rankn_logical_not_v2/reference.py'),
                      current_capture_rechecked_original_path_relation=True,
                      original_process_identity=rows['logical_not_reference/process.json'],
                      original_report_identity=rows['logical_not_reference/report.json'],
                      original_collector_identity=identity(ROOT / 'tests/rankn_logical_not_v2/reference.py'))
    return paths, rows, invocation


def main():
    payload, manifest_path, proof_path = (HERE / n for n in ('payload.tar.xz', 'capsule-manifest.json', 'capture-readback.json'))
    need(not any(p.exists() for p in (payload, manifest_path, proof_path)), 'fresh one-time capsule files')
    free = os.statvfs(HERE)
    need(free.f_bavail * free.f_frsize >= 144 * (1 << 20), 'authorized source-only capture: retain128MiB plus16MiB capsule allowance')
    paths, members, invocation = collect()
    source, tar_digest, tar_bytes = identity(Path(__file__)), hashlib.sha256(), 0

    class HashingWriter:
        def __init__(self, target):
            self.target = target

        def write(self, raw):
            nonlocal tar_bytes
            tar_digest.update(raw)
            tar_bytes += len(raw)
            self.target.write(raw)
            return len(raw)

    with lzma.LZMAFile(payload, 'xb', preset=6) as packed:
        with tarfile.open(fileobj=HashingWriter(packed), mode='w|', format=tarfile.PAX_FORMAT) as archive:
            for name, row in members.items():
                info = tarfile.TarInfo(name)
                info.mode, info.size = row['mode'], row['bytes']
                info.uid = info.gid = info.mtime = 0
                with paths[name].open('rb') as source_stream:
                    archive.addfile(info, source_stream)
    need(payload.stat().st_size <= 16 * (1 << 20), 'bounded compressed supplemental capsule')
    packed = payload.read_bytes()
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw_tar = decoder.decompress(packed, max_length=tar_bytes + 1)
    need(decoder.eof and not decoder.unused_data and len(raw_tar) == tar_bytes
         and sha(raw_tar) == tar_digest.hexdigest(), 'complete single XZ stream and tar bytes')
    observed = []
    with tarfile.open(fileobj=io.BytesIO(raw_tar), mode='r:') as archive:
        for member in archive:
            need(member.name in members and member.isfile() and not member.islnk(), 'ordinary original capsule member')
            row = members[member.name]
            need((member.mode, member.size, member.uid, member.gid, member.mtime)
                 == (row['mode'], row['bytes'], 0, 0, 0), 'complete original mode and deterministic header')
            with archive.extractfile(member) as source_stream:
                data = source_stream.read()
            need(len(data) == row['bytes'] and sha(data) == row['sha256'], 'every original captured byte')
            observed.append(member.name)
        need(not any(raw_tar[archive.offset:]), 'complete zero tar tail')
    need(observed == sorted(members), 'complete unique sorted42-file capsule census')
    after_paths, after_members, after_invocation = collect()
    need(paths == after_paths and members == after_members and invocation == after_invocation
         and identity(Path(__file__)) == source, 'all original source/reference/producer bytes unchanged after readback')
    manifest = dict(schema='heptatorch.common2671.complete-reused-input-capsule.v1',
                    status='FROZEN_COMPLETE_DONOR_AND_REUSED_ACTUAL_REFERENCES', members=members,
                    original_logical_reference_invocation=invocation,
                    archive=dict(path='payload.tar.xz', xz=dict(bytes=len(packed), sha256=sha(packed)),
                                 tar=dict(bytes=tar_bytes, sha256=tar_digest.hexdigest())),
                    donor_source_sha256=members['donor2547/aggregate.hepta']['sha256'],
                    original_reference_directories_complete=True, original_reference_files=41,
                    source_files=1, total_files=42, original_bytes=16081108,
                    Torch_executed_by_capture=False, native_executed_by_capture=False,
                    fresh_Torch_reference_claimed=False, historical20_stages_rebuilt=False,
                    numerical_qualification_transferred=False, producer=source)
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + '\n')
    proof = dict(status='PASS_COMPLETE42_MEMBERS_BYTES_MODES_SINGLE_XZ_AND_UNCHANGED_INPUTS',
                 manifest=identity(manifest_path), payload=identity(payload), members=42,
                 original_bytes=16081108, all_original_reference_files_retained=True,
                 original_process_or_report_fields_rewritten=False,
                 original_interpreter_relation_rechecked_at_capture=True,
                 numerical_qualification_added=False, Torch_executed=False, native_executed=False)
    proof_path.write_text(json.dumps(proof, sort_keys=True, indent=2) + '\n')
    print(json.dumps(proof, sort_keys=True))


if __name__ == '__main__':
    main()
