#!/usr/bin/env python3
"""Bind the new ExponentialLR public cohort to unchanged complete v6 HIA."""
import ast,hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent
P=W/'float-gamma-multigroup-v1/native-controls-v1';E=W/'exponential-lr-v1';O=E/'native-controls-v1';A=E/'actual-native12-v1';C=E/'client-source-v1';R=E/'actual-reference12-v1/result/REPORT.json';PLAN=E/'reference-controls-v1/PLAN12.json'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def tuple_literal(p):b=p.read_bytes();return repr((len(b),pin(b)['sha256']))
def main():
 assert not O.exists()and not A.exists()
 ref=json.loads(R.read_bytes());term=json.loads((E/'actual-reference12-v1/TERMINAL.json').read_bytes())
 assert ref['status']=='PASS_ACTUAL_FIXED_TORCH_EXPONENTIAL_REFERENCE'and ref['completed_cases']==ref['passed_cases']==12 and ref['completed_stages']==105
 assert term['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and term['protocol_pass']and term['exit_code']==0
 O.mkdir();relations=[]
 def derive(old,new,want,edits):
  b=(P/old).read_bytes();assert(len(b),pin(b)['sha256'])==want;t=b.decode()
  for x,y,n in edits:assert t.count(x)==n,x;t=t.replace(x,y)
  v=t
  for x,y,n in reversed(edits):assert v.count(y)==n,y;v=v.replace(y,x)
  assert v.encode()==b;ast.parse(t);put(O/new,t.encode());relations.append(dict(original_path=str(P/old),candidate_path=str(O/new),original=pin(b),candidate=pin(t.encode()),complete_original=b.decode(),complete_candidate=t,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_forward_inverse_equal=True))
 old=(P/'CHECK_NATIVE_STEPLR8.v2.py').read_text()
 def line(name):return next(x for x in old.splitlines()if x.startswith(name+'='))
 edits=[
  (line('PLAN'),'PLAN='+tuple_literal(PLAN),1),(line('REFERENCE'),'REFERENCE='+tuple_literal(R),1),
  (line('SCHEDULER'),'SCHEDULER='+tuple_literal(C/'client/heptatorch/optim/lr_scheduler.py'),1),
  ('Complete lawful StepLR/SGD8 comparison: every arithmetic operation executes in HIA.','Complete lawful ExponentialLR/SGD12 comparison: every arithmetic operation executes in HIA.',1),
  ("h.optim.lr_scheduler.StepLR(opt,spec['step_size'],gamma=scalar(spec['gamma']),last_epoch=spec['last_epoch'])","h.optim.lr_scheduler.ExponentialLR(opt,gamma=scalar(spec['gamma']),last_epoch=spec['last_epoch'])",1),
  ("h.optim.lr_scheduler.StepLR(opt,op['step_size'],gamma=scalar(op['gamma']))","h.optim.lr_scheduler.ExponentialLR(opt,gamma=scalar(op['gamma']))",1),
  ('original complete native8 120-second wall bound','original complete native12 120-second wall bound',1),
  ('heptatorch.steplr.actual-native-float-gamma8.v1','heptatorch.exponential-lr.actual-native-twelve.v1',1),
  ('PASS_ACTUAL_FIXED_TORCH_STEPLR_REFERENCE','PASS_ACTUAL_FIXED_TORCH_EXPONENTIAL_REFERENCE',1),
  ("reference['passed_cases']==8 and reference['completed_stages']==81","reference['passed_cases']==12 and reference['completed_stages']==105",1),
  ("len(reference['cases'])==8","len(reference['cases'])==12",1),
  ('PASS_ACTUAL_NATIVE_STEPLR_AND_SGD_FIXED_CASE','PASS_ACTUAL_NATIVE_EXPONENTIAL_AND_SGD_FIXED_CASE',2),
  ("report['completed_cases']==8 and report['completed_stages']==report['public53_successes']==81","report['completed_cases']==12 and report['completed_stages']==report['public53_successes']==105",1),
  ('PASS_ACTUAL_NATIVE_STEPLR8_ALL81_FIXED_TORCH_STAGES','PASS_ACTUAL_NATIVE_EXPONENTIAL12_ALL105_FIXED_TORCH_STAGES',2),
  ('FAIL_ACTUAL_NATIVE_STEPLR8','FAIL_ACTUAL_NATIVE_EXPONENTIAL12',1)]
 derive('CHECK_NATIVE_STEPLR8.v2.py','CHECK_NATIVE_EXPONENTIAL12.v1.py',(21948,'bcebe1047b544b3dd513a5c36f7522c7e94f4d71a2a82c44930b649480a95989'),edits)
 derive('RUN_NATIVE_STEPLR8_ONCE.v1.py','RUN_NATIVE_EXPONENTIAL12_ONCE.v1.py',(4554,'44ed2339d4762c48a163a0d8392fcbec27d53b3466f71f73368b1599a2e878e7'),[
  ('heptatorch.native-steplr.float-gamma-eight.native-request.v1','heptatorch.native-exponential-lr.twelve.native-request.v1',1),
  ('dict(cases=8,stages=81)','dict(cases=12,stages=105)',1),
  ('r.get("passed_cases")==8 and r.get("completed_stages")==81','r.get("passed_cases")==12 and r.get("completed_stages")==105',1)])
 for n,want in [('PROC_EXIT_PIPE_SUPERVISOR.v3.py',(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')),('PROC_EXIT_NATIVE_HELPERS.v2.py',(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'))]:
  b=(P/n).read_bytes();assert(len(b),pin(b)['sha256'])==want;put(O/n,b)
 original=json.loads((P/'REQUEST.v1.json').read_bytes());q=dict(original)
 q['schema']='heptatorch.native-exponential-lr.twelve.native-request.v1';q['cohort']=dict(cases=12,stages=105);worker=O/'CHECK_NATIVE_EXPONENTIAL12.v1.py';q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()))
 argv=dict(zip(original['arguments'][::2],original['arguments'][1::2]));argv.update({'--client':str(C/'client'),'--client-manifest':str(C/'MANIFEST.json'),'--client-manifest-sha256':pin((C/'MANIFEST.json').read_bytes())['sha256'],'--plan':str(PLAN),'--reference':str(R),'--output':str(A/'result')})
 q['arguments']=[s for k,v in argv.items()for s in(k,v)];q['worker_report_path']=str(A/'result/REPORT.json');q['expected_worker_status']='PASS_ACTUAL_NATIVE_EXPONENTIAL12_ALL105_FIXED_TORCH_STAGES'
 controls=[O/'RUN_NATIVE_EXPONENTIAL12_ONCE.v1.py',O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',O/'PROC_EXIT_NATIVE_HELPERS.v2.py',PLAN,R,Path(argv['--binding']),Path(argv['--machine-report']),C/'MANIFEST.json']
 q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in controls]
 put(O/'REQUEST.v1.json',enc(q));put(O/'COMPLETE_NATIVE_CONTROL_RELATION.json',enc(dict(schema='heptatorch.exponential.native.complete-control-relation.v1',status='PASS_PREPARED_ONLY',relations=relations,original_request=original,candidate_request=q,original_v6_image_and_all_source_unchanged=True,original_full_input_binding_checks_preserved=True,complete_81_original_comparator_and_wire_algorithms_preserved=True,new_native_Torch_VM_execution=False)))
 print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=12,stages=105,worker=pin(worker.read_bytes()),request=pin(enc(q))),sort_keys=True),flush=True)
if __name__=='__main__':main()
