#!/usr/bin/env python3
"""Bind one actual composed native image; preserve the complete fixed backward observer."""
import argparse,ast,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
TEMPLATE={'bytes':17329,'sha256':'211f4e512fce692b62051de28aac1cac72f79a2abb6eb363c601322e75e2b513'}
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
FILES={
    'RUN_NATIVE_BACKWARD12_ONCE.v1.py':(4600,'50a0484ee15f90ee974d9d62940b7763865f77091075cbb722659cf4c878f479'),
    'SUM_COMMON.py':(5118,'262d9fe64d3b5815987c9bd599d1363f89cee555f3e144d19dcf1aabd403e74c'),
    'PROC_EXIT_NATIVE_HELPERS.v2.py':(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'),
    'PROC_EXIT_PIPE_SUPERVISOR.v3.py':(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'),
    'PLAN_BACKWARD12.v1.json':(20931,'54b751392dd34dd5ef70ade1141e4a13d7865e33faa8b2db5496093049b42196'),
    'FIXED_REFERENCE12_REPORT.json':(228451,'74cfe0c86d55e562992d3c323a1ae7a2fc99f8ae7c9b3c048e0e7191ddecad46')}
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only output')
    need(p.read_bytes()==b,'whole output readback')
def row(p):return dict(path=str(p),content=pin(p.read_bytes()))
def mod(p,name):
    sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in('template','binding','machine','client','client-manifest','output','actual-output','persistent-report'):ap.add_argument('--'+k,type=Path,required=True)
    for k in('binding-sha256','machine-sha256','client-manifest-sha256','runtime-sha256','image-sha256'):ap.add_argument('--'+k,required=True)
    a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True,exist_ok=False)
    need(not a.actual_output.exists()and not a.persistent_report.exists(),'new application output identity')
    template=(a.template/'CHECK_NATIVE_BACKWARD12.v1.py').read_bytes()
    need(all(pin(template)[k]==v for k,v in TEMPLATE.items()),'whole immutable e985 worker template')
    originals={}
    for name,(size,sha)in FILES.items():
        b=(a.template/name).read_bytes();need(len(b)==size and pin(b)['sha256']==sha,'whole fixed control '+name);originals[name]=b;put(a.output/name,b)
    C=mod(a.output/'SUM_COMMON.py','_frozen_backward_common');P=mod(a.output/'PROC_EXIT_NATIVE_HELPERS.v2.py','_frozen_backward_native_helpers')
    need(C.LIMITS==LIMITS,'all original application resources')
    before=[C.binding(a.binding),C.binding(a.machine),C.binding(a.client_manifest)]
    for r,w in zip(before,(a.binding_sha256,a.machine_sha256,a.client_manifest_sha256)):need(r['content']['sha256']==w,'explicit whole role identity')
    br=json.loads(a.binding.read_bytes());mr=json.loads(a.machine.read_bytes());cm=json.loads(a.client_manifest.read_bytes())
    need(br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'actual original source/native65 binding')
    need(br['runtime']['content']['sha256']==a.runtime_sha256 and br['image']['content']['sha256']==a.image_sha256
        and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False
        and br['native_application_execution_inherited']is False,'exact final composed source/image without inherited application')
    need(mr['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and mr['native']['sha256']==a.image_sha256
        and mr['all64_machine_frames_decoded']is True,'same-image full64 machine evidence')
    checked=br['checked_inputs'];need(len({r['path']for r in checked})==len(checked),'unique full native input population')
    for r in checked:
        got=P.binding(Path(r['path']));need(got['content']==r['content']and list(got['physical'])==r['physical'],'all complete source/native inputs and current physical identities')
        before.append(C.binding(Path(r['path']),r['content']))
    profile_path=Path(br['profile']['path']);profile=json.loads(profile_path.read_bytes())
    paths={str(profile_path.parent/n)for n in profile['files']}|{str(profile_path),str(profile_path.parent/profile['builder']['path']),str(profile_path.parent/profile['stack_inspector']['path'])}
    need(len(paths)==113 and paths<={r['path']for r in checked},'complete113 package bound')
    need(P.strict_equal(profile['source_counts'],br['source_counts']),'exact full source counts')
    need(len(cm)==16 and set(cm)=={p.relative_to(a.client/'heptatorch').as_posix()for p in(a.client/'heptatorch').rglob('*.py')},'complete unified client16')
    for n,w in cm.items():before.append(C.binding(a.client/'heptatorch'/n,w))
    need(cm['_tensor.py']['sha256']=='6e181fec8786b4ae3ff892b5b0f28cc041d176d1788d06040d725ff002230dbf','exact previously source-checked backward Tensor client')
    values={'SOURCE':(br['runtime']['content']['bytes'],br['runtime']['content']['sha256']),
        'PROFILE':(br['profile']['content']['bytes'],br['profile']['content']['sha256']),
        'COUNTS':br['source_counts'],'IMPORTED_CALLS':mr['imported_call_occurrences'],
        'CLIENT':(before[2]['content']['bytes'],before[2]['content']['sha256'])}
    original=template.decode();after=original;edits=[]
    for name,value in values.items():
        nodes=[n for n in ast.parse(original).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name]
        need(len(nodes)==1,'one complete identity assignment '+name);old=ast.get_source_segment(original,nodes[0]);new=name+'='+repr(value)
        need(after.count(old)==1,'unique original identity text');after=after.replace(old,new,1);edits.append(dict(before=old,after=new))
    reverse=after
    for e in reversed(edits):need(reverse.count(e['after'])==1,'unique inverse identity text');reverse=reverse.replace(e['after'],e['before'],1)
    need(reverse==original,'all nonidentity worker bytes unchanged');ast.parse(after);compile(after,'CHECK_NATIVE_BACKWARD12.composed.v1.py','exec')
    worker=a.output/'CHECK_NATIVE_BACKWARD12.composed.v1.py';put(worker,after.encode())
    reference=json.loads(originals['FIXED_REFERENCE12_REPORT.json'])
    need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_BACKWARD12'and reference['completed_cases']==reference['passed_cases']==12 and reference['completed_stages']==48,'all original fixed reference observations')
    inputs=[row(a.output/n)for n in FILES]
    roles={'plan':row(a.output/'PLAN_BACKWARD12.v1.json'),'reference':row(a.output/'FIXED_REFERENCE12_REPORT.json'),
        'image_binding':row(a.binding),'machine':row(a.machine),'client_manifest':row(a.client_manifest)}
    for r in roles.values():
        if r not in inputs:inputs.append(r)
    q=dict(schema='heptatorch.f32-rankn-sum-backward.native-request.v1',kind='candidate-native',cohort=dict(cases=12,stages=48),
        limits=LIMITS,worker=row(worker),control_inputs=inputs,client=str(a.client),image_binding_schema=br['schema'],
        expected_image={k:br['image']['content'][k]for k in('bytes','sha256')},checked_inputs_count=len(checked),
        output=str(a.actual_output),persistent_report=str(a.persistent_report),worker_report_path=str(a.actual_output/'REPORT.json'),
        expected_worker_status='PASS_COMPLETE_NATIVE_BACKWARD12',ordinary_public_API_only=True,no_old_identity_replayed=True,**roles)
    put(a.output/'REQUEST.json',enc(q))
    relation=dict(schema='heptatorch.rankn-backward.composed-native-identity-only.v1',before=original,after=after,before_content=pin(template),after_content=pin(after.encode()),edits=edits,
        complete_inverse=True,all_nonidentity_worker_bytes_unchanged=True,original_plan_and_reference_unchanged=True,all_original_limits_unchanged=True,
        application_executed=False,source_VM_executed=False,Torch_executed=False)
    put(a.output/'COMPLETE_IDENTITY_RELATION.json',enc(relation))
    final=[C.binding(Path(x['path']))for x in before];need(final==before,'final whole input and physical identity equality')
    need((a.template/'CHECK_NATIVE_BACKWARD12.v1.py').read_bytes()==template
        and all((a.template/n).read_bytes()==b for n,b in originals.items()),'all original controls unchanged')
    report=dict(schema='heptatorch.rankn-backward.native-binding-preparation.v1',status='PASS_READONLY_COMPLETE_NATIVE12_REQUEST_BINDING',
        checked_inputs=before,checked_inputs_after=final,request=pin((a.output/'REQUEST.json').read_bytes()),
        worker=pin(after.encode()),whole_identity_relation=pin(enc(relation)),cases=12,stages=48,
        native_executed=False,Torch_executed=False,source_VM_executed=False,application_qualification=False,
        CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original bounded preparation resources');signal.alarm(0)
    put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report[k]for k in('status','request','CPU_seconds','wall_seconds')}))
if __name__=='__main__':main()
