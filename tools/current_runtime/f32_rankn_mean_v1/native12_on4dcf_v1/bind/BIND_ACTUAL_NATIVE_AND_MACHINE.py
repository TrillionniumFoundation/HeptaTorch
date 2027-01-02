#!/usr/bin/env python3
"""Fix three observed native target constants and request identities; read-only full-input preflight."""
import ast,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
I=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/source-f32-rankn-mean-native12-on4dcf-r72-v1\",\"worker_template\":{\"bytes\":17460,\"sha256\":\"adae18bc2a81eaea35e341c6afa7b4d90ce4f81f857b8a5ca9910e7e2261929b\"},\"request_template\":{\"bytes\":7795,\"sha256\":\"e6b300e5c7b180fd08929437a5d95625aa18e84b02e31beefbf6205b8bf7c25f\"},\"helper\":{\"bytes\":43508,\"sha256\":\"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13\"},\"binding\":{\"path\":\"/home/qq/HeptaTorch-work/root-4dcfd0d7-native-r72-v1/native-binding-v1/NATIVE_IMAGE_BINDING.json\",\"content\":{\"bytes\":263356,\"sha256\":\"b2b105b896e53aebb1b40f89f26c77668b349c73328596475500c6f060e52f3f\"}},\"machine\":{\"path\":\"/home/qq/HeptaTorch-work/root-4dcfd0d7-native-r72-v1/machine-controls-v2/result/REPORT.json\",\"content\":{\"bytes\":149874,\"sha256\":\"e4637a920733b2c6511f622578c2f4a0d402efba40458d151e9fd936677374f5\"}},\"source_counts\":{\"functions\":4740,\"blocks\":45915,\"instructions\":218197,\"units_planned\":64},\"source\":{\"bytes\":16481275,\"sha256\":\"4dcfd0d79523bca6759272e183e1549c72e8260e35f8f8714bbd5696e27b729a\"},\"profile\":{\"bytes\":68093,\"sha256\":\"4c8679b556fe4ae32b803662438698739b77e24dd21ec6c467a4dff97a1240fd\"},\"image\":{\"path\":\"/home/qq/HeptaTorch-work/root-4dcfd0d7-native-r72-v1/native65/cold/heptatorch\",\"content\":{\"bytes\":16482304,\"sha256\":\"be5e355ac40e6ef6328b2bad329f9e7aa1ff29d399a5e78bcfeb371e8e64249c\",\"git_blob_sha\":\"87aed2d1403e27bded1f52fbf939def68fa5e2a0\"}}}")
R=Path(I['root'])
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w):
 p=Path(p);s=p.stat();need(p.is_file()and not p.is_symlink(),'regular full input');b=p.read_bytes();need(p.stat()==s,'stable full input')
 need(len(b)==w['bytes']and pin(b)['sha256']==w['sha256'],'frozen full input '+str(p));return b
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole new record')
start=time.monotonic()
wb=read(R/'controls/CHECK_MEAN12_NATIVE.v2.template.py',I['worker_template']);qr=read(R/'controls/REQUEST_MEAN12.template.json',I['request_template']);q=json.loads(qr)
hb=read(R/'controls/PROC_EXIT_NATIVE_HELPERS.v2.py',I['helper'])
sp=importlib.util.spec_from_file_location('mean_native_bound_original_helpers',R/'controls/PROC_EXIT_NATIVE_HELPERS.v2.py');P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
brraw=read(I['binding']['path'],I['binding']['content']);mrraw=read(I['machine']['path'],I['machine']['content']);br=json.loads(brraw);machine=json.loads(mrraw)
need(br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'original native65/14cap binding')
need(P.strict_equal(br['source_counts'],I['source_counts'])and br['runtime']['content']['bytes']==I['source']['bytes']and br['runtime']['content']['sha256']==I['source']['sha256'],'exact new complete source')
need(br['profile']['content']['bytes']==I['profile']['bytes']and br['profile']['content']['sha256']==I['profile']['sha256'],'exact complete profile')
need(br['image']['path']==I['image']['path']and br['image']['content']==I['image']['content'],'observed fresh image')
need(br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'all fresh original65')
need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==I['image']['content']['sha256']and machine['imported_call_occurrences']==28099 and machine['all64_machine_frames_decoded']is True,'same observed image all64 machine')
need(len(br['checked_inputs'])>0 and len({r['path']for r in br['checked_inputs']})==len(br['checked_inputs']),'unique complete physical bindings')
for r in br['checked_inputs']:
 got=P.binding(Path(r['path']));need(got['content']==r['content']and list(got['physical'])==r['physical'],'all native input bytes and physical identities')
edits=[
 dict(before="IMAGE=(0, 'UNBOUND_MEAN_IMAGE')\n",after="IMAGE="+repr((I['image']['content']['bytes'],I['image']['content']['sha256']))+"\n"),
 dict(before="BINDING_SCHEMA='UNBOUND_MEAN_BINDING'\n",after="BINDING_SCHEMA="+repr(br['schema'])+"\n"),
 dict(before="BINDING_INPUT_COUNT=0\n",after="BINDING_INPUT_COUNT="+str(len(br['checked_inputs']))+"\n")]
new=wb.decode()
for e in edits:need(new.count(e['before'])==1,'one target constant');new=new.replace(e['before'],e['after'])
rev=new
for e in reversed(edits):need(rev.count(e['after'])==1,'one inverse constant');rev=rev.replace(e['after'],e['before'])
need(rev.encode()==wb,'complete worker inverse');ast.parse(new,filename='CHECK_MEAN12_NATIVE.py')
oldq=json.loads(qr)
q['worker']=dict(path=str(R/'controls/CHECK_MEAN12_NATIVE.py'),content=pin(new.encode()))
q['image_binding']=dict(path=I['binding']['path'],content=pin(brraw));q['machine']=dict(path=I['machine']['path'],content=pin(mrraw))
for k in ('worker','image_binding','machine'):
 q['control_inputs']=[q[k]if x['path']==oldq[k]['path']else x for x in q['control_inputs']]
need(q['expected_native_sha256']==I['image']['content']['sha256'],'original observed image request')
need(q['limits']==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)and q['cohort']==dict(cases=12,stages=36),'unchanged original application contract')
need(len(q['control_inputs'])==len(oldq['control_inputs'])==15,'all original prepared controls preserved')
for row in q['control_inputs']:
 if row['path']!=q['worker']['path']:read(row['path'],row['content'])
need(q['worker']['path'] not in [x['path']for x in q['control_inputs'][1:]],'unique final worker binding')
cm=json.loads(read(q['client_manifest']['path'],q['client_manifest']['content']));client=Path(q['client'])
need(set(cm)=={'schema','files'}and cm['schema']=='heptatorch.client16.frozen-mean-candidate.v1','exact manifest envelope')
need(set(cm['files'])=={str(p.relative_to(client))for p in client.rglob('*.py')}and len(cm['files'])==16,'complete client16 inventory')
for n,w in cm['files'].items():read(client/n,w)
need(read(I['binding']['path'],I['binding']['content'])==brraw and read(I['machine']['path'],I['machine']['content'])==mrraw,'unchanged original binding and machine')
for r in br['checked_inputs']:
 got=P.binding(Path(r['path']));need(got['content']==r['content']and list(got['physical'])==r['physical'],'all native inputs unchanged after preflight')
finalq=enc(q);relation=dict(schema='heptatorch.mean12.final-observed-target.complete-control-inverse.v1',complete_worker_before=wb.decode(),complete_worker_after=new,worker_before=pin(wb),worker_after=pin(new.encode()),worker_edits=edits,complete_inverse_equal=True,complete_request_before=qr.decode(),complete_request_after=finalq.decode(),request_before=pin(qr),request_after=pin(finalq),request_fields_changed=['worker','image_binding','machine','control_inputs:the_same_three_records_only'],original_limits=q['limits'],original_cohort=q['cohort'],bindings=I,qualified_native_application=False)
put(R/'controls/CHECK_MEAN12_NATIVE.py',new.encode());put(R/'REQUEST_MEAN12_NATIVE.v1.json',finalq);put(R/'FINAL_CONTROL_RELATION.json',enc(relation))
report=dict(schema='heptatorch.mean12.final-readonly-preflight.v1',status='PASS_OBSERVED_TARGET_FULL_INPUTS_AND_EXACT_CONTROL_INVERSE',checked_native_inputs=len(br['checked_inputs']),client_files=16,fixed_controls=len(q['control_inputs']),worker=q['worker'],request=dict(path=str(R/'REQUEST_MEAN12_NATIVE.v1.json'),content=pin(finalq)),full_relation=pin(enc(relation)),image_binding=q['image_binding'],machine=q['machine'],actual_image=I['image'],CPU_seconds=time.process_time(),wall_seconds=time.monotonic()-start,original_preparation_limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),native_application_started=False,SOURCE_or_MACHINE_or_Torch_executed=False,whole_MACHINE_proof_independent_root_review_required=True)
put(R/'FINAL_PREPARATION_REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
