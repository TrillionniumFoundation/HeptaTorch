#!/usr/bin/env python3
"""New execution identity with only the repaired client input binding changed."""
import ast,hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent;E=W/'exponential-lr-v1';P=E/'native-controls-v1';O=E/'native-controls-v2';C=E/'client-source-v2';A=E/'actual-native12-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 assert not O.exists()and not A.exists();O.mkdir()
 before=(P/'CHECK_NATIVE_EXPONENTIAL12.v1.py').read_bytes();assert(len(before),pin(before)['sha256'])==(21983,'aaf37982847d6ae0b96f725ce3156da869a7469a83c9f1db9894cfa2ff0fc14f');t=before.decode()
 old="OPTIM=(78466,'ba053534e8078366720e099fc01948b1dbdd6135581ced75d6e19b843d795e3b')";b=(C/'client/heptatorch/optim/__init__.py').read_bytes();new='OPTIM='+repr((len(b),pin(b)['sha256']));assert t.count(old)==1;after=t.replace(old,new);assert after.replace(new,old)==t
 ast.parse(after);worker=O/'CHECK_NATIVE_EXPONENTIAL12.v2.py';put(worker,after.encode())
 for n in('RUN_NATIVE_EXPONENTIAL12_ONCE.v1.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py'):put(O/n,(P/n).read_bytes())
 original=json.loads((P/'REQUEST.v1.json').read_bytes());q=dict(original);args=dict(zip(original['arguments'][::2],original['arguments'][1::2]));args.update({'--client':str(C/'client'),'--client-manifest':str(C/'MANIFEST.json'),'--client-manifest-sha256':pin((C/'MANIFEST.json').read_bytes())['sha256'],'--output':str(A/'result')})
 q['arguments']=[v for k,x in args.items()for v in(k,x)];q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()));q['worker_report_path']=str(A/'result/REPORT.json');q['control_inputs']=[]
 for item in original['control_inputs']:
  p=Path(item['path'])
  if p.parent==P:p=O/p.name
  elif p==E/'client-source-v1/MANIFEST.json':p=C/'MANIFEST.json'
  q['control_inputs'].append(dict(path=str(p),content=pin(p.read_bytes())))
 put(O/'REQUEST.v2.json',enc(q));put(O/'COMPLETE_NATIVE_CONTROL_RELATION.json',enc(dict(schema='heptatorch.exponential.native-client-order-rebinding.v2',status='PASS_PREPARED_ONLY',complete_worker_before=t,complete_worker_after=after,edits=[dict(before=old,after=new,occurrences=1)],whole_forward_inverse_equal=True,original_request=original,candidate_request=q,all_worker_functions_unchanged=True,whole_supervisor_and_helpers_unchanged=True,cohort_reference_limits_source_image_unchanged=True,new_Torch_VM_native_execution=False)))
 print(json.dumps(dict(status='PASS_PREPARED_ONLY',worker=pin(worker.read_bytes()),request=pin(enc(q))),sort_keys=True),flush=True)
if __name__=='__main__':main()
