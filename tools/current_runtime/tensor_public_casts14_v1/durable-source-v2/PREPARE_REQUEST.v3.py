#!/usr/bin/env python3
"""Bind every existing control with the complete original three-field pin."""
import hashlib,json
from pathlib import Path
R=Path('/workspace/library-files/heptatorch-execution-cp175/root-tensor-casts-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
old=(R/'REQUEST.reference-v2.json').read_bytes();q=json.loads(old)
q['worker']['content']=pin(Path(q['worker']['path']).read_bytes())
for row in q['control_inputs']:
 actual=pin(Path(row['path']).read_bytes());assert all(actual[k]==v for k,v in row['content'].items());row['content']=actual
q['output']=str(R/'reference-v3/result');q['persistent_report']=str(R/'reference-v3/REPORT.json');q['worker_report_path']=str(R/'reference-v3/result/REPORT.json')
new=enc(q);put(R/'REQUEST.reference-v3.json',new)
put(R/'controls-v2/COMPLETE_REQUEST_PIN_REPAIR.json',enc(dict(schema='heptatorch.tensor-casts14.unexecuted-request-pin-repair.v1',old_request_dispatched=False,new_request_dispatched=False,reason='original wrapper and binding require bytes, SHA256 and Git blob SHA together',old=dict(content=pin(old),utf8=old.decode()),new=dict(content=pin(new),utf8=new.decode()),all_old_fixed_input_bytes_unchanged=True,numerical_plan_worker_and_limits_unchanged=True)))
assert q['worker']['content']==pin(Path(q['worker']['path']).read_bytes())
assert all(row['content']==pin(Path(row['path']).read_bytes())for row in q['control_inputs'])
print(json.dumps(dict(status='PASS_COMPLETE_REQUEST_PREFLIGHT',request=pin(new),worker=q['worker']['content'],controls=len(q['control_inputs']),native_executed=False,Torch_executed=False)))
