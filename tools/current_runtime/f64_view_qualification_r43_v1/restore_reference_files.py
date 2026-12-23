#!/usr/bin/env python3
"""Restore only exact missing files recorded by the original retirement proof.

The wheel is fetched separately and must equal the original official lock.
No surviving input is overwritten. Original source, comparison, custody and
retirement records stay unchanged; this report records the new physical files.
"""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import stat
import traceback
import zipfile

WHEEL = '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'
PROOF = 'd955ecea2f4a3fb74631df5fe18ac3562df1974cd1f281cdb234bd323abe6925'


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'ordinary single-link file: ' + str(path))
    return [s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns,
            s.st_nlink, s.st_uid, s.st_gid]


def checked(path, digest, size, mode=None):
    before = identity(path)
    raw = path.read_bytes()
    need(before == identity(path), 'input remains stable while read')
    need(len(raw) == size and sha(raw) == digest, 'exact original bytes: ' + str(path))
    need(mode is None or stat.S_IMODE(before[2]) == mode, 'exact original file mode')
    return before


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target', type=Path, required=True)
    a = p.parse_args()
    target = a.target.resolve(strict=True)
    output = target / 'reference-restoration.json'
    need(not output.exists(), 'fresh restoration report')
    report = dict(status='FAIL', restored=[], reused=[], source_files_checked=0,
                  surviving_sources_overwritten=False, original_retirement_records_modified=False,
                  new_files_claim_original_inodes=False, Torch_executed=False, native_executed=False)
    try:
        proof_raw = (target / 'retirement-proof.json.gz').read_bytes()
        need(sha(proof_raw) == PROOF, 'exact recorded original retirement proof')
        proof = json.loads(gzip.decompress(proof_raw))
        wheel = target / 'torch-reference.whl'
        report['wheel_physical'] = checked(wheel, WHEEL, 209530490)
        report.update(wheel_sha256=WHEEL, retirement_proof_sha256=PROOF)
        rows = proof['official_generated_installers_and_ELF_to_retire']
        need(len(rows) == 162 and all(row['distribution_version'] == 'torch 2.15.0+cpu' for row in rows),
             'exact recorded official distribution population')
        source_rows = proof['all_remaining_installed_source_metadata_and_unknown_files_retained']
        source_physical = {}
        for spelling, row in source_rows.items():
            source_physical[spelling] = checked(Path(spelling), row['sha256'], row['pin'][3],
                                                stat.S_IMODE(row['pin'][2]))
        report['source_files_checked'] = len(source_rows)
        by_member = defaultdict(list)
        for row in rows:
            path = Path(row['path'])
            need(path.is_absolute() and path.is_relative_to(Path(row['historical_root'])),
                 'original destination stays in recorded historical tree')
            need(path.parent.is_dir() and not path.is_symlink(), 'existing ordinary destination parent')
            member = row.get('wheel_member')
            if member is None:
                need(path.name == 'pytorch-reference-wheel.whl' and row['sha256'] == WHEEL,
                     'only the exact original wheel is a non-member file')
            by_member[member].append(row)
        with zipfile.ZipFile(wheel) as archive:
            # Validate every proposed payload against the independent old proof
            # before creating any missing file.
            for member, records in by_member.items():
                raw = wheel.read_bytes() if member is None else archive.read(member)
                for row in records:
                    need(len(raw) == row['pin'][3] and sha(raw) == row['sha256'],
                         'official complete wheel member equals historical installed bytes')
                    path = Path(row['path'])
                    if path.exists():
                        checked(path, row['sha256'], row['pin'][3], stat.S_IMODE(row['pin'][2]))
            for member, records in by_member.items():
                raw = wheel.read_bytes() if member is None else archive.read(member)
                for row in records:
                    path = Path(row['path'])
                    exists = path.exists()
                    if not exists:
                        with path.open('xb') as stream:
                            stream.write(raw)
                        path.chmod(stat.S_IMODE(row['pin'][2]))
                    physical = checked(path, row['sha256'], row['pin'][3], stat.S_IMODE(row['pin'][2]))
                    report['reused' if exists else 'restored'].append(dict(
                        path=str(path), bytes=len(raw), sha256=row['sha256'],
                        wheel_member=member, physical=physical))
        for spelling, row in source_rows.items():
            now = checked(Path(spelling), row['sha256'], row['pin'][3], stat.S_IMODE(row['pin'][2]))
            need(now == source_physical[spelling], 'all surviving source physical identities stay unchanged')
        need(sha((target / 'retirement-proof.json.gz').read_bytes()) == PROOF, 'retirement proof unchanged')
        checked(wheel, WHEEL, 209530490)
        report.update(status='PASS_EXACT_MISSING_CUSTODY_FILES_RESTORED',
                      all_surviving_sources_unchanged=True, restored_count=len(report['restored']),
                      reused_count=len(report['reused']), original_physical_inodes_restored=False)
    except BaseException as error:
        report['error'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    with output.open('x') as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write('\n')
    print(json.dumps({key: value for key, value in report.items() if key not in ('restored', 'reused')}, sort_keys=True), flush=True)
    return 0 if 'error' not in report else 1


if __name__ == '__main__':
    raise SystemExit(main())
