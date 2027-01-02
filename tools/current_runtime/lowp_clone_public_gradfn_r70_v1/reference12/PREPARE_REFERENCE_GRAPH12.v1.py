"""Freeze a new graph reference, preserving the old32 reference and all original limits."""
import ast,hashlib,json,os
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175/owner')
O=B/'lowp-clone-public-gradfn-v1';P=B/'lowp-contiguous-public-v1/controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b
def main():
    controls=O/'controls-reference-v1';controls.mkdir(exist_ok=False)
    planraw=(P/'PLAN32.json').read_bytes();assert pin(planraw)['git_blob_sha']=='4fc6166d2d50e57d4b7aba05814b2fdcaa49faa3'
    plan=json.loads(planraw);ids=[9,10,11,12,14,23,24,25,26,28,30,32]
    newplan=dict(schema='heptatorch.lowp-clone-public-gradfn.fixed-graph12.v1',parent_plan=pin(planraw),cases=[x for x in plan['cases']if x['case']in ids],observations=['forward_graph','backward_graph','held_graph_after_tensor_delete'],source_numerical_specs_unchanged=True,new_reference_identity=True)
    assert [x['case']for x in newplan['cases']]==ids
    planpath=controls/'PLAN12.json';put(planpath,enc(newplan))
    outer=(P/'RUN_CONTIGUOUS32_ONCE.v1.py').read_bytes();old=b'q[\'cohort\']==dict(cases=32,stages=96)';new=b'q[\'cohort\']==dict(cases=12,stages=36)'
    assert outer.count(old)==1;after=outer.replace(old,new,1);assert after.replace(new,old,1)==outer
    op=controls/'RUN_GRAPH12_ONCE.v1.py';put(op,after)
    relation=dict(schema='heptatorch.lowp-clone-public-gradfn.outer-complete-inverse.v1',before=outer.decode(),after=after.decode(),before_pin=pin(outer),after_pin=pin(after),edit=dict(before=old.decode(),after=new.decode()),entire_inverse_equal=True,original_limits_and_supervisor_unchanged=True)
    rp=controls/'COMPLETE_OUTER_INVERSE.json';put(rp,enc(relation))
    helper=(P/'PROC_EXIT_PIPE_SUPERVISOR.v3.py').read_bytes();assert pin(helper)['git_blob_sha']=='2669a64343eb0250bd0f12b32675a33fb62853d5';put(controls/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',helper)
    for name in('GRAPH_SCENARIO.v1.py','REFERENCE_GRAPH12.v1.py'):ast.parse((O/name).read_text())
    source_request=json.loads((B/'lowp-contiguous-public-v1/actual-reference-v1/REQUEST.json').read_bytes())
    inputs=[planpath,op,rp,controls/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',O/'GRAPH_SCENARIO.v1.py',P/'SUM_COMMON.py',P/'CONTIGUOUS32_WORKER.v1.py',Path(source_request['site_manifest']['path'])]
    q=dict(schema='heptatorch.tensor-casts14.once-request.v1',kind='reference',limits=source_request['limits'],cohort=dict(cases=12,stages=36),cohort_name='lowp-clone-public-gradfn-next-functions-graph12',worker=dict(path=str(O/'REFERENCE_GRAPH12.v1.py'),content=pin((O/'REFERENCE_GRAPH12.v1.py').read_bytes())),control_inputs=[dict(path=str(p),content=pin(p.read_bytes()))for p in inputs],plan=dict(path=str(planpath),content=pin(planpath.read_bytes())),site=source_request['site'],site_manifest=source_request['site_manifest'],output=str(O/'actual-reference-v1/result'),persistent_report=str(O/'actual-reference-v1/ORIGINAL_REPORT.json'),worker_report_path=str(O/'actual-reference-v1/result/REPORT.json'),expected_worker_status='PASS_COMPLETE_FIXED_TORCH_GRAPH_COHORT',ordinary_public_API_only=True,new_reference_identity=True,no_original_cohort_reexecution=True)
    put(controls/'REQUEST.json',enc(q))
    files=[Path(__file__),O/'GRAPH_SCENARIO.v1.py',O/'REFERENCE_GRAPH12.v1.py']+[p for p in sorted(controls.iterdir())if p.is_file()]
    report=dict(status='PASS_PREPARED_NEW_GRAPH12_REFERENCE_CONTROLS_ONLY',files=[dict(path=str(p),content=pin(p.read_bytes()))for p in files],reference_execution=False,native_execution=False,original_plan_and_reference_unchanged=True)
    put(O/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
