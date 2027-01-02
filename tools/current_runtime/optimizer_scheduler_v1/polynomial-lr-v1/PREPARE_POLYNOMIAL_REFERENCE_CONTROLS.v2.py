#!/usr/bin/env python3
"""Bind the exact original full-site reference observer to new PolynomialLR cases."""
import ast,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;C=P/'reference-controls-v2'
B=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/constant-lr-v1/reference-controls-v1')
T=Path('/tmp/heptatorch-fixed-torch215-polynomial-local-v1')
MANIFEST_SHA='9008a6d502d2301f2f9064a9721575c2a764b0cce349c9a6f474810c272cf967'
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    with p.open('xb')as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b;return pin(b)
def derive(s,edits):
    old=s;rows=[]
    for a,b in edits:
        count=s.count(a);assert count>0;s=s.replace(a,b);rows.append(dict(before=a,after=b,occurrences=count))
    v=s
    for r in reversed(rows):assert v.count(r['after'])==r['occurrences'];v=v.replace(r['after'],r['before'])
    assert v==old;ast.parse(s);return s,dict(before=old,after=s,edits=rows,complete_inverse_equal=True)
def main():
    assert not C.exists();C.mkdir();put(C/'PLAN24.json',(P/'reference-controls-v1/PLAN24.json').read_bytes())
    plan_raw=(C/'PLAN24.json').read_bytes();plan=json.loads(plan_raw);assert pin(plan_raw)['sha256']=='1360e1829c277d1c4bbe31aa457549752e740e37e6c37192c80c90adc6f2e910';assert len(plan['cases'])==24 and plan['expected_stages']==199 and plan['power_cases']==[]
    wb=(B/'REFERENCE_CONSTANT24.v1.py').read_bytes();ob=(B/'RUN_REFERENCE_CONSTANT24_ONCE.v1.py').read_bytes();sb=(B/'PROC_EXIT_PIPE_SUPERVISOR.v3.py').read_bytes()
    assert pin(wb)['sha256']=='39636a50f1c77d639e7e717b45c5cfceb05d735d96cf398152ceac2fe2ba0d21'
    assert pin(ob)['sha256']=='aba276b00ec5fa80a4ade6552caccb8dd442b5065044ccf4750ac2029f68eb89'
    assert pin(sb)==dict(bytes=15445,sha256='26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0',git_blob_sha='2669a64343eb0250bd0f12b32675a33fb62853d5')
    worker,wr=derive(wb.decode(),[('ConstantLR','PolynomialLR'),('native-constant-lr','native-polynomial-lr'),('CONSTANT_REFERENCE','POLYNOMIAL_REFERENCE'),("factor=scalar(case['factor'])","power=scalar(case['power'])"),("name=='set_factor':scheduler.factor=scalar(op['value'])","name=='set_power':scheduler.power=scalar(op['value'])"),("factor=scalar(op['factor'])","power=scalar(op['power'])"),('96f797a10f414d8078121dcf9fb6ddb31a54fe5633f1f2bb1d62a4e8cd47cf26',MANIFEST_SHA)])
    outer,orel=derive(ob.decode(),[('ConstantLR','PolynomialLR'),('native-constant-lr','native-polynomial-lr'),('stages=183','stages=199'),('==183','==199')])
    w=C/'REFERENCE_POLYNOMIAL24.v1.py';o=C/'RUN_REFERENCE_POLYNOMIAL24_ONCE.v1.py';s=C/'PROC_EXIT_PIPE_SUPERVISOR.v3.py';put(w,worker.encode());put(o,outer.encode());put(s,sb)
    manifest=T/'LOCALIZED_SITE_MANIFEST.json';mr=manifest.read_bytes();assert pin(mr)['sha256']==MANIFEST_SHA and len(mr)==5805911
    out=P/'actual-reference24-v1'/'result'
    q=dict(schema='heptatorch.native-polynomial-lr.twenty-four.reference-request.v1',kind='reference',cohort=dict(cases=24,stages=199),limits=LIMITS,worker=dict(path=str(w),content=pin(worker.encode())),control_inputs=[dict(path=str(x),content=pin(x.read_bytes()))for x in(C/'PLAN24.json',manifest,s,o)],arguments=['--site',str(T/'site'),'--manifest',str(manifest),'--plan',str(C/'PLAN24.json'),'--plan-sha256',pin(plan_raw)['sha256'],'--output',str(out)],worker_report_path=str(out/'REPORT.json'),expected_worker_status='PASS_ACTUAL_FIXED_TORCH_POLYNOMIAL_REFERENCE')
    qp=put(C/'REFERENCE_REQUEST.v1.json',enc(q));rp=put(C/'COMPLETE_REFERENCE_RELATION.json',enc(dict(schema='heptatorch.polynomiallr.original-reference-observer-inverse.v1',worker=wr,outer=orel,supervisor_before=pin(sb),supervisor_after=pin(sb),site_before_after_full_read_and_all_observers_unchanged=True,original90_120_150_2GiB_unchanged=True,new_plan=pin(plan_raw),request=qp,Torch_native_executed=False)))
    print(json.dumps(dict(status='PASS_PREPARED_ONLY',worker=pin(worker.encode()),outer=pin(outer.encode()),plan=pin(plan_raw),request=qp,complete_relation=rp),sort_keys=True))
if __name__=='__main__':main()
