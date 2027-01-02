#!/usr/bin/env python3
"""Bind one new ConstantLR reference identity to the complete original observer."""
import ast, hashlib, json, resource, signal, time
from pathlib import Path

B=Path('/workspace/library-files/heptatorch-execution-cp175')
W=B/'owner/optimizer-scheduler-v1'
L=W/'linear-lr-v1/reference-controls-v1'
C=W/'constant-lr-v1'
R=C/'reference-controls-v1'
SITE=Path('/tmp/heptatorch-fixed-torch215-constant-local-v2')

def need(v,m):
    if not v: raise AssertionError(m)
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def fixed(p,n,sha):
    b=p.read_bytes();need((len(b),pin(b)['sha256'])==(n,sha),'complete original '+str(p));return b
def put(p,b):
    with p.open('xb') as f: need(f.write(b)==len(b),'whole create-only output')
    need(p.read_bytes()==b,'complete close/readback')
def derive(original,edits):
    before=original.decode();after=before;rows=[]
    for old,new in edits:
        n=after.count(old);need(n==1,'unique complete replacement '+old[:90]);after=after.replace(old,new)
        rows.append(dict(before=old,after=new,count=n))
    inverse=after
    for e in reversed(rows):
        need(inverse.count(e['after'])==e['count'],'unique inverse');inverse=inverse.replace(e['after'],e['before'])
    need(inverse==before,'complete inverse');ast.parse(after)
    a,b=ast.parse(before),ast.parse(after)
    fa={n.name:ast.get_source_segment(before,n) for n in a.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    fb={n.name:ast.get_source_segment(after,n) for n in b.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    need(set(fa)==set(fb),'same top-level function population')
    same=[k for k in fa if fa[k]==fb[k]]
    need(set(fa)-set(same)<= {'main'},'only main observation identity changes')
    return after.encode(),dict(before=pin(original),after=pin(after.encode()),before_text=before,after_text=after,edits=rows,whole_inverse_equal=True,unchanged_complete_functions=same)
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
    start,cpu=time.monotonic(),time.process_time()
    old=fixed(L/'REFERENCE_LINEAR24.v1.py',13127,'015f170a78d001825d914a4f3ce1a19f63a1a7cf1ec549ea36328a7417b34816')
    oldouter=fixed(L/'RUN_REFERENCE_LINEAR24_ONCE.v1.py',4554,'f3722d09bf8c494f2cf09444060e3984f92028585649190198047f10f7299b86')
    manifest=fixed(SITE/'LOCALIZED_SITE_MANIFEST.json',5811588,'96f797a10f414d8078121dcf9fb6ddb31a54fe5633f1f2bb1d62a4e8cd47cf26')
    plan=fixed(R/'PLAN24.json',23430,'3eeacd5c8bc7dbd1a0301a4c99b7da18d51d96bcab307e25fef6cd33ec6ed556')
    qplan=json.loads(plan);need(len(qplan['cases'])==24 and qplan['expected_stages']==183 and not qplan['power_cases'],'fixed declared cohort')
    worker,wr=derive(old,[
      ("MANIFEST_SHA='d420dc19cb825ec7ee674bdfa4a3968e68ff968bfcef21776675b1a0a0d632f8'","MANIFEST_SHA='96f797a10f414d8078121dcf9fb6ddb31a54fe5633f1f2bb1d62a4e8cd47cf26'"),
      ('heptatorch.native-linear-lr.twenty-four.actual-fixed-torch.v1','heptatorch.native-constant-lr.twenty-four.actual-fixed-torch.v1'),
      ("torch.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(case['start_factor']),end_factor=scalar(case['end_factor']),total_iters=scalar(case['total_iters']),last_epoch=case['last_epoch'])","torch.optim.lr_scheduler.ConstantLR(opt,factor=scalar(case['factor']),total_iters=scalar(case['total_iters']),last_epoch=case['last_epoch'])"),
      ("torch.optim.lr_scheduler.LinearLR(opt,start_factor=scalar(op['start_factor']),end_factor=scalar(op['end_factor']),total_iters=scalar(op['total_iters']))","torch.optim.lr_scheduler.ConstantLR(opt,factor=scalar(op['factor']),total_iters=scalar(op['total_iters']))"),
      ("elif name=='set_lr':opt.param_groups[op['group']]['lr']=scalar(op['value'])","elif name=='set_lr':opt.param_groups[op['group']]['lr']=scalar(op['value'])\n                                elif name=='set_factor':scheduler.factor=scalar(op['value'])\n                                elif name=='set_total_iters':scheduler.total_iters=scalar(op['value'])"),
      ('sch=torch.optim.lr_scheduler.LinearLR(opt)','sch=torch.optim.lr_scheduler.ConstantLR(opt)'),
      ('PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE','PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE')])
    outer,orr=derive(oldouter,[
      ('One new signed-rate StepLR reference cohort under the unchanged original pipe/subreaper supervisor.','One new ConstantLR reference cohort under the unchanged original pipe/subreaper supervisor.'),
      ('heptatorch.native-linear-lr.twenty-four.reference-request.v1','heptatorch.native-constant-lr.twenty-four.reference-request.v1'),
      ('dict(cases=24,stages=166)','dict(cases=24,stages=183)'),
      ('r.get("completed_stages")==166','r.get("completed_stages")==183')])
    helper=fixed(L/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')
    wp=R/'REFERENCE_CONSTANT24.v1.py';op=R/'RUN_REFERENCE_CONSTANT24_ONCE.v1.py';hp=R/'PROC_EXIT_PIPE_SUPERVISOR.v3.py'
    for p,b in [(wp,worker),(op,outer),(hp,helper)]:put(p,b)
    relation=dict(schema='heptatorch.constantlr.complete-reference-control-inverses.v1',status='PASS_PURE_SOURCE_RELATION',worker=wr,outer=orr,complete_supervisor_unchanged=pin(helper),reference_not_executed=True)
    put(R/'COMPLETE_REFERENCE_RELATION.json',enc(relation))
    def role(p,b):return dict(path=str(p),content=pin(b))
    out=C/'actual-reference24-v1/result'
    request=dict(schema='heptatorch.native-constant-lr.twenty-four.reference-request.v1',kind='reference',cohort=dict(cases=24,stages=183),limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),worker=role(wp,worker),control_inputs=[role(R/'PLAN24.json',plan),role(SITE/'LOCALIZED_SITE_MANIFEST.json',manifest),role(hp,helper),role(op,outer)],arguments=['--site',str(SITE/'site'),'--manifest',str(SITE/'LOCALIZED_SITE_MANIFEST.json'),'--plan',str(R/'PLAN24.json'),'--plan-sha256',pin(plan)['sha256'],'--output',str(out)],worker_report_path=str(out/'REPORT.json'),expected_worker_status='PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE')
    put(R/'REFERENCE_REQUEST.v1.json',enc(request))
    report=dict(status='PASS_PURE_REFERENCE_PREPARATION',worker=pin(worker),outer=pin(outer),plan=pin(plan),request=pin(enc(request)),source_inverse=pin(enc(relation)),reference_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    put(R/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
