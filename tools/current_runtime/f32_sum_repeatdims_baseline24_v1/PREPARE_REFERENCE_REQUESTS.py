#!/usr/bin/env python3
"""Bind the frozen new finite cases to the newly restored fixed reference site."""
import hashlib,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
C=ROOT/'prepared-v1'
SITE=Path('/tmp/heptatorch-fixed-torch215-repeat-sum-local-v3')
OUT=Path('/tmp/heptatorch-precision-f32-repeatdims-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def item(p):return dict(path=str(p),content=pin(p.read_bytes()))
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 p=C/'PLAN24.json';raw=p.read_bytes();assert pin(raw)==dict(bytes=25156,sha256='63ab9c82e06e09ed3afa5be6accd36c95b02f0a8245cefa976c5582e497db84b',git_blob_sha='219ed85fd1833be4e3f1cd6e31398ec09b546067');plan=json.loads(raw)
 m=SITE/'LOCALIZED_SITE_MANIFEST.json';mb=m.read_bytes();assert pin(mb)==dict(bytes=5811588,sha256='0c90a765d3f167be92e2aff152ccac3956e9f0502df4707fefbb4b52242558d9',git_blob_sha='f26e8a2a5f8661a9a4be9b1b40d7449cb458c0a0')
 assert json.loads((ROOT/'site-localization-v3/TERMINAL.json').read_bytes())['status']=='PASS_COMPLETE_NEW_PHYSICAL_SITE'
 controls=[item(C/n)for n in ['SUM_COMMON.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py','RUN_REPEAT_SUM24_ONCE.v1.py','PLAN24.json']]+[item(m)]
 rows=[]
 for name in ['rank3','rank4']:
  persistent=ROOT/('reference-'+name+'-v1');persistent.mkdir(exist_ok=False)
  result=OUT/('reference-'+name+'-v1')/'result';assert not result.exists();q=dict(schema='heptatorch.D7.repeat-dimension-sum.once-request.v1',kind='reference',cohort_name=name,cohort=dict(cases=12,stages=36),limits=plan['limits'],no_old_identity_replayed=True,ordinary_public_API_only=True,plan=item(p),site=str(SITE/'site'),site_manifest=item(m),worker=item(C/'CHECK_REPEAT_SUM24.v1.py'),control_inputs=controls,output=str(result),persistent_report=str(persistent/'REPORT.json'),worker_report_path=str(result/'REPORT.json'),expected_worker_status='PASS_COMPLETE_FIXED_TORCH_SUM_COHORT')
  dst=ROOT/('reference-'+name+'-v1.REQUEST.json');b=enc(q);put(dst,b);rows.append(dict(request=item(dst),process=str(persistent/'process')))
 put(ROOT/'REFERENCE_REQUEST_INDEX.json',enc(rows));print(json.dumps(rows,sort_keys=True),flush=True)
if __name__=='__main__':main()
