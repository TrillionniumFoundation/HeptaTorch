"""Compare the exact recovered single Torch report with fully replayed native80 records.

Only JSON and bytes are read. No Torch import, reference sampling or native
process is performed by this comparison.
"""
import argparse
import hashlib
import json
from pathlib import Path

ORACLE=dict(bytes=288514,sha256='1cea45328554fd9a4e9cb2d03cf5ff78e6fa4c47e987b32fa508fa20d2c5e9c0')
FIXTURE=dict(bytes=63731,sha256='da95dec60db1d5d7dd45c5f7eaac933ed04dcafee37880031bb443ede21bc135')
POLICY=dict(bytes=1324,sha256='b96d4bb47b68cca98d8c86ba6bdd597ac8d9e1a36e0e01c0afcdd7428f46ac24')
FIELDS=['shape','strides','dtype','numel','requires_grad','is_leaf','storage_offset_bytes','raw_hex']
FLAGS=['same_object','same_storage','second_same_object','second_same_storage','double_raw_identity']
ATTRS=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    parser=argparse.ArgumentParser()
    for flag in ['oracle','native','reader','fixture','policy','output']:parser.add_argument('--'+flag,type=Path,required=True)
    a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False);inputs={}
    def read(path,wanted=None):
        path=path.resolve(strict=True);s=path.stat();before={k:getattr(s,k)for k in ATTRS};raw=path.read_bytes()
        assert before=={k:getattr(path.stat(),k)for k in ATTRS}
        if wanted is not None:assert pin(raw)==wanted,(str(path),pin(raw),wanted)
        inputs[str(path)]=dict(**pin(raw),physical=before)
        return raw
    oracle_raw=read(a.oracle,ORACLE);oracle=json.loads(oracle_raw)
    fixture=json.loads(read(a.fixture,FIXTURE));policy=json.loads(read(a.policy,POLICY))
    assert policy['comparable_tensor_fields']==FIELDS
    native_raw=read(a.native/'report.json');native=json.loads(native_raw)
    reader=json.loads(read(a.reader/'report.json'));ledger=json.loads(read(a.reader/'complete-inputs.json'))
    assert reader['schema']=='heptatorch.conj.fresh80.saved-replay.v2'
    assert reader['status']=='PASS_NATIVE_TRANSCRIPT_AND_ANALYTIC_CONTRACT'
    assert reader['sessions']==80 and reader['frames']==1964 and reader['complete_case_results_equal']==80
    assert reader['all_17_captured_input_contents_present']and reader['exact_11_binding_pins_locked']
    row=ledger[str((a.native/'report.json').resolve(strict=True))]
    assert {k:row[k]for k in('bytes','sha256')}==pin(native_raw)
    assert oracle['schema']==native['schema']=='heptatorch.complex-conj-physical.finite-capture.v1'
    assert oracle['backend']=='torch'and native['backend']=='native'
    assert oracle['status']==native['status']=='PASS'and oracle['failures']==native['failures']==[]
    assert oracle['cases']==oracle['cases_passed']==native['cases']==native['cases_passed']==64
    assert oracle['controls']==oracle['controls_passed']==0 and oracle['native_controls']==[]
    assert native['controls']==native['controls_passed']==16
    assert oracle['fixture_sha256']==native['fixture_sha256']==FIXTURE['sha256']
    assert oracle['policy_sha256']==native['policy_sha256']==POLICY['sha256']
    assert oracle['inputs_stable']and native['inputs_stable']
    assert oracle['oracle']['torch_version']=='2.15.0+cpu'
    assert oracle['oracle']['torch_git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
    assert oracle['oracle']['complete_installed_distribution_qualification']is False
    ids=[case['id']for case in fixture['cases']]
    assert [row['id']for row in oracle['observations']]==[row['id']for row in native['observations']]==ids
    differences=[];checks=0;details=[]
    def compare(identifier,location,left,right):
        nonlocal checks
        checks+=1
        if enc(left)!=enc(right):differences.append(dict(id=identifier,field=location,native=left,reference=right))
    for case,left,right in zip(fixture['cases'],native['observations'],oracle['observations'],strict=True):
        assert left['status']==right['status']=='PASS'and left['category']==right['category']==case['category']
        keys=['input_before','output','input_after','second_output']
        if case['category']=='complex':keys.append('after_input_release')
        n0=checks
        for key in keys:
            for field in FIELDS:compare(case['id'],key+'.'+field,left[key][field],right[key][field])
        for key in FLAGS:compare(case['id'],key,left[key],right[key])
        details.append(dict(id=case['id'],fields=checks-n0))
    assert checks==2720
    for name,row in inputs.items():
        path=Path(name);assert {k:getattr(path.stat(),k)for k in ATTRS}==row['physical']
        assert pin(path.read_bytes())=={k:row[k]for k in('bytes','sha256')}
    report=dict(schema='heptatorch.conj.recovered-torch64-comparison.v1',status='PASS'if not differences else'FAIL_DIFFERENCES',
        cases=64,fields_compared=checks,difference_count=len(differences),differences=differences,details=details,
        exact_raw_values=True,oracle=ORACLE,native_report=pin(native_raw),saved_reader_report=pin((a.reader/'report.json').read_bytes()),
        reference_report_recovered=True,complete_original_torch_capture_archive_present=False,
        reused_original_single_reference=True,new_torch_capture=False,native_execution=False,
        finite_report_parity_qualified=not differences,strict_installed_distribution_qualification=False,
        source33_qualified=False,original35_qualified=False,default_changed=False,inputs_physically_unchanged=True)
    (a.output/'complete-inputs.json').write_bytes(enc(inputs));(a.output/'report.json').write_bytes(enc(report))
    print(json.dumps({k:v for k,v in report.items()if k not in('details','differences')},sort_keys=True))
    return int(bool(differences))
if __name__=='__main__':raise SystemExit(main())
