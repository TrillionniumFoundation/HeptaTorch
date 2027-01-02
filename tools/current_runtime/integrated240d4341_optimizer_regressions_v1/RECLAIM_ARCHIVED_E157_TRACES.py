#!/usr/bin/env python3
"""Remove only verified duplicate raw streams already held in the immutable e157 capsule."""
import base64, hashlib, io, json, os, zipfile
from pathlib import Path
B = Path('/workspace/library-files/heptatorch-execution-cp175')
P = B/'precision/e157-complete-application-custody-v1/capsule-v1'
ROOT = B/'precision/final-metadata-image-regressions-v1/e157e693'
D = Path(__file__).resolve().parent

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def physical(path):
    st = path.lstat()
    return [str(getattr(st, name)) for name in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')]

def main():
    index_raw = (P/'INDEX.json').read_bytes()
    census_raw = (P/'CENSUS.json').read_bytes()
    zip_raw = (P/'complete.zip').read_bytes()
    assert (len(index_raw), pin(index_raw)['sha256']) == (12951, 'f5079c7a7bc80ab447b39d46e1441c7ab2660e15df8a54f7f009f97ae5c682f6')
    assert (len(census_raw), pin(census_raw)['sha256']) == (749530, 'a018d405827600d9e2d691a984af8a73b8e2288849608995a7fc7e2383bde176')
    assert (len(zip_raw), pin(zip_raw)['sha256']) == (4675226, '2b0c8c3d19682c5eddf27ff1c3287cf53c3deeca12213382f9e0a9b3d47cc7e8')
    census = json.loads(census_raw)
    selected = []
    with zipfile.ZipFile(io.BytesIO(zip_raw)) as z:
        assert z.testzip() is None and len(z.infolist()) == 973
        for member, r in census['files'].items():
            path = Path(r['original_path'])
            if not path.is_relative_to(ROOT) or '/result/case-' not in str(path) or path.name not in ('frames.jsonl', 'requests.frames.bin', 'responses.frames.bin'):
                continue
            assert path.is_file() and not path.is_symlink()
            ph = physical(path)
            raw = path.read_bytes()
            assert pin(raw) == r['content'] and physical(path) == ph
            assert z.read(member) == raw
            selected.append(dict(path=str(path), member=member, content=r['content'], physical_decimal_strings=ph))
    assert len(selected) == 180
    assert sum(r['content']['bytes'] for r in selected) == 21980564
    before = os.statvfs(B).f_bavail*os.statvfs(B).f_frsize
    for r in selected:
        path = Path(r['path'])
        assert physical(path) == r['physical_decimal_strings'] and pin(path.read_bytes()) == r['content']
        path.unlink()
    assert all(not Path(r['path']).exists() for r in selected)
    assert (P/'complete.zip').read_bytes() == zip_raw and (P/'CENSUS.json').read_bytes() == census_raw
    report = dict(schema='heptatorch.D7.optimizer-revalidation.precise-archived-trace-reclamation.v1',
        status='PASS_ONLY_COMPLETE_ZIP_AND_IMMUTABLE_CENSUS_VERIFIED_DUPLICATES_REMOVED',
        rows=selected, files=len(selected), logical_bytes=sum(r['content']['bytes'] for r in selected),
        complete_archive=pin(zip_raw), original_index=pin(index_raw), original_census=pin(census_raw),
        available_bytes_before=before, available_bytes_after=os.statvfs(B).f_bavail*os.statvfs(B).f_frsize,
        all_reports_terminals_case_results_controls_references_and_complete_capsule_preserved=True,
        original_execution_status_unchanged=True, native_Torch_VM_executed=False)
    raw=(json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
    with (D/'ARCHIVED_TRACE_RECLAMATION.json').open('xb') as f:
        assert f.write(raw) == len(raw)
    assert (D/'ARCHIVED_TRACE_RECLAMATION.json').read_bytes() == raw
    print(json.dumps({k:report[k]for k in ('status','files','logical_bytes','available_bytes_before','available_bytes_after')}))

if __name__ == '__main__':
    main()
