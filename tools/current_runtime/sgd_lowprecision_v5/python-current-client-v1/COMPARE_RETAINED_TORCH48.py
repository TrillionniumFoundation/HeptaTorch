#!/usr/bin/env python3
"""Compare all complete native snapshots to the preserved fixed Torch capture."""
import hashlib
import json
from pathlib import Path
import stat

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175')
HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'ordinary input')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))


def main():
    reference_path = ROOT / 'frontend-rankn-sgd-v1/actual-torch48-v1/result/REPORT.json'
    native_path = HERE / 'actual-native48-v1/result/REPORT.json'
    cases_path = ROOT / 'frontend-rankn-sgd-v1/CASES.json'
    expected = [(native_path, 158150, '337a3f6d4e364e38fd43abafc39a420a8c07ef1be6ed36297fd4bd916ec28689'), (reference_path, 52664, 'adbb11129b676ac0a9f20889ac7e22ad28612fd7dc9e7bcbf2f4512a545ddb27')]
    originals = []
    for path, size, digest in expected:
        identity = physical(path)
        raw = path.read_bytes()
        need(physical(path) == identity and len(raw) == size and pin(raw)['sha256'] == digest, 'fixed complete captured report')
        originals.append((path, identity, raw))
    native = json.loads(originals[0][2])
    reference = json.loads(originals[1][2])
    identity = physical(cases_path)
    cases_raw = cases_path.read_bytes()
    need(physical(cases_path) == identity and pin(cases_raw) == reference['original_cases'], 'complete unchanged original cases')
    originals.append((cases_path, identity, cases_raw))
    cases = json.loads(cases_raw)['cases']
    need(native['status'] == 'PASS_ALL48_REAL_NATIVE_RANKN_SGD_API_CASES', 'new actual native PASS')
    need(reference['status'] == 'PASS_ALL48_FIXED_TORCH_AND_RETAINED_NATIVE_API_VALUES', 'fixed actual Torch PASS')
    need(len(native['cases']) == len(reference['rows']) == len(cases) == 48, 'complete48 population')
    comparisons = []
    count = 0
    for index, (actual, wanted, plan) in enumerate(zip(native['cases'], reference['rows'], cases)):
        need(actual['case'] == wanted['case'] == plan['case'] == index, 'same monotone original case')
        need(actual['input'] == wanted['input'] == plan, 'whole original case identity')
        need(actual['status'] == wanted['status'] == 'PASS', 'all cases completed')
        need(len(actual['snapshots']) == len(wanted['snapshots']) == 2, 'both original steps')
        for step, (a, b) in enumerate(zip(actual['snapshots'], wanted['snapshots'])):
            need(a['step'] == b['step'] == step, 'same step identity')
            for field in ('parameter_bytes_hex', 'gradient_bytes_hex', 'momentum_bytes_hex'):
                need(a[field] == b[field], 'complete field mismatch ' + str((index, step, field)))
                count += 1
        comparisons.append({'case': index, 'steps': 2, 'complete_fields_equal': 6})
    need(count == 288, 'all288 complete fields')
    for path, identity, raw in originals:
        need(physical(path) == identity and path.read_bytes() == raw and physical(path) == identity, 'final complete inputs unchanged')
    report = {'schema': 'heptatorch.current-client-v5.retained-fixed-Torch48.v1', 'status': 'PASS_ALL48_AND288_COMPLETE_FIELDS', 'new_native_capture': pin(originals[0][2]), 'fixed_reference_capture': pin(originals[1][2]), 'fixed_reference': reference['reference'], 'cases': pin(cases_raw), 'comparisons': comparisons, 'case_count': 48, 'complete_fields_compared': count, 'new_native_or_Torch_execution': False, 'lowprecision_numerical_qualification': False}
    raw = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    target = HERE / 'RETAINED_TORCH48_COMPARISON.json'
    with target.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete comparison output')
    need(target.read_bytes() == raw, 'complete comparison readback')
    print(json.dumps({'status': report['status'], 'report': pin(raw)}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
