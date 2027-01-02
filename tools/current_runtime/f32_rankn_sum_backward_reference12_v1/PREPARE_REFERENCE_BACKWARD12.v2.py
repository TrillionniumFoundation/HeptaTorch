#!/usr/bin/env python3
"""Freeze a finite lawful reference plan and complete source derivations."""
import ast, hashlib, json, os, resource, signal, struct, time
from pathlib import Path
B = Path('/workspace/library-files/heptatorch-execution-cp175')
D = B / 'precision/f32-sum-rankn-v1'
R = D / 'backward-v1'
def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v): return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f: assert f.write(b)==len(b)
    assert p.read_bytes()==b
def one(p): return dict(path=str(p), content=pin(p.read_bytes()))
def patch_once(text, a, b):
    assert text.count(a)==1, (a,text.count(a)); return text.replace(a,b,1)
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10)); resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456)); signal.alarm(15); os.nice(max(0,19-os.nice(0)))
    start=time.monotonic(); cpu=time.process_time(); old_outer=D/'application-controls-exact-v2/RUN_RANKN_SUM12_ONCE.v1.py'
    before=old_outer.read_text(); after=before; edits=[]
    for a,b in [
        ('One fixed rank-N inference-sum cohort under the unchanged original v3 supervisor.','One fixed lawful rank-N backward reference under the unchanged original v3 supervisor.'),
        ('heptatorch.f32-rankn-inference-sum.once-request.v1','heptatorch.f32-rankn-sum-backward.reference-request.v1'),
        ('dict(cases=12,stages=24)','dict(cases=12,stages=48)'),
        ("need(q['kind']in('reference','candidate-native'),'new distinct execution role')","need(q['kind']=='reference','new distinct execution role')")]:
        after=patch_once(after,a,b); edits.append(dict(before=a,after=b))
    inverse=after
    for e in reversed(edits): inverse=patch_once(inverse,e['after'],e['before'])
    assert inverse==before; ast.parse(after); compile(after,'RUN_REFERENCE_BACKWARD12_ONCE.v1.py','exec')
    outer=R/'RUN_REFERENCE_BACKWARD12_ONCE.v1.py'; put(outer,after.encode())
    put(R/'COMPLETE_OUTER_RELATION.json',enc(dict(before=before,after=after,edits=edits,before_pin=pin(before.encode()),after_pin=pin(after.encode()),full_forward_and_reverse=True)))
    for name, parent in [('SUM_COMMON.py',D/'application-controls-observer-v3'),('PROC_EXIT_PIPE_SUPERVISOR.v3.py',D/'application-controls-exact-v2')]: put(R/name,(parent/name).read_bytes())
    shapes=[]
    shapes.append(([1,1,1,2,3],[6,6,6,3,1],0,6,'independent_leaf',False,True))
    shapes.append(([2,1,1,2,3],[1,12,12,6,2],2,16,'independent_leaf',False,True))
    shapes.append(([1,1,1,2,3],[0,0,0,7,2],1,16,'independent_leaf',False,False))
    shapes.append(([2,1,2,1,3,5],[0,0,0,0,5,1],2,20,'independent_leaf',False,True))
    shape=[1]*17; shape[16]=3; stride=[0]*17; stride[16]=1
    shapes.append((shape,stride,1,6,'independent_leaf',False,False))
    shape=[1]*64; shape[20]=2; shape[63]=3; stride=[0]*64; stride[20]=7; stride[63]=2
    shapes.append((shape,stride,1,16,'independent_leaf',False,True))
    shape=[1]*64; shape[0]=2; shape[31]=0; shape[63]=3
    shapes.append((shape,[0]*64,0,0,'independent_leaf',False,True))
    shapes.append(([1]*64,[0]*64,3,6,'independent_leaf',False,True))
    shapes.append(([1,1,2,2,3],[0,0,0,5,1],2,16,'view_of_leaf',False,True))
    shapes.append(([1,2,1,2,1,3],[0,0,0,7,0,2],1,20,'view_of_leaf',True,False))
    shape=[1]*17; shape[0]=2; shape[16]=3; stride=[0]*17; stride[16]=2
    shapes.append((shape,stride,3,12,'view_of_leaf',True,True))
    shape=[1]*64; shape[0]=2; shape[63]=2; stride=[0]*64; stride[63]=1
    shapes.append((shape,stride,2,8,'view_of_leaf',False,True))
    patterns=[0x3f800000,0xbf000000,0x40000000,0xc0400000,0x3e800000,0x80000000,0x00000001,0x00800000]
    cases=[]
    for i,(shape,strides,offset,base_n,construction,retain_input,retain_output) in enumerate(shapes):
        count=1
        for n in shape: count*=n
        assert len(shape)==len(strides) and 5<=len(shape)<=64 and count<=60
        assert not count or offset+sum((n-1)*s for n,s in zip(shape,strides))<base_n
        words=[patterns[(j+i)%len(patterns)] for j in range(base_n)]
        raw=b''.join(struct.pack('<I',w) for w in words)
        seeds=[None,0xbf000000] if i!=7 else [0x80000000,0x00000001]
        cases.append(dict(case=i,operation='sum',dtype=0,shape=shape,strides=strides,storage_offset=offset,base_shape=[base_n],storage_words=words,storage_hex=raw.hex(),storage_pin=pin(raw),construction=construction,retain_input_gradient=retain_input,retain_output_gradient=retain_output,seed_words=seeds,retain_graph=[True,False],stages=['initial','forward','backward_first','backward_second']))
    plan=R/'PLAN_BACKWARD12.v1.json'; put(plan,enc(dict(schema='heptatorch.f32-rankn-sum-backward.plan12.v1',cases=cases,ordinary_public_API_only=True,new_scope='F32 rank5..64 whole sum; first and second accumulation; retained scalar and selected view gradients',old_closed_cohorts_replayed=False)))
    worker=R/'CHECK_REFERENCE_BACKWARD12.v1.py'; ast.parse(worker.read_text()); compile(worker.read_text(),str(worker),'exec')
    manifest=B/'owner/fixed-torch215-persistent-v1/LOCALIZED_SITE_MANIFEST.json'
    q=dict(schema='heptatorch.f32-rankn-sum-backward.reference-request.v1',kind='reference',cohort=dict(cases=12,stages=48),limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),worker=one(worker),plan=one(plan),site=str(manifest.parent/'site'),site_manifest=one(manifest),control_inputs=[one(R/'SUM_COMMON.py'),one(R/'PROC_EXIT_PIPE_SUPERVISOR.v3.py'),one(outer),one(plan),one(manifest)],output=str(R/'reference12-v1/result'),persistent_report=str(R/'original-reports/reference12-v1/REPORT.json'),worker_report_path=str(R/'reference12-v1/result/REPORT.json'),expected_worker_status='PASS_COMPLETE_FIXED_TORCH_BACKWARD12',ordinary_public_API_only=True,no_old_identity_replayed=True)
    put(R/'REQUEST_REFERENCE12.v1.json',enc(q))
    original_worker=D/'application-controls-exact-v2/CHECK_RANKN_SUM12.v1.py'; original=original_worker.read_text()
    old_ast=ast.parse(original); new_ast=ast.parse(worker.read_text())
    old_load=next(n for n in old_ast.body if isinstance(n,ast.FunctionDef) and n.name=='site_audit')
    new_load=next(n for n in new_ast.body if isinstance(n,ast.FunctionDef) and n.name=='site_audit')
    put(R/'COMPLETE_REFERENCE_CONTROL_RELATION.json',enc(dict(old_complete_worker=original,new_complete_worker=worker.read_text(),old_worker_pin=pin(original.encode()),new_worker_pin=pin(worker.read_bytes()),site_audit_old=ast.get_source_segment(original,old_load),site_audit_new=ast.get_source_segment(worker.read_text(),new_load),shared_observer_whole_equal=(R/'SUM_COMMON.py').read_bytes()==(D/'application-controls-observer-v3/SUM_COMMON.py').read_bytes(),supervisor_whole_equal=(R/'PROC_EXIT_PIPE_SUPERVISOR.v3.py').read_bytes()==(D/'application-controls-exact-v2/PROC_EXIT_PIPE_SUPERVISOR.v3.py').read_bytes(),scope='new lawful backward contract; neither old inference run nor old identity is repeated')))
    files=[p for p in R.iterdir() if p.is_file()]; report=dict(status='PASS_FROZEN_BACKWARD12_REFERENCE_PREPARATION_ONLY',cases=12,stages=48,files={p.name:pin(p.read_bytes()) for p in sorted(files)},CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,Torch_executed=False,native_executed=False)
    assert report['CPU_seconds']<=10 and report['wall_seconds']<=15
    put(R/'PREPARATION_REPORT.json',enc(report)); print(json.dumps(report),flush=True)
if __name__=='__main__':main()
