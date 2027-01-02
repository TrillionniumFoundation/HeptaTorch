#!/usr/bin/env python3
"""Derive the complete MultiStepLR observer and original bounded supervisor."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent;P=R.parent/'linear-lr-v1/reference-controls-v1';O=R/'reference-controls-v1'
A=Path('/tmp/heptatorch-owner-multisteplr-reference24-v1')
SITE=Path('/tmp/heptatorch-fixed-torch215-site-local-v1/site');MANIFEST=SITE.parent/'LOCALIZED_SITE_MANIFEST.json'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 assert not A.exists();relations=[];plan=O/'PLAN24.json';spec=json.loads(plan.read_bytes());assert len(spec['cases'])==24 and spec['expected_stages']==204
 def derive(name,new,want,edits):
  raw=(P/name).read_bytes();assert(len(raw),pin(raw)['sha256'])==want;t=raw.decode()
  for x,y,n in edits:assert t.count(x)==n,(x,t.count(x));t=t.replace(x,y)
  rev=t
  for x,y,n in reversed(edits):assert rev.count(y)==n,(y,rev.count(y));rev=rev.replace(y,x)
  assert rev.encode()==raw;ast.parse(t);put(O/new,t.encode());relations.append(dict(original_path=str(P/name),candidate_path=str(O/new),original=pin(raw),candidate=pin(t.encode()),complete_original=raw.decode(),complete_candidate=t,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_forward_inverse_equal=True))
 meta=(R/'MILESTONE_METADATA.v1.py').read_text()
 actions="""                                elif name=='update_milestones':scheduler.milestones.update(make_milestones(op['milestones']))
                                elif name=='set_count':scheduler.milestones[scalar(op['key'])]=scalar(op['value'])
                                elif name=='milestones_alias':result=dict(type=type(scheduler.milestones).__name__,state_counter_alias=scheduler.state_dict()['milestones']is scheduler.milestones,has_step_size='step_size'in scheduler.state_dict())
"""
 derive('REFERENCE_LINEAR24.v1.py','REFERENCE_MULTISTEP24.v1.py',(13127,'015f170a78d001825d914a4f3ce1a19f63a1a7cf1ec549ea36328a7417b34816'),[
  ('from pathlib import Path\n','from pathlib import Path\nfrom collections import Counter\n',1),
  ('def main():',meta+'\ndef main():',1),
  ('heptatorch.native-linear-lr.twenty-four.actual-fixed-torch.v1','heptatorch.native-multistep-lr.twenty-four.actual-fixed-torch.v1',1),
  ("            if isinstance(x,dict):return dict(type='dict',items=[[encode(k),encode(v)]for k,v in x.items()])","            if isinstance(x,Counter):return dict(type='Counter',items=[[encode(k),encode(v)]for k,v in x.items()])\n            if isinstance(x,dict):return dict(type='dict',items=[[encode(k),encode(v)]for k,v in x.items()])",1),
  ("torch.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(case['start_factor']),end_factor=scalar(case['end_factor']),total_iters=scalar(case['total_iters']),last_epoch=case['last_epoch'])","torch.optim.lr_scheduler.MultiStepLR(opt,milestones=make_milestones(case['milestones']),gamma=scalar(case['gamma']),last_epoch=case['last_epoch'])",1),
  ("torch.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(op['start_factor']),end_factor=scalar(op['end_factor']),total_iters=scalar(op['total_iters']))","torch.optim.lr_scheduler.MultiStepLR(opt,milestones=make_milestones(op['milestones']),gamma=scalar(op['gamma']))",1),
  ('torch.optim.lr_scheduler.LinearLR(opt)','torch.optim.lr_scheduler.MultiStepLR(opt,milestones=[])',1),
  ("                                elif name=='replace_step':\n",actions+"                                elif name=='replace_step':\n",1),
  ('PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE','PASS_ACTUAL_FIXED_TORCH_MULTISTEP_REFERENCE',1)])
 derive('RUN_REFERENCE_LINEAR24_ONCE.v1.py','RUN_REFERENCE_MULTISTEP24_ONCE.v1.py',(4554,'f3722d09bf8c494f2cf09444060e3984f92028585649190198047f10f7299b86'),[
  ('heptatorch.native-linear-lr.twenty-four.reference-request.v1','heptatorch.native-multistep-lr.twenty-four.reference-request.v1',1),
  ('dict(cases=24,stages=166)','dict(cases=24,stages=204)',1),
  ('r.get("passed_cases")==24 and r.get("completed_stages")==166','r.get("passed_cases")==24 and r.get("completed_stages")==204',1)])
 hb=(P/'PROC_EXIT_PIPE_SUPERVISOR.v3.py').read_bytes();assert(len(hb),pin(hb)['sha256'])==(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0');put(O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',hb)
 original=json.loads((P/'REFERENCE_REQUEST.v1.json').read_bytes());q=dict(original);q['schema']='heptatorch.native-multistep-lr.twenty-four.reference-request.v1';q['cohort']=dict(cases=24,stages=204)
 worker=O/'REFERENCE_MULTISTEP24.v1.py';q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()))
 assert pin(MANIFEST.read_bytes())['sha256']=='d420dc19cb825ec7ee674bdfa4a3968e68ff968bfcef21776675b1a0a0d632f8'
 q['arguments']=['--site',str(SITE),'--manifest',str(MANIFEST),'--plan',str(plan),'--plan-sha256',pin(plan.read_bytes())['sha256'],'--output',str(A/'result')]
 q['worker_report_path']=str(A/'result/REPORT.json');q['expected_worker_status']='PASS_ACTUAL_FIXED_TORCH_MULTISTEP_REFERENCE'
 q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in(plan,MANIFEST,O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',O/'RUN_REFERENCE_MULTISTEP24_ONCE.v1.py')]
 put(O/'REFERENCE_REQUEST.v1.json',enc(q));put(O/'COMPLETE_REFERENCE_RELATION.json',enc(dict(schema='heptatorch.multisteplr.reference.complete-relation.v1',status='PASS_PREPARED_ONLY',relations=relations,original_request=original,candidate_request=q,original_snapshot_warning_error_and_resource_algorithms_unchanged=True,Counter_type_explicitly_preserved_in_observation=True,new_actions_only_legal_Counter_metadata=True,no_Torch_VM_native_execution=True)))
 print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=24,stages=204,request=pin(enc(q))),sort_keys=True))
if __name__=='__main__':main()
