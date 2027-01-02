#!/usr/bin/env python3
"""One new ConstantLR public cohort, retaining the complete original observer."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175');W=B/'owner/optimizer-scheduler-v1';C=W/'constant-lr-v1';L=W/'linear-lr-v1/native-controls-v1';O=C/'native-controls-v1'
A=Path('/tmp/heptatorch-owner-constant-public24-v1')
S=Path('/tmp/heptatorch-owner-constant-source-v1/result/package');N=Path('/tmp/heptatorch-owner-constant-native-v1')
PLAN=C/'reference-controls-v1/PLAN24.json';REF=C/'actual-reference24-v1/result/REPORT.json';M=C/'machine-v1/REPORT.json';BIND=C/'native-binding-v1/NATIVE_IMAGE_BINDING.json';CLIENT=C/'client-source-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
    with p.open('xb')as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b
def fixed(p,n,sha):
    b=p.read_bytes();assert(len(b),pin(b)['sha256'])==(n,sha);return b
def literal(p):b=p.read_bytes();return repr((len(b),pin(b)['sha256']))
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
    assert not O.exists()and not A.exists()
    rb=fixed(REF,2946207,'1eec19335ecea88380bef839f21f164000f54b165f94f94507cb76b8332399ea');r=json.loads(rb);t=json.loads((C/'actual-reference24-v1/TERMINAL.json').read_bytes())
    assert r['status']=='PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE'and r['completed_cases']==r['passed_cases']==24 and r['completed_stages']==183
    assert t['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and t['exit_code']==0 and t['protocol_pass']is True
    assert json.loads(M.read_bytes())['imported_call_occurrences']==27457
    assert json.loads((C/'native-binding-v1/REPORT.json').read_bytes())['status']=='PASS_READONLY_COMPLETE113_NATIVE65_BINDING'
    O.mkdir();relations=[]
    def derive(old,new,want,edits):
        original=fixed(L/old,*want);text=original.decode()
        for x,y,n in edits:assert text.count(x)==n,(x,text.count(x));text=text.replace(x,y)
        reverse=text
        for x,y,n in reversed(edits):assert reverse.count(y)==n,(y,reverse.count(y));reverse=reverse.replace(y,x)
        assert reverse.encode()==original;ast.parse(text);put(O/new,text.encode())
        before={n.name:ast.get_source_segment(original.decode(),n)for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)}
        after={n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
        same=sorted(k for k in before if k in after and before[k]==after[k])
        relations.append(dict(original_path=str(L/old),candidate_path=str(O/new),original=pin(original),candidate=pin(text.encode()),complete_original=original.decode(),complete_candidate=text,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_forward_inverse_equal=True,complete_unchanged_functions=same))
    original=fixed(L/'CHECK_NATIVE_LINEAR24.v1.py',23950,'c47968790a28bcdf1a5e5a9fdb1d8129aacf23c0cc0dcc7d8ac4acc4785f143e').decode()
    edits=[]
    for name,p in [('PLAN',PLAN),('REFERENCE',REF),('IMAGE',N/'cold/heptatorch'),('RUNTIME',S/'source82/tools/current_runtime/source/runtime.hepta'),('SCHEDULER',CLIENT/'client/heptatorch/optim/lr_scheduler.py')]:
        old=next(x for x in original.splitlines()if x.startswith(name+'='));edits.append((old,name+'='+literal(p),1))
    edits.extend([
      ('Complete lawful LinearLR/SGD24 comparison: every arithmetic operation executes in HIA.','Complete lawful ConstantLR/SGD24 comparison: every arithmetic operation executes in HIA.',1),
      ('audit_linear_frame','audit_constant_frame',2),
      ("w[2]in(0,1)and w[6]in(0,1),'one native typed LinearLR command'","w[2]in(2,3)and w[6]in(0,1),'one native typed ConstantLR command'",1),
      ("need((sk==0 or sw==1)and(ek==0 or ew<2),'bounded legal integer start/end factors')","need((sk==0 or sw<2)and ek==1 and ew==1,'legal ConstantLR factor and exact unused end sentinel')",1),
      ("h.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(spec['start_factor']),end_factor=scalar(spec['end_factor']),total_iters=scalar(spec['total_iters']),last_epoch=spec['last_epoch'])","h.optim.lr_scheduler.ConstantLR(opt,factor=scalar(spec['factor']),total_iters=scalar(spec['total_iters']),last_epoch=spec['last_epoch'])",1),
      ("h.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(op['start_factor']),end_factor=scalar(op['end_factor']),total_iters=scalar(op['total_iters']))","h.optim.lr_scheduler.ConstantLR(opt,factor=scalar(op['factor']),total_iters=scalar(op['total_iters']))",1),
      ("elif name=='set_lr':opt.param_groups[op['group']]['lr']=scalar(op['value'])","elif name=='set_lr':opt.param_groups[op['group']]['lr']=scalar(op['value'])\n      elif name=='set_factor':scheduler.factor=scalar(op['value'])\n      elif name=='set_total_iters':scheduler.total_iters=scalar(op['value'])",1),
      ('heptatorch.linear-lr.actual-native-twenty-four.v1','heptatorch.constant-lr.actual-native-twenty-four.v1',1),
      ("machine['imported_call_occurrences']==27453","machine['imported_call_occurrences']==27457",1),
      ('PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE','PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE',1),
      ("reference['completed_stages']==166","reference['completed_stages']==183",1),
      ('PASS_ACTUAL_NATIVE_LINEAR_AND_SGD_FIXED_CASE','PASS_ACTUAL_NATIVE_CONSTANT_AND_SGD_FIXED_CASE',2),
      ("report['completed_stages']==report['public53_successes']==166","report['completed_stages']==report['public53_successes']==183",1),
      ('PASS_ACTUAL_NATIVE_LINEAR24_ALL166_FIXED_TORCH_STAGES','PASS_ACTUAL_NATIVE_CONSTANT24_ALL183_FIXED_TORCH_STAGES',2),
      ('FAIL_ACTUAL_NATIVE_LINEAR24','FAIL_ACTUAL_NATIVE_CONSTANT24',1)])
    derive('CHECK_NATIVE_LINEAR24.v1.py','CHECK_NATIVE_CONSTANT24.v1.py',(23950,'c47968790a28bcdf1a5e5a9fdb1d8129aacf23c0cc0dcc7d8ac4acc4785f143e'),edits)
    derive('RUN_NATIVE_LINEAR24_ONCE.v1.py','RUN_NATIVE_CONSTANT24_ONCE.v1.py',(4555,'4ea0eed5f95c1f4380fb06bf3b5cfba85211d18f81e10ad5b004c05eec412323'),[
      ('One new signed-rate StepLR native cohort under the unchanged original pipe/subreaper supervisor.','One new ConstantLR native cohort under the unchanged original pipe/subreaper supervisor.',1),
      ('heptatorch.native-linear-lr.twenty-four.native-request.v1','heptatorch.native-constant-lr.twenty-four.native-request.v1',1),
      ('dict(cases=24,stages=166)','dict(cases=24,stages=183)',1),
      ('r.get("completed_stages")==166','r.get("completed_stages")==183',1)])
    for name,want in [('PROC_EXIT_PIPE_SUPERVISOR.v3.py',(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')),('PROC_EXIT_NATIVE_HELPERS.v2.py',(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'))]:put(O/name,fixed(L/name,*want))
    oq=json.loads(fixed(L/'REQUEST.v1.json',5225,'75cec73370571dd206cb898aa347e2aa258848e4703ce1214bbdb68cf66bd424'));q=dict(oq);q['schema']='heptatorch.native-constant-lr.twenty-four.native-request.v1';q['cohort']=dict(cases=24,stages=183)
    worker=O/'CHECK_NATIVE_CONSTANT24.v1.py';q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()))
    args=dict(zip(oq['arguments'][::2],oq['arguments'][1::2]));args.update({'--client':str(CLIENT/'client'),'--client-manifest':str(CLIENT/'MANIFEST.json'),'--client-manifest-sha256':pin((CLIENT/'MANIFEST.json').read_bytes())['sha256'],'--image':str(N/'cold/heptatorch'),'--binding':str(BIND),'--binding-sha256':pin(BIND.read_bytes())['sha256'],'--machine-report':str(M),'--machine-sha256':pin(M.read_bytes())['sha256'],'--plan':str(PLAN),'--reference':str(REF),'--output':str(A/'result')})
    q['arguments']=[v for k,x in args.items()for v in(k,x)];q['worker_report_path']=str(A/'result/REPORT.json');q['expected_worker_status']='PASS_ACTUAL_NATIVE_CONSTANT24_ALL183_FIXED_TORCH_STAGES'
    controls=[O/'RUN_NATIVE_CONSTANT24_ONCE.v1.py',O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',O/'PROC_EXIT_NATIVE_HELPERS.v2.py',PLAN,REF,BIND,M,CLIENT/'MANIFEST.json'];q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in controls]
    put(O/'REQUEST.v1.json',enc(q))
    relation=dict(schema='heptatorch.constantlr.native24.complete-control-relation.v1',status='PASS_PREPARED_ONLY',relations=relations,original_request=oq,candidate_request=q,old_v2_frame_validation_unchanged=True,all_snapshot_difference_lifetime_cleanup_and_resource_algorithms_preserved=True,no_new_native_Torch_VM_execution=True)
    put(O/'COMPLETE_NATIVE_CONTROL_RELATION.json',enc(relation))
    report=dict(status='PASS_PREPARED_ONLY',cases=24,stages=183,worker=pin(worker.read_bytes()),request=pin(enc(q)),relation=pin(enc(relation)),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    put(O/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
