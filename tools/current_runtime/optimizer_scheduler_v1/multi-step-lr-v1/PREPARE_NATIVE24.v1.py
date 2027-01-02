#!/usr/bin/env python3
"""Bind MultiStepLR's new client and reference to the exact unchanged native image."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent;L=R.parent/'linear-lr-v1';P=L/'native-controls-v1';O=R/'native-controls-v1'
A=Path('/tmp/heptatorch-owner-multisteplr-public24-v1');REF=Path('/tmp/heptatorch-owner-multisteplr-reference24-v1');C=R/'client-source-v1';PLAN=R/'reference-controls-v1/PLAN24.json'
N=Path('/tmp/heptatorch-owner-linearlr-native-v1');M=Path('/tmp/heptatorch-owner-linearlr-machine-v1/controls/result/REPORT.json');BIND=L/'native-binding-v1/NATIVE_IMAGE_BINDING.json'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def literal(p):b=p.read_bytes();return repr((len(b),pin(b)['sha256']))
def main():
 assert not O.exists()and not A.exists();ref=json.loads((REF/'result/REPORT.json').read_bytes());term=json.loads((REF/'TERMINAL.json').read_bytes())
 assert ref['status']=='PASS_ACTUAL_FIXED_TORCH_MULTISTEP_REFERENCE'and ref['completed_cases']==ref['passed_cases']==24 and ref['completed_stages']==204
 assert term['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and term['protocol_pass']and term['exit_code']==0
 assert json.loads(M.read_bytes())['imported_call_occurrences']==27453
 O.mkdir();relations=[]
 def derive(old,new,want,edits):
  raw=(P/old).read_bytes();assert(len(raw),pin(raw)['sha256'])==want;t=raw.decode()
  for x,y,n in edits:assert t.count(x)==n,(x,t.count(x));t=t.replace(x,y)
  rev=t
  for x,y,n in reversed(edits):assert rev.count(y)==n,(y,rev.count(y));rev=rev.replace(y,x)
  assert rev.encode()==raw;ast.parse(t);put(O/new,t.encode());relations.append(dict(original_path=str(P/old),candidate_path=str(O/new),original=pin(raw),candidate=pin(t.encode()),complete_original=raw.decode(),complete_candidate=t,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_forward_inverse_equal=True))
 old=(P/'CHECK_NATIVE_LINEAR24.v1.py').read_text();meta=(R/'MILESTONE_METADATA.v1.py').read_text()
 def line(n):return next(x for x in old.splitlines()if x.startswith(n+'='))
 edits=[(line(n),n+'='+literal(p),1)for n,p in [('PLAN',PLAN),('REFERENCE',REF/'result/REPORT.json'),('SCHEDULER',C/'client/heptatorch/optim/lr_scheduler.py')]]
 actions="""      elif name=='update_milestones':scheduler.milestones.update(make_milestones(op['milestones']))
      elif name=='set_count':scheduler.milestones[scalar(op['key'])]=scalar(op['value'])
      elif name=='milestones_alias':result=dict(type=type(scheduler.milestones).__name__,state_counter_alias=scheduler.state_dict()['milestones']is scheduler.milestones,has_step_size='step_size'in scheduler.state_dict())
"""
 edits += [
  ('from pathlib import Path\n','from pathlib import Path\nfrom collections import Counter\n',1),
  ('def audit_linear_frame(',meta+'\ndef audit_linear_frame(',1),
  ('Complete lawful LinearLR/SGD24 comparison: every arithmetic operation executes in HIA.','Complete lawful MultiStepLR/SGD24 comparison: every arithmetic operation executes in HIA.',1),
  ("   if isinstance(x,dict):return dict(type='dict',items=[[encode(k),encode(v)]for k,v in x.items()])","   if isinstance(x,Counter):return dict(type='Counter',items=[[encode(k),encode(v)]for k,v in x.items()])\n   if isinstance(x,dict):return dict(type='dict',items=[[encode(k),encode(v)]for k,v in x.items()])",1),
  ("h.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(spec['start_factor']),end_factor=scalar(spec['end_factor']),total_iters=scalar(spec['total_iters']),last_epoch=spec['last_epoch'])","h.optim.lr_scheduler.MultiStepLR(opt,milestones=make_milestones(spec['milestones']),gamma=scalar(spec['gamma']),last_epoch=spec['last_epoch'])",1),
  ("h.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(op['start_factor']),end_factor=scalar(op['end_factor']),total_iters=scalar(op['total_iters']))","h.optim.lr_scheduler.MultiStepLR(opt,milestones=make_milestones(op['milestones']),gamma=scalar(op['gamma']))",1),
  ("      elif name=='replace_step':\n",actions+"      elif name=='replace_step':\n",1),
  ('heptatorch.linear-lr.actual-native-twenty-four.v1','heptatorch.multistep-lr.actual-native-twenty-four.v1',1),
  ('PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE','PASS_ACTUAL_FIXED_TORCH_MULTISTEP_REFERENCE',1),
  ("reference['completed_stages']==166","reference['completed_stages']==204",1),
  ('PASS_ACTUAL_NATIVE_LINEAR_AND_SGD_FIXED_CASE','PASS_ACTUAL_NATIVE_MULTISTEP_AND_SGD_FIXED_CASE',2),
  ("report['completed_stages']==report['public53_successes']==166","report['completed_stages']==report['public53_successes']==204",1),
  ('PASS_ACTUAL_NATIVE_LINEAR24_ALL166_FIXED_TORCH_STAGES','PASS_ACTUAL_NATIVE_MULTISTEP24_ALL204_FIXED_TORCH_STAGES',2),
  ('FAIL_ACTUAL_NATIVE_LINEAR24','FAIL_ACTUAL_NATIVE_MULTISTEP24',1)]
 derive('CHECK_NATIVE_LINEAR24.v1.py','CHECK_NATIVE_MULTISTEP24.v1.py',(23950,'c47968790a28bcdf1a5e5a9fdb1d8129aacf23c0cc0dcc7d8ac4acc4785f143e'),edits)
 outer=(P/'RUN_NATIVE_LINEAR24_ONCE.v1.py').read_bytes()
 derive('RUN_NATIVE_LINEAR24_ONCE.v1.py','RUN_NATIVE_MULTISTEP24_ONCE.v1.py',(len(outer),pin(outer)['sha256']),[
  ('heptatorch.native-linear-lr.twenty-four.native-request.v1','heptatorch.native-multistep-lr.twenty-four.native-request.v1',1),
  ('dict(cases=24,stages=166)','dict(cases=24,stages=204)',1),
  ('r.get("passed_cases")==24 and r.get("completed_stages")==166','r.get("passed_cases")==24 and r.get("completed_stages")==204',1)])
 assert pin(outer)['git_blob_sha']=='274cfbfa22687a37e7f23a30432250d4b941e6dd'
 for name,want in [('PROC_EXIT_PIPE_SUPERVISOR.v3.py',(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')),('PROC_EXIT_NATIVE_HELPERS.v2.py',(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'))]:
  b=(P/name).read_bytes();assert(len(b),pin(b)['sha256'])==want;put(O/name,b)
 original=json.loads((P/'REQUEST.v1.json').read_bytes());q=dict(original);q['schema']='heptatorch.native-multistep-lr.twenty-four.native-request.v1';q['cohort']=dict(cases=24,stages=204)
 worker=O/'CHECK_NATIVE_MULTISTEP24.v1.py';q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()))
 args=dict(zip(original['arguments'][::2],original['arguments'][1::2]));args.update({'--client':str(C/'client'),'--client-manifest':str(C/'MANIFEST.json'),'--client-manifest-sha256':pin((C/'MANIFEST.json').read_bytes())['sha256'],'--plan':str(PLAN),'--reference':str(REF/'result/REPORT.json'),'--output':str(A/'result')})
 q['arguments']=[v for k,x in args.items()for v in(k,x)];q['worker_report_path']=str(A/'result/REPORT.json');q['expected_worker_status']='PASS_ACTUAL_NATIVE_MULTISTEP24_ALL204_FIXED_TORCH_STAGES'
 controls=[O/'RUN_NATIVE_MULTISTEP24_ONCE.v1.py',O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',O/'PROC_EXIT_NATIVE_HELPERS.v2.py',PLAN,REF/'result/REPORT.json',BIND,M,C/'MANIFEST.json'];q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in controls]
 put(O/'REQUEST.v1.json',enc(q));put(O/'COMPLETE_NATIVE_CONTROL_RELATION.json',enc(dict(schema='heptatorch.multisteplr.native24.complete-control-relation.v1',status='PASS_PREPARED_ONLY',relations=relations,original_request=original,candidate_request=q,original_image_runtime_all64_caps_and_machine_binding_unchanged=True,all_original_frame_readers_unchanged=True,all_original_snapshot_difference_lifetime_cleanup_and_resource_algorithms_preserved=True,Counter_type_preserved_in_new_observation=True,no_new_native_Torch_VM_execution=True)))
 print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=24,stages=204,worker=pin(worker.read_bytes()),request=pin(enc(q))),sort_keys=True))
if __name__=='__main__':main()
