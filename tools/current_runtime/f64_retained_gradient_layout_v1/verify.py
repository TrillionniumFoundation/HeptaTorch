"""Check the complete one-body delta and preserved finite build/test reports."""
import argparse, hashlib, json, re, stat
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    assert not path.is_symlink()
    s = path.stat()
    assert stat.S_ISREG(s.st_mode)
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def stable(path):
    before = identity(path)
    raw = path.read_bytes()
    assert identity(path) == before
    return raw, before


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--package', type=Path, default=Path(__file__).resolve().parent)
    p.add_argument('--basis-source', type=Path)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert not a.output.exists()
    root = a.package.resolve()
    before = {}
    def read(name):
        relative = Path(name)
        assert not relative.is_absolute() and '..' not in relative.parts
        path = root / relative
        raw, physical = stable(path)
        before[str(path)] = physical
        return raw
    manifest = json.loads(read('publication-manifest.json'))
    for row in manifest['files']:
        raw = read(row['path'])
        assert len(raw) == row['bytes'] and sha(raw) == row['sha256']
        assert hashlib.sha1(('blob ' + str(len(raw)) + '\0').encode() + raw).hexdigest() == row['git_blob']
    spec = json.loads(read('delta-v1/source-change.json'))
    assert spec['basis_source_sha256'] == 'fe23dd90085c92bdc170290c978b6c5b6a85de5eef4e3719843a3668d0507141'
    assert spec['result_source_sha256'] == 'f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903'
    assert len(spec['changes']) == 1 and spec['added_functions'] == 0 and spec['additions'] == []
    change = spec['changes'][0]
    assert change['function'] == 'f64clonejoin_previous_backward'
    old, new = [read('delta-v1/' + change[key]['path']) for key in ['before', 'after']]
    for body, key in [(old, 'before'), (new, 'after')]:
        assert len(body) == change[key]['bytes'] and sha(body) == change[key]['sha256']
    old_call = spec['exact_call_substitution']['old'].encode()
    new_call = spec['exact_call_substitution']['new'].encode()
    assert old.count(old_call) == 1 and old.replace(old_call, new_call) == new
    assert new.count(new_call) == 1 and new.replace(new_call, old_call) == old
    whole_inverse = False
    if a.basis_source is not None:
        basis, physical = stable(a.basis_source)
        assert sha(basis) == spec['basis_source_sha256'] and basis.count(old) == 1
        candidate = basis.replace(old, new)
        assert sha(candidate) == spec['result_source_sha256']
        assert candidate.count(new) == 1 and candidate.replace(new, old) == basis
        assert len(re.findall(rb'^fn ', basis, re.M)) == len(re.findall(rb'^fn ', candidate, re.M)) == 3752
        assert identity(a.basis_source) == physical
        whole_inverse = True
    source = json.loads(read('evidence/successor-v1/actual-v1/candidate/tools/current_runtime/source/materialization.json'))
    assert source['status'] == 'PASS_COMPLETE_SOURCE_CHECK_ONLY'
    assert source['all_inputs_unchanged'] and source['complete_source_inverse'] and source['complete_unit_inverses']
    assert source['changed_functions'] == ['f64clonejoin_previous_backward']
    assert source['changed_units'] == ['scan3920v1_18'] and source['added_functions'] == 0
    assert source['external_calls'] == source['baseline_external_calls'] == 32482
    assert source['external_call_limit'] == 32768 and len(source['limits']) == 14
    build = json.loads(read('evidence/successor-v1/actual-v1/native-first/build.json'))
    assert build['source_sha256'] == spec['result_source_sha256'] and build['status'] == 'PASS_NATIVE_BUILD_ONLY'
    assert build['native_sha256'] == '3274a6f49c9a7ce08297bfba68de6831f93a8c2dd11decd352b2eb70ba1f25e2'
    assert not build['objects_reused'] and build['all_inputs_unchanged']
    assert len(build['units']) == 31 and len(build['processes']) == 32
    assert all(x['exit_code'] == 0 and x['stdout_EOF'] and x['stderr_EOF'] and x['stderr_bytes'] == 0 for x in build['processes'])
    tests = {}
    for name, count in [('layout4', 4), ('mean41', 41), ('extra6', 6), ('regressions168', 168)]:
        report = json.loads(read('evidence/successor-v1/actual-v1/' + name + '/report.json'))
        assert report['status'] == 'PASS' and report['passed'] == report['total'] == count
        tests[name] = report
    baseline = json.loads(read('evidence/baseline-v1/native/report.json'))
    oracle = json.loads(read('evidence/baseline-v1/torch/report.json'))
    assert baseline['status'] == 'FAIL' and baseline['passed'] == 3 and baseline['total'] == 4
    assert oracle['status'] == 'PASS' and oracle['passed'] == oracle['total'] == 4
    assert oracle['torch_version'] == '2.15.0+cpu' and oracle['torch_git_version'] == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
    assert oracle['inputs_before'] == oracle['inputs_after']
    compared = 0
    for expected, actual in zip(oracle['cases'], tests['layout4']['cases']):
        assert expected['name'] == actual['name']
        assert expected['initial'] == actual['initial']
        assert expected['observations'] == actual['observations']
        compared += 1
    assert compared == 4
    assert all(identity(Path(path)) == physical for path, physical in before.items())
    result = dict(status='PASS_COMPLETE_SMALL_SOURCE_AND_OBSERVATIONS', files=len(manifest['files']) + 1,
        one_body_inverse=True, whole_source_inverse_recomputed=whole_inverse,
        whole_source_inverse_already_executed=source['complete_source_inverse'],
        unchanged_functions=3751, added_functions=0, changed_units=['scan3920v1_18'],
        actual_cold_tools=32, actual_finite_tests=219, actual_torch_cases=4,
        full_frozen_layout_observations_match_torch=True, all_inputs_physically_unchanged=True,
        complete_native_products_and_215_case_raw_transfer_pending=True,
        source33_qualified=False, original35_qualified=False, default_qualified=False)
    with a.output.open('x') as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
