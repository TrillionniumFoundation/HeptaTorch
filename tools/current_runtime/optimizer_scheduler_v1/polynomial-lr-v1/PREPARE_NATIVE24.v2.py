#!/usr/bin/env python3
"""Prepare the unchanged complete public observer for PolynomialLR24 and the new exact image."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'owner/optimizer-scheduler-v1/polynomial-lr-v1'
OLD=B/'owner/optimizer-scheduler-v1/constant-lr-v1/native-controls-v1'
O=D/'native-controls-v2';A=D/'actual-native24-v2'
S=D/'dispatch-source-v2/result/package';N=D/'native8c1a9eb3-v2/result'
PLAN=D/'threaded-reference24-v3/controls/PLAN24.json'
REF=D/'threaded-reference24-v3/result/REPORT.json'
REF_TERMINAL=D/'threaded-reference24-v3/process/TERMINAL.json'
M=D/'machine8c1a9eb3-v2/controls/result/REPORT.json'
BIND=D/'native-binding-v2/NATIVE_IMAGE_BINDING.json'
CLIENT=D/'client-restored-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def fixed(p,n,sha):
 b=p.read_bytes();assert(len(b),pin(b)['sha256'])==(n,sha),(str(p),pin(b));return b
def literal(p):
 b=p.read_bytes();return repr((len(b),pin(b)['sha256']))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
 assert not O.exists()and not A.exists()
 rb=fixed(REF,3352111,'ad47dea4b0736b21f3666f8fdb7a9be525cac6feff6e5b4eff91982bcefb3ea1')
 tb=fixed(REF_TERMINAL,3438,'23f061da8f97a29b8b2bbefd7cae64f8a53fab596918fd879c028883400416a8')
 r,t=json.loads(rb),json.loads(tb)
 assert r['status']=='PASS_ACTUAL_FIXED_TORCH_POLYNOMIAL_REFERENCE'and r['completed_cases']==r['passed_cases']==24 and r['completed_stages']==199
 assert t['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and t['exit_code']==0 and t['protocol_pass']is True and t['actual_child_CPU_within_original_bound']is True
 pb=fixed(PLAN,24693,'1360e1829c277d1c4bbe31aa457549752e740e37e6c37192c80c90adc6f2e910');plan=json.loads(pb)
 assert len(plan['cases'])==24 and sum(1+len(c['actions'])for c in plan['cases'])==199
 assert json.loads(M.read_bytes())['imported_call_occurrences']==27523
 assert json.loads((D/'native-binding-v2/REPORT.json').read_bytes())['status']=='PASS_READONLY_COMPLETE113_NATIVE65_BINDING'
 fixed(CLIENT/'MANIFEST.json',3088,'ca4f34b64ae041840ff3544a408d25eb12bc57082e97671e3e62051ec469db2b')
 O.mkdir();relations=[]
 def derive(old,new,want,edits):
  original=fixed(OLD/old,*want);text=original.decode()
  for x,y,n in edits:assert text.count(x)==n,(x,text.count(x),n);text=text.replace(x,y)
  reverse=text
  for x,y,n in reversed(edits):assert reverse.count(y)==n,(y,reverse.count(y),n);reverse=reverse.replace(y,x)
  assert reverse.encode()==original;ast.parse(text);put(O/new,text.encode())
  def funcs(s):return{n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
  before,after=funcs(original.decode()),funcs(text)
  same=sorted(k for k in before if k in after and before[k]==after[k])
  relations.append(dict(original_path=str(OLD/old),candidate_path=str(O/new),original=pin(original),candidate=pin(text.encode()),complete_original=original.decode(),complete_candidate=text,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_forward_inverse_equal=True,complete_unchanged_functions=same))
 original=fixed(OLD/'CHECK_NATIVE_CONSTANT24.v1.py',24036,'c1d2d5e0c16ea277ee81853ee181fac89c2bd707e770f996ff795ba488e01fa5').decode()
 edits=[]
 for name,p in [('PLAN',PLAN),('REFERENCE',REF),('IMAGE',N/'cold/heptatorch'),('RUNTIME',S/'source82/tools/current_runtime/source/runtime.hepta'),('SCHEDULER',CLIENT/'client/heptatorch/optim/lr_scheduler.py')]:
  line=next(x for x in original.splitlines()if x.startswith(name+'='));edits.append((line,name+'='+literal(p),1))
 edits.extend([
 ('Complete lawful ConstantLR/SGD24 comparison: every arithmetic operation executes in HIA.','Complete lawful PolynomialLR/SGD24 comparison: every arithmetic operation executes in HIA.',1),
 ('audit_constant_frame','audit_polynomial_frame',2),
 ("w[2]in(2,3)and w[6]in(0,1),'one native typed ConstantLR command'","w[2]in(4,5)and w[6]in(0,1),'one native typed PolynomialLR command'",1),
 ("need((sk==0 or sw<2)and ek==1 and ew==1,'legal ConstantLR factor and exact unused end sentinel')","need(ek==1 and ew==1,'exact PolynomialLR unused end sentinel; power retains its full declared scalar type')",1),
 ("semantic in range(9)","semantic in range(10)",1),
 ('start_kind=sk,start_word=sw,end_kind=ek,end_word=ew','power_kind=sk,power_word=sw,unused_end_kind=ek,unused_end_word=ew',1),
 ("h.optim.lr_scheduler.ConstantLR(opt,factor=scalar(spec['factor']),total_iters=scalar(spec['total_iters']),last_epoch=spec['last_epoch'])","h.optim.lr_scheduler.PolynomialLR(opt,total_iters=scalar(spec['total_iters']),power=scalar(spec['power']),last_epoch=spec['last_epoch'])",1),
 ("h.optim.lr_scheduler.ConstantLR(opt,factor=scalar(op['factor']),total_iters=scalar(op['total_iters']))","h.optim.lr_scheduler.PolynomialLR(opt,total_iters=scalar(op['total_iters']),power=scalar(op['power']))",1),
 ("elif name=='set_factor':scheduler.factor=scalar(op['value'])","elif name=='set_power':scheduler.power=scalar(op['value'])",1),
 ('heptatorch.constant-lr.actual-native-twenty-four.v1','heptatorch.polynomial-lr.actual-native-twenty-four.v2',1),
 ("machine['imported_call_occurrences']==27457","machine['imported_call_occurrences']==27523",1),
 ("len(manifest)==15","len(manifest)==16",1),
 ('exact genuine optim package15','exact original D7 plus PolynomialLR client16',1),
 ('PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE','PASS_ACTUAL_FIXED_TORCH_POLYNOMIAL_REFERENCE',1),
 ("reference['completed_stages']==183","reference['completed_stages']==199",1),
 ('PASS_ACTUAL_NATIVE_CONSTANT_AND_SGD_FIXED_CASE','PASS_ACTUAL_NATIVE_POLYNOMIAL_AND_SGD_FIXED_CASE',2),
 ("report['completed_stages']==report['public53_successes']==183","report['completed_stages']==report['public53_successes']==199",1),
 ('PASS_ACTUAL_NATIVE_CONSTANT24_ALL183_FIXED_TORCH_STAGES','PASS_ACTUAL_NATIVE_POLYNOMIAL24_ALL199_FIXED_TORCH_STAGES',2),
 ('FAIL_ACTUAL_NATIVE_CONSTANT24','FAIL_ACTUAL_NATIVE_POLYNOMIAL24',1)])
 derive('CHECK_NATIVE_CONSTANT24.v1.py','CHECK_NATIVE_POLYNOMIAL24.v2.py',(24036,'c1d2d5e0c16ea277ee81853ee181fac89c2bd707e770f996ff795ba488e01fa5'),edits)
 derive('RUN_NATIVE_CONSTANT24_ONCE.v1.py','RUN_NATIVE_POLYNOMIAL24_ONCE.v2.py',(4549,'7fe8438adeae96aeb2b9cb6fab3932e6322bbfc284563139f66c5fbd2056bd27'),[
 ('One new ConstantLR native cohort under the unchanged original pipe/subreaper supervisor.','One new PolynomialLR native cohort under the unchanged original pipe/subreaper supervisor.',1),
 ('heptatorch.native-constant-lr.twenty-four.native-request.v1','heptatorch.native-polynomial-lr.twenty-four.native-request.v2',1),
 ('dict(cases=24,stages=183)','dict(cases=24,stages=199)',1),
 ('r.get("completed_stages")==183','r.get("completed_stages")==199',1)])
 for name,want in [('PROC_EXIT_PIPE_SUPERVISOR.v3.py',(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')),('PROC_EXIT_NATIVE_HELPERS.v2.py',(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'))]:put(O/name,fixed(OLD/name,*want))
 oq=json.loads(fixed(OLD/'REQUEST.v1.json',5357,'12071e473011a62af9038138f3241290827d1a55b1505ba354d305b05d594f3f'));q=dict(oq)
 q['schema']='heptatorch.native-polynomial-lr.twenty-four.native-request.v2';q['cohort']=dict(cases=24,stages=199)
 worker=O/'CHECK_NATIVE_POLYNOMIAL24.v2.py';q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()))
 args=dict(zip(oq['arguments'][::2],oq['arguments'][1::2]))
 args.update({'--client':str(CLIENT/'client'),'--client-manifest':str(CLIENT/'MANIFEST.json'),'--client-manifest-sha256':pin((CLIENT/'MANIFEST.json').read_bytes())['sha256'],'--image':str(N/'cold/heptatorch'),'--binding':str(BIND),'--binding-sha256':pin(BIND.read_bytes())['sha256'],'--machine-report':str(M),'--machine-sha256':pin(M.read_bytes())['sha256'],'--plan':str(PLAN),'--reference':str(REF),'--output':str(A/'result')})
 q['arguments']=[v for k,x in args.items()for v in(k,x)];q['worker_report_path']=str(A/'result/REPORT.json');q['expected_worker_status']='PASS_ACTUAL_NATIVE_POLYNOMIAL24_ALL199_FIXED_TORCH_STAGES'
 controls=[O/'RUN_NATIVE_POLYNOMIAL24_ONCE.v2.py',O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',O/'PROC_EXIT_NATIVE_HELPERS.v2.py',PLAN,REF,REF_TERMINAL,BIND,M,CLIENT/'MANIFEST.json']
 q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in controls]
 put(O/'REQUEST.v2.json',enc(q))
 relation=dict(schema='heptatorch.polynomiallr.native24.complete-control-relation.v2',status='PASS_PREPARED_ONLY',relations=relations,original_request=oq,candidate_request=q,old_v2_frame_validation_unchanged=True,all_snapshot_difference_lifetime_cleanup_and_resource_algorithms_preserved=True,scope_of_new_v3_frame_validation='Only PolynomialLR modes4/5, exact end sentinel, full tagged power, known semantic codes0..9; all byte comparisons retained',no_new_native_Torch_VM_execution=True)
 put(O/'COMPLETE_NATIVE_CONTROL_RELATION.json',enc(relation))
 report=dict(status='PASS_PREPARED_ONLY',cases=24,stages=199,worker=pin(worker.read_bytes()),request=pin(enc(q)),relation=pin(enc(relation)),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 assert report['CPU_seconds']<=10 and report['wall_seconds']<=15
 put(O/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
