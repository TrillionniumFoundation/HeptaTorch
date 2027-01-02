#!/usr/bin/env python3
"""Exact control-only derivative of the previous full reference observer."""
import ast,hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent
P=W/'float-gamma-multigroup-v1';O=W/'exponential-lr-v1/reference-controls-v1';A=W/'exponential-lr-v1/actual-reference12-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 assert not A.exists();relations=[]
 def derive(old,new,want,edits):
  b=(P/old).read_bytes();assert(len(b),pin(b)['sha256'])==want;t=b.decode()
  for x,y,n in edits:assert t.count(x)==n;t=t.replace(x,y)
  v=t
  for x,y,n in reversed(edits):assert v.count(y)==n;v=v.replace(y,x)
  assert v.encode()==b;ast.parse(t);put(O/new,t.encode())
  relations.append(dict(original_path=str(P/old),candidate_path=str(O/new),original=pin(b),candidate=pin(t.encode()),complete_original=b.decode(),complete_candidate=t,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_forward_inverse_equal=True))
 derive('REFERENCE_FLOAT_GAMMA8.v1.py','REFERENCE_EXPONENTIAL12.v1.py',(12757,'4bb76fa18cc5b78ad5e1cab206fe05a41c54901367f763c99c89a786cbfae46d'),[
  ('heptatorch.native-steplr.float-gamma-eight.actual-fixed-torch.v1','heptatorch.native-exponential-lr.twelve.actual-fixed-torch.v1',1),
  ("len(plan['cases'])==8","len(plan['cases'])==12",1),("len(report['cases'])==8","len(report['cases'])==12",1),
  ("torch.optim.lr_scheduler.StepLR(opt,case['step_size'],gamma=scalar(case['gamma']),last_epoch=case['last_epoch'])","torch.optim.lr_scheduler.ExponentialLR(opt,gamma=scalar(case['gamma']),last_epoch=case['last_epoch'])",1),
  ("torch.optim.lr_scheduler.StepLR(opt,op['step_size'],gamma=scalar(op['gamma']))","torch.optim.lr_scheduler.ExponentialLR(opt,gamma=scalar(op['gamma']))",1),
  ('torch.optim.lr_scheduler.StepLR(opt,2,gamma=0.1)','torch.optim.lr_scheduler.ExponentialLR(opt,gamma=0.1)',1),
  ('PASS_ACTUAL_FIXED_TORCH_STEPLR_REFERENCE','PASS_ACTUAL_FIXED_TORCH_EXPONENTIAL_REFERENCE',1)])
 derive('RUN_REFERENCE_FLOAT_GAMMA8_ONCE.v1.py','RUN_REFERENCE_EXPONENTIAL12_ONCE.v1.py',(4553,'17bff5a5b5bb0546a72d14c810a22180cd8346ffbca49d1fcb983d147d7e1356'),[
  ('heptatorch.native-steplr.float-gamma-eight.reference-request.v1','heptatorch.native-exponential-lr.twelve.reference-request.v1',1),
  ('dict(cases=8,stages=81)','dict(cases=12,stages=105)',1),
  ('r.get("passed_cases")==8 and r.get("completed_stages")==81','r.get("passed_cases")==12 and r.get("completed_stages")==105',1)])
 helper=P/'PROC_EXIT_PIPE_SUPERVISOR.v3.py';hb=helper.read_bytes();assert(len(hb),pin(hb)['sha256'])==(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0');put(O/helper.name,hb)
 old=json.loads((P/'REFERENCE_REQUEST.v1.json').read_bytes());q=dict(old);q['schema']='heptatorch.native-exponential-lr.twelve.reference-request.v1';q['cohort']=dict(cases=12,stages=105)
 worker=O/'REFERENCE_EXPONENTIAL12.v1.py';plan=O/'PLAN12.json';q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()))
 q['arguments']=['--site',old['arguments'][1],'--manifest',old['arguments'][3],'--plan',str(plan),'--plan-sha256',pin(plan.read_bytes())['sha256'],'--output',str(A/'result')]
 q['worker_report_path']=str(A/'result/REPORT.json');q['expected_worker_status']='PASS_ACTUAL_FIXED_TORCH_EXPONENTIAL_REFERENCE'
 q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in(plan,Path(old['arguments'][3]),O/helper.name,O/'RUN_REFERENCE_EXPONENTIAL12_ONCE.v1.py')]
 put(O/'REFERENCE_REQUEST.v1.json',enc(q));put(O/'COMPLETE_REFERENCE_RELATION.json',enc(dict(schema='heptatorch.exponential.reference.complete-relation.v1',status='PASS_PREPARED_ONLY',relations=relations,original_request=old,candidate_request=q,all_snapshot_site_hash_and_supervision_algorithms_unchanged=True,no_Torch_VM_native_execution=True)))
 print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=12,stages=105,request=pin(enc(q))),sort_keys=True))
if __name__=='__main__':main()
