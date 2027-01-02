#!/usr/bin/env python3
"""Create one fresh native-only request for an unchanged predeclared sum cohort."""
import argparse, hashlib, json, os
from pathlib import Path
D = Path(__file__).resolve().parent
T = Path('/tmp/heptatorch-precision-f32-sum-boundary-d7-v1')

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def row(path):
    path = Path(path)
    return dict(path=str(path), content=pin(path.read_bytes()))

def checked(value):
    assert row(value['path']) == value
    return json.loads(Path(value['path']).read_bytes())

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--cohort', choices=['short', 'layout', 'long'], required=True)
    p.add_argument('--identity-sha256', required=True)
    a = p.parse_args()
    identity_path = D/'FIXED_NATIVE_IDENTITY.v2.json'
    raw = identity_path.read_bytes()
    assert pin(raw)['sha256'] == a.identity_sha256
    identity = json.loads(raw)
    pre = checked(identity['predeclared'])
    binding = checked(identity['image_binding'])
    machine = checked(identity['machine'])
    assert binding['status'] == 'PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'
    assert machine['status'] == 'PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'
    group = pre['cohorts'][a.cohort]
    reference = checked(group['reference'])
    assert reference['status'] == 'PASS_COMPLETE_FIXED_TORCH_SUM_COHORT'
    assert reference['completed_cases'] == reference['passed_cases'] == group['count']
    assert reference['completed_stages'] == group['stages']
    for k in ('worker', 'outer', 'supervisor'):
        assert row(identity[k]['path']) == identity[k]
    for k in ('common', 'native_helper', 'plan', 'client_manifest'):
        assert row(pre[k]['path']) == pre[k]
    key = 'native-'+a.cohort+'-v1'
    request, output, persist = D/(key+'.REQUEST.json'), T/key/'result', D/key/'REPORT.json'
    assert not request.exists() and not output.exists() and not persist.exists()
    controls = [pre['common'], identity['supervisor'], pre['native_helper'], identity['outer'], pre['plan'],
                group['reference'], pre['client_manifest'], identity['image_binding'], identity['machine'],
                identity['predeclared'], row(identity_path)]
    q = dict(schema='heptatorch.D7.sum-boundary.once-request.v1', kind='candidate-native',
        cohort_name=a.cohort, cohort=dict(cases=group['count'], stages=group['stages']), limits=pre['limits'],
        worker=identity['worker'], control_inputs=controls, plan=pre['plan'], output=str(output),
        persistent_report=str(persist), worker_report_path=str(output/'REPORT.json'),
        expected_worker_status='PASS_COMPLETE_NATIVE_SUM_COHORT', ordinary_public_API_only=True,
        no_old_identity_replayed=True, no_reference_execution=True, reference=group['reference'],
        client=pre['client'], client_manifest=pre['client_manifest'],
        image_binding=identity['image_binding'], machine=identity['machine'])
    assert os.statvfs('/tmp').f_bavail*os.statvfs('/tmp').f_frsize >= 64*1024*1024
    result = (json.dumps(q, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
    with request.open('xb') as f:
        assert f.write(result) == len(result)
    assert request.read_bytes() == result
    print(json.dumps(dict(status='PASS_NEW_NATIVE_ONLY_REQUEST', path=str(request), **pin(result), cohort=q['cohort'])))

if __name__ == '__main__':
    main()
