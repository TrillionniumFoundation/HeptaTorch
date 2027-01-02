#!/usr/bin/env python3
"""Bind the fixed lawful24 reference to the completed LinearLR source/image and client."""
import ast,hashlib,json
from pathlib import Path
L=Path(__file__).resolve().parent;P=L.parent/'exponential-lr-v1/native-controls-v2';O=L/'native-controls-v1'
A=Path('/tmp/heptatorch-owner-linearlr-public24-v1');C=L/'client-source-v1';PLAN=L/'reference-controls-v1/PLAN24.json';R=L/'actual-reference24-v1/result/REPORT.json'
N=Path('/tmp/heptatorch-owner-linearlr-native-v1');S=Path('/tmp/heptatorch-owner-linearlr-recovery-source-v2/result/package');M=Path('/tmp/heptatorch-owner-linearlr-machine-v1/controls/result/REPORT.json');BIND=L/'native-binding-v1/NATIVE_IMAGE_BINDING.json'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def literal(p):b=p.read_bytes();return repr((len(b),pin(b)['sha256']))
def main():
 assert not O.exists()and not A.exists();ref=json.loads(R.read_bytes());term=json.loads((L/'actual-reference24-v1/TERMINAL.json').read_bytes())
 assert ref['status']=='PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE'and ref['completed_cases']==ref['passed_cases']==24 and ref['completed_stages']==166
 assert term['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and term['protocol_pass']and term['exit_code']==0
 assert json.loads(M.read_bytes())['imported_call_occurrences']==27453
 O.mkdir();relations=[]
 def derive(old,new,want,edits):
  raw=(P/old).read_bytes();assert(len(raw),pin(raw)['sha256'])==want;t=raw.decode()
  for x,y,n in edits:assert t.count(x)==n,(x,t.count(x));t=t.replace(x,y)
  rev=t
  for x,y,n in reversed(edits):assert rev.count(y)==n,(y,rev.count(y));rev=rev.replace(y,x)
  assert rev.encode()==raw;ast.parse(t);put(O/new,t.encode());relations.append(dict(original_path=str(P/old),candidate_path=str(O/new),original=pin(raw),candidate=pin(t.encode()),complete_original=raw.decode(),complete_candidate=t,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_forward_inverse_equal=True))
 old=(P/'CHECK_NATIVE_EXPONENTIAL12.v2.py').read_text();helper=(L/'AUDIT_LINEAR_FRAME.v1.py').read_text()
 def line(n):return next(x for x in old.splitlines()if x.startswith(n+'='))
 edits=[(line(n),n+'='+literal(p),1)for n,p in [('PLAN',PLAN),('REFERENCE',R),('IMAGE',N/'cold/heptatorch'),('RUNTIME',S/'source82/tools/current_runtime/source/runtime.hepta'),('SCHEDULER',C/'client/heptatorch/optim/lr_scheduler.py')]]
 edits += [
  ('Complete lawful ExponentialLR/SGD12 comparison: every arithmetic operation executes in HIA.','Complete lawful LinearLR/SGD24 comparison: every arithmetic operation executes in HIA.',1),
  ("def scalar(v):\n if v['type']=='int'","def scalar(v):\n if v['type']=='bool':return v['value']\n if v['type']=='int'",1),
  ('def audit_trace(P,path,row):',helper+'\ndef audit_trace(P,path,row):',1),
  ('   if op==61131:\n','   if op==61131 and w[1]==3:\n    schedules.append(audit_linear_frame(q,count,w,value,payload,i+1))\n   elif op==61131:\n',1),
  ("h.optim.lr_scheduler.ExponentialLR(opt,gamma=scalar(spec['gamma']),last_epoch=spec['last_epoch'])","h.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(spec['start_factor']),end_factor=scalar(spec['end_factor']),total_iters=scalar(spec['total_iters']),last_epoch=spec['last_epoch'])",1),
  ("h.optim.lr_scheduler.ExponentialLR(opt,gamma=scalar(op['gamma']))","h.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(op['start_factor']),end_factor=scalar(op['end_factor']),total_iters=scalar(op['total_iters']))",1),
  ('original complete native12 120-second wall bound','original complete native24 120-second wall bound',1),
  ('heptatorch.exponential-lr.actual-native-twelve.v1','heptatorch.linear-lr.actual-native-twenty-four.v1',1),
  ("machine['imported_call_occurrences']==27388","machine['imported_call_occurrences']==27453",1),
  ('PASS_ACTUAL_FIXED_TORCH_EXPONENTIAL_REFERENCE','PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE',1),
  ("reference['passed_cases']==12 and reference['completed_stages']==105","reference['passed_cases']==24 and reference['completed_stages']==166",1),
  ("len(reference['cases'])==12","len(reference['cases'])==24",1),
  ('PASS_ACTUAL_NATIVE_EXPONENTIAL_AND_SGD_FIXED_CASE','PASS_ACTUAL_NATIVE_LINEAR_AND_SGD_FIXED_CASE',2),
  ("report['completed_cases']==12 and report['completed_stages']==report['public53_successes']==105","report['completed_cases']==24 and report['completed_stages']==report['public53_successes']==166",1),
  ('PASS_ACTUAL_NATIVE_EXPONENTIAL12_ALL105_FIXED_TORCH_STAGES','PASS_ACTUAL_NATIVE_LINEAR24_ALL166_FIXED_TORCH_STAGES',2),
  ('FAIL_ACTUAL_NATIVE_EXPONENTIAL12','FAIL_ACTUAL_NATIVE_LINEAR24',1)]
 derive('CHECK_NATIVE_EXPONENTIAL12.v2.py','CHECK_NATIVE_LINEAR24.v1.py',(21984,'8fe5b4d079832dc30e73fbf3b77bb2bafdb21a67643c8000a8a50b339ff1f6cc'),edits)
 derive('RUN_NATIVE_EXPONENTIAL12_ONCE.v1.py','RUN_NATIVE_LINEAR24_ONCE.v1.py',(4555,'9a65feee465fc34de84c4a9cfedd98adee8304fdb5f6f29afbe9056bdde69294'),[
  ('heptatorch.native-exponential-lr.twelve.native-request.v1','heptatorch.native-linear-lr.twenty-four.native-request.v1',1),
  ('dict(cases=12,stages=105)','dict(cases=24,stages=166)',1),
  ('r.get("passed_cases")==12 and r.get("completed_stages")==105','r.get("passed_cases")==24 and r.get("completed_stages")==166',1)])
 for name,want in [('PROC_EXIT_PIPE_SUPERVISOR.v3.py',(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')),('PROC_EXIT_NATIVE_HELPERS.v2.py',(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'))]:
  b=(P/name).read_bytes();assert(len(b),pin(b)['sha256'])==want;put(O/name,b)
 original=json.loads((P/'REQUEST.v2.json').read_bytes());q=dict(original);q['schema']='heptatorch.native-linear-lr.twenty-four.native-request.v1';q['cohort']=dict(cases=24,stages=166);worker=O/'CHECK_NATIVE_LINEAR24.v1.py';q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()))
 args=dict(zip(original['arguments'][::2],original['arguments'][1::2]));args.update({'--client':str(C/'client'),'--client-manifest':str(C/'MANIFEST.json'),'--client-manifest-sha256':pin((C/'MANIFEST.json').read_bytes())['sha256'],'--image':str(N/'cold/heptatorch'),'--binding':str(BIND),'--binding-sha256':pin(BIND.read_bytes())['sha256'],'--machine-report':str(M),'--machine-sha256':pin(M.read_bytes())['sha256'],'--plan':str(PLAN),'--reference':str(R),'--output':str(A/'result')})
 q['arguments']=[v for k,x in args.items()for v in(k,x)];q['worker_report_path']=str(A/'result/REPORT.json');q['expected_worker_status']='PASS_ACTUAL_NATIVE_LINEAR24_ALL166_FIXED_TORCH_STAGES'
 controls=[O/'RUN_NATIVE_LINEAR24_ONCE.v1.py',O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',O/'PROC_EXIT_NATIVE_HELPERS.v2.py',PLAN,R,BIND,M,C/'MANIFEST.json'];q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in controls]
 put(O/'REQUEST.v1.json',enc(q));put(O/'COMPLETE_NATIVE_CONTROL_RELATION.json',enc(dict(schema='heptatorch.linearlr.native24.complete-control-relation.v1',status='PASS_PREPARED_ONLY',relations=relations,original_request=original,candidate_request=q,new_typed_v3_frame_auditor=pin(helper.encode()),old_v2_frame_validation_unchanged=True,all_snapshot_difference_lifetime_cleanup_and_resource_algorithms_preserved=True,no_new_native_Torch_VM_execution=True)))
 print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=24,stages=166,worker=pin(worker.read_bytes()),request=pin(enc(q))),sort_keys=True))
if __name__=='__main__':main()
