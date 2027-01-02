#!/usr/bin/env python3
"""Prepare one lawful low precision explicit-seed baseline, without executing HIA."""
import ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
ROOT=Path('/home/qq/HeptaTorch-work/precision-lowp-explicit-seed-r70-v1/native-baseline12-v1')
def need(v,m):
    if not v: raise AssertionError(m)
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f: need(f.write(b)==len(b),'whole exclusive write');f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'whole exclusive readback')
def full_function(s,name):
    tree=ast.parse(s);matches=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name==name]
    need(len(matches)==1,'one complete function '+name)
    return ast.get_source_segment(s,matches[0])
def nested_observe(s):
    run=next(f for f in ast.parse(s).body if isinstance(f,ast.FunctionDef) and f.name=='run_case')
    obs=[f for f in ast.walk(run)if isinstance(f,ast.FunctionDef)and f.name=='observe']
    need(len(obs)==1,'one complete observer')
    return ast.get_source_segment(s,obs[0])
def main():
    start=time.monotonic();cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
    basis=json.load(sys.stdin)
    expected={
        'old_worker':(23712,'52b610eb2007f79142e8ba424bb34fb898fe024f272b1d9260ba6f910d896772'),
        'old_outer':(4606,'f8982383bab913983634003788803c7ec38840f1238820d2bb0d1d076180db2f'),
        'old_request':(6359,'d407b648ff157c5fd049cce9e1617a5e0b8ae253eedbba6a84cec9b767622c7e'),
        'common':(5190,'ead7bdb7bf5d8ee11104f7574c2673017cb607f3c46840222e200f323e10ca60'),
        'plan':(24613,'1743629b4aecbb6e252aca294a23c9fc073fc9ada4856106915d66366d89c964'),
        'reference':(274743,'b9be952d7adc97f1130f473370e50c58ed55e50cdfa981a90ed7f08508433775'),
        'helper':(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'),
        'supervisor':(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')}
    need(set(basis)==set(expected),'complete exact preparation inputs')
    for key,want in expected.items():
        raw=basis[key].encode();need((len(raw),hashlib.sha256(raw).hexdigest())==want,'whole frozen input '+key)
    old=basis['old_worker'];new=old;edits=[]
    def change(label,before,after,count=1):
        nonlocal new
        need(new.count(before)==count,'exact old literal population '+label)
        new=new.replace(before,after);edits.append(dict(label=label,before=before,after=after,count=count))
    change('worker description','One fixed public F32 rank-N nonleaf-view seed cohort against complete Torch12.','One fixed public F32 rank-N leaf/view Half/BFloat16 seed cohort against complete Torch12.')
    change('new immutable reference',"REFERENCE=(286689, 'b301ab5a18b39a3ffdf71ed5de0c2c9af6ebfa12453addc996a180bae51c0bb5')","REFERENCE=(274743, 'b9be952d7adc97f1130f473370e50c58ed55e50cdfa981a90ed7f08508433775')")
    change('new immutable plan',"PLAN=(32070, '925f341ab9134d40ac64703dd80550c9e06c891811ac9902472297ef1c839a34')","PLAN=(24613, '1743629b4aecbb6e252aca294a23c9fc073fc9ada4856106915d66366d89c964')")
    change('scoped fallback receives actual seed handle','def _audit_exact_rankn_fallback(C,qs,rs,i):','def _audit_exact_rankn_fallback(C,qs,rs,i,row,spec):')
    change('forward exact handle into fallback','fallbacks.append(_audit_exact_rankn_fallback(C,qs,rs,i));continue','fallbacks.append(_audit_exact_rankn_fallback(C,qs,rs,i,row,spec));continue')
    change('typed fallback retains all geometry predicates',
        "C.need(version==1 and code==0 and 5<=rank<=64 and len(words)==14+2*rank\n        and requires in(0,1)and view in(0,1)and storage>0 and version_id>0,'exact F32 high-rank fallback metadata')",
        "C.need(version==1 and 5<=rank<=64 and len(words)==14+2*rank\n        and requires in(0,1)and view in(0,1)and storage>0 and version_id>0,'exact high-rank fallback metadata')")
    change('only exact predeclared untracked lowp seed gains metadata observation',
        "shape=words[14:14+rank];strides=words[14+rank:];product=1",
        "shape=words[14:14+rank];strides=words[14+rank:];product=1\n    C.need(code==0 or(code==spec['seed_dtype']and code in(5,6)and handle==row['seed_handle']and requires==0\n        and list(shape)==spec['shape']and list(strides)==spec['seed_strides']and offset==spec['seed_storage_offset']\n        and elements==len(bytes.fromhex(spec['seed_storage_hex']))//2),'original F32 domain or exact same-handle planned untracked lowp seed only')")
    change('typed physical width follows exact admitted dtype','type_code==code and width==4 and incarnation>0','type_code==code and width==(4 if code==0 else 2)and incarnation>0')
    change('declared leaf versus view public clear contract',
        "expected_clears=[row['base_handle']]+([row['input_handle']]if spec['retain_view_grad']else[])",
        "expected_clears=([row['input_handle']]if spec['construction']=='detached_highrank_leaf'else[row['base_handle']]+([row['input_handle']]if spec['retain_view_grad']else[]))")
    change('exact reference leaf construction',
        "base=session.from_bytes(raw,spec['base_shape'],dtype=h.float32,requires_grad=True)\n        x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])",
        "base=session.from_bytes(raw,spec['base_shape'],dtype=h.float32,requires_grad=(spec['construction']=='as_strided_of_leaf'))\n        x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])\n        if spec['construction']=='detached_highrank_leaf':x=x.detach().requires_grad_(True)")
    change('exact reference seed dtype','dtype=h.float32 if spec[\'seed_dtype\']==0 else h.float64',"dtype={5:h.float16,6:h.bfloat16}[spec['seed_dtype']]")
    change('ordinary exact leaf and view assertions',
        "C.need(base.is_leaf and base.requires_grad and not x.is_leaf and x.requires_grad and not seed.requires_grad,'ordinary differentiable leaf base, nonleaf view and untracked real seed')",
        "C.need(base.is_leaf and base.requires_grad==(spec['construction']=='as_strided_of_leaf')and x.is_leaf==(spec['construction']=='detached_highrank_leaf')and x.requires_grad and not seed.requires_grad,'ordinary exact differentiable F32 leaf/view and untracked low precision real seed')")
    change('exact reference gradient clear sequence',
        "base.grad=None\n        if spec['retain_view_grad']:x.grad=None",
        "if spec['construction']=='as_strided_of_leaf':base.grad=None\n        if spec['construction']=='detached_highrank_leaf'or spec['retain_view_grad']:x.grad=None")
    change('new actual schema','heptatorch.f32-rankn-nonleaf-seed-cast.actual-native.v1','heptatorch.f32-rankn-lowp-explicit-seed-cast.actual-native.v1')
    change('new request schema','heptatorch.f32-rankn-nonleaf-seed-cast.native-request.v1','heptatorch.f32-rankn-lowp-explicit-seed-cast.native-request.v1')
    change('new exact plan schema','heptatorch.f32-rankn-nonleaf-seed-cast.plan12.v1','heptatorch.f32-rankn-lowp-explicit-seed-cast.plan12.v1')
    change('predeclared complete cohort domain',
        "C.need(all(x['dtype']==0 and x['seed_dtype']in(0,4)and 5<=len(x['shape'])<=64 and x['operation']=='nonleaf_view_backward'and x['construction']=='as_strided_of_leaf'and type(x['retain_view_grad'])is bool and x['backward_retain']in([0,0],[1,0])for x in plan['cases']),'declared F32 rank5..64 nonleaf view and same-shape real seed')",
        "C.need(all(x['dtype']==0 and x['seed_dtype']in(5,6)and 5<=len(x['shape'])<=64 and x['operation']=='explicit_lowp_seed_backward'and x['construction']in('as_strided_of_leaf','detached_highrank_leaf')and type(x['retain_view_grad'])is bool and x['backward_retain']in([0,0],[1,0])for x in plan['cases']),'declared exact F32 rank5..64 leaf/view and same-shape low precision real seed')")
    change('actual fixed reference status','PASS_COMPLETE_FIXED_TORCH_NONLEAF_SEED12','PASS_COMPLETE_FIXED_TORCH_LOWP_SEED12')
    change('new native pass status','PASS_COMPLETE_NATIVE_NONLEAF_SEED12','PASS_COMPLETE_NATIVE_LOWP_SEED12',2)
    change('new native fail status','FAIL_COMPLETE_NATIVE_NONLEAF_SEED12','FAIL_COMPLETE_NATIVE_LOWP_SEED12')
    inverse=new
    for e in reversed(edits):
        need(inverse.count(e['after'])==e['count'],'exact new literal population '+e['label'])
        inverse=inverse.replace(e['after'],e['before'])
    need(inverse==old,'entire original worker inverse')
    for name in('load','content_pair','_check_fallback_client_sources'):
        need(full_function(new,name)==full_function(old,name),'complete original unmodified function '+name)
    need(nested_observe(new)==nested_observe(old),'complete original observations, differences, and real53 bytes unchanged')
    outer_old=basis['old_outer'];a='heptatorch.f32-rankn-nonleaf-seed-cast.native-request.v1';z='heptatorch.f32-rankn-lowp-explicit-seed-cast.native-request.v1'
    need(outer_old.count(a)==1,'one outer schema');outer=outer_old.replace(a,z)
    need(outer.replace(z,a)==outer_old,'whole outer inverse')
    for body in(new,outer,basis['common'],basis['helper'],basis['supervisor']): ast.parse(body)
    oq=json.loads(basis['old_request']);q=json.loads(basis['old_request'])
    need(q['limits']==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),'original application limits')
    for key in('image_binding','machine','client_manifest'):
        row=q[key];b=Path(row['path']).read_bytes();need(pin(b)==row['content'],'complete unchanged input '+key)
    brraw=Path(q['image_binding']['path']).read_bytes();br=json.loads(brraw)
    need(br['schema']==q['image_binding_schema']and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','existing complete actual binding')
    need(br['runtime']['content']['sha256']=='2817d43678dee729796250d7e655ed88564d9450bfcccbbe7c8b80473ce40c33','frozen 2817 source')
    need(br['image']['content']['bytes']==16445440 and br['image']['content']['sha256']=='af1f17c293bb94367a8f632e775af17bee5176b50b04764eaf109f480fa53350','frozen actual image')
    need(len(br['checked_inputs'])==316 and len({x['path']for x in br['checked_inputs']})==316,'complete actual population')
    for row in br['checked_inputs']:
        p=Path(row['path']);before=p.stat();b=p.read_bytes();after=p.stat()
        need(before==after and pin(b)==row['content'],'every complete frozen source/native input')
        need([getattr(after,k)for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]==row['physical'],'exact original physical identity')
    machine=json.loads(Path(q['machine']['path']).read_bytes())
    need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['imported_call_occurrences']==27976 and machine['native']['sha256']==q['expected_image']['sha256'],'matching complete MACHINE')
    manifest=json.loads(Path(q['client_manifest']['path']).read_bytes());client=Path(q['client'])/'heptatorch'
    need(len(manifest)==16 and set(manifest)=={p.relative_to(client).as_posix()for p in client.rglob('*.py')},'all original client16')
    for name,want in manifest.items(): need(pin((client/name).read_bytes())==want,'whole client file '+name)
    plan=json.loads(basis['plan']);ref=json.loads(basis['reference'])
    need(ref['status']=='PASS_COMPLETE_FIXED_TORCH_LOWP_SEED12'and ref['completed_cases']==ref['passed_cases']==12 and ref['completed_stages']==48,'actual complete fixed reference')
    need(ref['site_before']==ref['site_after']and ref['input_bindings_before']==ref['input_bindings_after'],'actual full reference before/after')
    for spec,want in zip(plan['cases'],ref['cases']): need(enc(spec)==enc(want['spec'])and len(want['stages'])==4,'all exact reference cases')
    prep=ROOT/'prepared';prep.mkdir(parents=True,exist_ok=False)
    files={
        'CHECK_NATIVE_LOWP_SEED12.v1.py':new,
        'RUN_NATIVE_LOWP_SEED12_ONCE.v1.py':outer,
        'SUM_COMMON.py':basis['common'],
        'PROC_EXIT_NATIVE_HELPERS.v2.py':basis['helper'],
        'PROC_EXIT_PIPE_SUPERVISOR.v3.py':basis['supervisor'],
        'PLAN_LOWP_SEED12.v1.json':basis['plan'],
        'FIXED_REFERENCE12_REPORT.json':basis['reference']}
    for name,body in files.items(): put(prep/name,body.encode())
    rows={name:dict(path=str(prep/name),content=pin(body.encode()))for name,body in files.items()}
    q['worker']=rows['CHECK_NATIVE_LOWP_SEED12.v1.py'];q['plan']=rows['PLAN_LOWP_SEED12.v1.json'];q['reference']=rows['FIXED_REFERENCE12_REPORT.json']
    q['control_inputs']=[rows[name]for name in('RUN_NATIVE_LOWP_SEED12_ONCE.v1.py','SUM_COMMON.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PLAN_LOWP_SEED12.v1.json','FIXED_REFERENCE12_REPORT.json')]+[q[key]for key in('image_binding','machine','client_manifest')]
    q['schema']=z;q['output']=str(ROOT/'result');q['persistent_report']=str(ROOT/'REPORT.json');q['worker_report_path']=str(ROOT/'result'/'REPORT.json');q['expected_worker_status']='PASS_COMPLETE_NATIVE_LOWP_SEED12'
    unchanged=set(q)-{'worker','plan','reference','control_inputs','schema','output','persistent_report','worker_report_path','expected_worker_status'}
    need(all(enc(q[k])==enc(oq[k])for k in unchanged),'all other complete request values unchanged')
    qraw=enc(q);put(ROOT/'REQUEST.json',qraw)
    relation=dict(schema='heptatorch.lowp-explicit-seed12.native-original-control-inverse.v1',status='PASS_COMPLETE_SOURCE_CONTROL_INVERSE_ONLY',
        worker=dict(before=pin(old.encode()),after=pin(new.encode()),before_body=old,after_body=new,edits=edits,entire_inverse_equal=True,
                    preserved_complete_functions=['load','content_pair','_check_fallback_client_sources','run_case.observe']),
        outer=dict(before=pin(outer_old.encode()),after=pin(outer.encode()),before_body=outer_old,after_body=outer,edits=[dict(before=a,after=z,count=1)],entire_inverse_equal=True),
        request=dict(before=pin(basis['old_request'].encode()),after=pin(qraw),before_body=basis['old_request'],after_body=qraw.decode(),unchanged_keys=sorted(unchanged)),
        common=dict(original_fixed_reference_common=pin(basis['common'].encode()),changed_from_that_reference=False),
        immutable_plan=pin(basis['plan'].encode()),immutable_reference=pin(basis['reference'].encode()),
        supervision=dict(original_v3=pin(basis['supervisor'].encode()),unchanged=True,limits=q['limits']),
        observation_extension='Only the planned untracked seed handle with exact dtype5/6, shape, stride, offset, storage element extent and typed width2 may use the existing adjacent 13/status7 to 147/action2 to 96/action6 source-defined fallback; 41 release and all53/57 errors remain strict.',
        native_HIA_executed=False,Torch_executed=False,source_VM_executed=False)
    relraw=enc(relation);put(ROOT/'COMPLETE_CONTROL_INVERSE.json',relraw)
    report=dict(status='PASS_COMPLETE_FROZEN_LOWP_SEED12_NATIVE_PREPARATION',native_HIA_executed=False,Torch_executed=False,source_VM_executed=False,
        request=dict(path=str(ROOT/'REQUEST.json'),content=pin(qraw)),complete_inverse=dict(path=str(ROOT/'COMPLETE_CONTROL_INVERSE.json'),content=pin(relraw)),
        files={name:pin(body.encode())for name,body in files.items()},whole_binding=pin(brraw),whole_source_native_inputs=316,
        client16_unchanged=True,actual_reference12=pin(basis['reference'].encode()),cases=12,stages=48,
        cpu_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,
        limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
    need(report['cpu_seconds']<=10 and report['wall_seconds']<=15,'original preparation budget')
    put(ROOT/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
