#!/usr/bin/env python3
"""Recover all three complete frozen cohort capsules; never execute recovered code."""
import argparse, base64, hashlib, io, json, os, zipfile
from pathlib import Path, PurePosixPath

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def physical(path):
    st = path.lstat()
    return [str(getattr(st, name)) for name in ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')]

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw

def content(row):
    return {k:row[k] for k in ('bytes', 'sha256', 'git_blob_sha')}

def relative(name):
    path = PurePosixPath(name)
    assert name and not path.is_absolute() and path.as_posix() == name
    assert all(p not in ('', '.', '..') for p in path.parts) and '\\' not in name
    return path

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for cohort in ('short', 'layout', 'long'):
        parser.add_argument('--'+cohort, required=True, type=Path)
        parser.add_argument('--'+cohort+'-sha256', required=True)
    parser.add_argument('--output', required=True, type=Path)
    a = parser.parse_args()
    assert not a.output.exists()
    a.output.mkdir(parents=True)
    cohorts, all_rows = [], []
    for cohort in ('short', 'layout', 'long'):
        index_path = getattr(a, cohort)
        assert index_path.is_file() and not index_path.is_symlink()
        index_raw = index_path.read_bytes()
        assert hashlib.sha256(index_raw).hexdigest() == getattr(a, cohort+'_sha256')
        index = json.loads(index_raw)
        assert index['schema'] == 'heptatorch.D7.sum-boundary.one-cohort.complete-custody-index.v1'
        assert index['cohort'] == cohort and 0 < index['zip']['bytes'] <= 16777216
        assert 0 < index['original_count'] < 1000 and 0 < index['original_bytes'] <= 134217728
        rebuilt = bytearray()
        for part in index['parts']:
            path = index_path.parent/relative(part['path'])
            assert path.is_file() and not path.is_symlink() and path.stat().st_size <= 180000
            raw = path.read_bytes()
            assert pin(raw) == content(part)
            block = json.loads(raw)
            assert block['schema'] == 'heptatorch.complete-originals.lossless-transport.v1'
            data = base64.b64decode(block['base64'], validate=True)
            assert block['offset'] == part['offset'] == len(rebuilt)
            assert pin(data) == content(block)
            assert len(data) == part['decoded_bytes'] <= 131072
            assert pin(data)['sha256'] == part['decoded_sha256']
            assert len(rebuilt)+len(data) <= index['zip']['bytes']
            rebuilt.extend(data)
        assert pin(rebuilt) == index['zip']
        with zipfile.ZipFile(io.BytesIO(rebuilt)) as archive:
            infos = archive.infolist()
            names = [v.filename for v in infos]
            assert len(names) == len(set(names)) == index['original_count']+1 == index['ZIP_members']
            assert all(not v.is_dir() and v.flag_bits & 1 == 0 for v in infos)
            assert sum(v.file_size for v in infos) <= 135266304
            for name in names:
                relative(name)
            assert archive.testzip() is None
            members_raw = archive.read('MEMBERS.json')
            assert pin(members_raw) == index['members']
            members = json.loads(members_raw)
            assert members['schema'] == 'heptatorch.D7.sum-boundary.one-cohort.complete-original-census.v1'
            assert members['cohort'] == cohort and members['original_count'] == index['original_count']
            assert len(members['rows']) == index['original_count']
            assert sum(r['bytes'] for r in members['rows']) == members['original_bytes'] == index['original_bytes']
            assert set(names) == {r['member'] for r in members['rows']}|{'MEMBERS.json'}
            for r in members['rows']:
                raw = archive.read(r['member'])
                assert pin(raw) == content(r)
                target = a.output/cohort/relative(r['member'])
                put(target, raw)
                all_rows.append(dict(cohort=cohort, member=r['member'], recovered_path=str(target),
                    physical_decimal_strings=physical(target), **pin(raw)))
            put(a.output/cohort/'MEMBERS.json', members_raw)
        assert index_path.read_bytes() == index_raw
        cohorts.append(dict(cohort=cohort, index=pin(index_raw), zip=index['zip'],
            original_count=index['original_count'], original_bytes=index['original_bytes'],
            worker_status=members['observed_worker_status'], terminal_status=members['observed_terminal_status']))
    report = dict(schema='heptatorch.D7.sum36.complete-three-capsule.restore.v1',
        status='PASS_COMPLETE_RAW_BYTES_AND_ALL_ZIP_CRC_INVERSES', cohorts=cohorts, rows=all_rows,
        original_count=len(all_rows), original_bytes=sum(r['bytes'] for r in all_rows),
        originals_restored_as_new_physical_entities=True, old_physical_identity_inherited=False,
        recovered_code_executed=False, native_Torch_VM_compiler_executed=False)
    put(a.output/'RESTORE_REPORT.json', enc(report))
    print(json.dumps({k:report[k] for k in ('status', 'original_count', 'original_bytes', 'old_physical_identity_inherited', 'native_Torch_VM_compiler_executed')}))

if __name__ == '__main__':
    main()
