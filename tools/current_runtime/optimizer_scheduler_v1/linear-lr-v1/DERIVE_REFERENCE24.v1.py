#!/usr/bin/env python3
"""Derive a new complete lawful LinearLR reference from the frozen Exponential observer."""
import ast,hashlib,json
from pathlib import Path
L=Path(__file__).resolve().parent
P=L.parent/'exponential-lr-v1/reference-controls-v1';O=L/'reference-controls-v1'
A=L/'actual-reference24-v1'
SITE=Path('/tmp/heptatorch-fixed-torch215-site-local-v1/site')
MANIFEST=SITE.parent/'LOCALIZED_SITE_MANIFEST.json'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 assert not A.exists();relations=[]
 def derive(old,new,want,edits):
  raw=(P/old).read_bytes();assert(len(raw),pin(raw)['sha256'])==want;t=raw.decode()
  for x,y,n in edits:assert t.count(x)==n,(x,t.count(x));t=t.replace(x,y)
  rev=t
  for x,y,n in reversed(edits):assert rev.count(y)==n;(rev:=rev.replace(y,x))
  assert rev.encode()==raw;ast.parse(t);put(O/new,t.encode());relations.append(dict(original_path=str(P/old),candidate_path=str(O/new),original=pin(raw),candidate=pin(t.encode()),complete_original=raw.decode(),complete_candidate=t,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_forward_inverse_equal=True))
 derive('REFERENCE_EXPONENTIAL12.v1.py','REFERENCE_LINEAR24.v1.py',(12746,'d52dc2fd37af6d2e2f22607ec4d6906c42bd83354d322be887bb00c6780d736a'),[
  ('87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352','d420dc19cb825ec7ee674bdfa4a3968e68ff968bfcef21776675b1a0a0d632f8',1),
  ("def scalar(v):\n    if v['type']=='int'","def scalar(v):\n    if v['type']=='bool':return v['value']\n    if v['type']=='int'",1),
  ('heptatorch.native-exponential-lr.twelve.actual-fixed-torch.v1','heptatorch.native-linear-lr.twenty-four.actual-fixed-torch.v1',1),
  ("len(plan['cases'])==12","len(plan['cases'])==24",1),("len(report['cases'])==12","len(report['cases'])==24",1),
  ("torch.optim.lr_scheduler.ExponentialLR(opt,gamma=scalar(case['gamma']),last_epoch=case['last_epoch'])","torch.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(case['start_factor']),end_factor=scalar(case['end_factor']),total_iters=scalar(case['total_iters']),last_epoch=case['last_epoch'])",1),
  ("torch.optim.lr_scheduler.ExponentialLR(opt,gamma=scalar(op['gamma']))","torch.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(op['start_factor']),end_factor=scalar(op['end_factor']),total_iters=scalar(op['total_iters']))",1),
  ('torch.optim.lr_scheduler.ExponentialLR(opt,gamma=0.1)','torch.optim.lr_scheduler.LinearLR(opt)',1),
  ('PASS_ACTUAL_FIXED_TORCH_EXPONENTIAL_REFERENCE','PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE',1),
  ("st=p.stat();need(not p.is_symlink()and st.st_size==want['bytes'],'regular installed role')","st=p.stat();need(not p.is_symlink()and st.st_size==want['bytes'],'regular installed role');need([str(st.st_dev),str(st.st_ino),str(st.st_mode),str(st.st_size),str(st.st_mtime_ns),str(st.st_ctime_ns)]==want['physical_decimal_strings'],'this new localized site physical identity')",1)])
 derive('RUN_REFERENCE_EXPONENTIAL12_ONCE.v1.py','RUN_REFERENCE_LINEAR24_ONCE.v1.py',(4554,'31919e6a9bd6772f9d9c5e7306d20fa0c4b06c772bfbd910d4590d89923b04af'),[
  ('heptatorch.native-exponential-lr.twelve.reference-request.v1','heptatorch.native-linear-lr.twenty-four.reference-request.v1',1),
  ('dict(cases=12,stages=105)','dict(cases=24,stages=166)',1),
  ('r.get("passed_cases")==12 and r.get("completed_stages")==105','r.get("passed_cases")==24 and r.get("completed_stages")==166',1)])
 hb=(P/'PROC_EXIT_PIPE_SUPERVISOR.v3.py').read_bytes();assert(len(hb),pin(hb)['sha256'])==(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0');put(O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',hb)
 old=json.loads((P/'REFERENCE_REQUEST.v1.json').read_bytes());q=dict(old);q['schema']='heptatorch.native-linear-lr.twenty-four.reference-request.v1';q['cohort']=dict(cases=24,stages=166)
 worker=O/'REFERENCE_LINEAR24.v1.py';plan=O/'PLAN24.json';q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()))
 assert pin(MANIFEST.read_bytes())['sha256']=='d420dc19cb825ec7ee674bdfa4a3968e68ff968bfcef21776675b1a0a0d632f8'
 q['arguments']=['--site',str(SITE),'--manifest',str(MANIFEST),'--plan',str(plan),'--plan-sha256',pin(plan.read_bytes())['sha256'],'--output',str(A/'result')]
 q['worker_report_path']=str(A/'result/REPORT.json');q['expected_worker_status']='PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE'
 q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in(plan,MANIFEST,O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',O/'RUN_REFERENCE_LINEAR24_ONCE.v1.py')]
 put(O/'REFERENCE_REQUEST.v1.json',enc(q));put(O/'COMPLETE_REFERENCE_RELATION.json',enc(dict(schema='heptatorch.linearlr.reference.complete-relation.v1',status='PASS_PREPARED_ONLY',relations=relations,original_request=old,candidate_request=q,original_snapshot_encoding_warning_error_order_unchanged=True,new_localized_site_identity_explicit=True,original_supervisor_unchanged=True,no_Torch_VM_native_execution=True)))
 print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=24,stages=166,request=pin(enc(q))),sort_keys=True))
if __name__=='__main__':main()
