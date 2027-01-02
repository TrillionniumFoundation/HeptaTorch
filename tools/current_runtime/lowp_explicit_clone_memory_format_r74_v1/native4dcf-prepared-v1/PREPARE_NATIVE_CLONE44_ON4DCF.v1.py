#!/usr/bin/env python3
"""Restore frozen reference bytes and prepare clone44 for the exact4dcf native image; no application execution."""
import ast,base64,hashlib,json,os,resource,signal,stat,time,zipfile,zlib,io
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
cpu=time.process_time();wall=time.monotonic()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phys(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular input');return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
inputs={}
def read(p,w,physical=None):
 v=phys(p)
 if physical is not None:need(v==[str(x)for x in physical],'actual qualified physical input '+str(p))
 b=p.read_bytes();need(phys(p)==v and all(pin(b)[k]==w[k]for k in('bytes','sha256')),'whole stable qualified input '+str(p))
 if 'git_blob_sha'in w:need(pin(b)['git_blob_sha']==w['git_blob_sha'],'complete Git content '+str(p))
 inputs[str(p)]=(v,pin(b));return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only write')
 need(p.read_bytes()==b,'whole output readback');return pin(b)
R=Path('/home/qq/HeptaTorch-work/owner-lowp-clone-memory-format-r74-v1')
O=R/'prepared-native44-on4dcf-v1';O.mkdir(exist_ok=False)
pins=json.loads("{\"binding\":{\"path\":\"/home/qq/HeptaTorch-work/root-4dcfd0d7-native-r72-v1/native-binding-v1/NATIVE_IMAGE_BINDING.json\",\"content\":{\"bytes\":263356,\"sha256\":\"b2b105b896e53aebb1b40f89f26c77668b349c73328596475500c6f060e52f3f\",\"git_blob_sha\":\"d80b9de5750a3005e509403327853d18bc58f7d1\"}},\"machine\":{\"path\":\"/home/qq/HeptaTorch-work/root-4dcfd0d7-native-r72-v1/machine-controls-v2/result/REPORT.json\",\"content\":{\"bytes\":149874,\"sha256\":\"e4637a920733b2c6511f622578c2f4a0d402efba40458d151e9fd936677374f5\",\"git_blob_sha\":\"18b11c4d252283648f6cc485add879fcf7442761\"}},\"image\":{\"bytes\":16482304,\"sha256\":\"be5e355ac40e6ef6328b2bad329f9e7aa1ff29d399a5e78bcfeb371e8e64249c\"},\"schema\":\"heptatorch.exact4dcfd0d7.native65-image-binding.v1\"}")
relation=json.loads("{\n  \"schema\": \"heptatorch.clone44.native4dcf-worker-identity-relation.v1\",\n  \"parent\": {\n    \"bytes\": 26261,\n    \"sha256\": \"c4307e6ccccde82abbfb15257ef4fc7cf7373fa771f4af4f27a422ea4ab6c65e\",\n    \"git_blob_sha\": \"7d9363a4bf73b8dcf9df4ec2ac4357ddde11e2bc\"\n  },\n  \"candidate\": {\n    \"bytes\": 26330,\n    \"sha256\": \"436b6757777c34b918d21d032b286e79f10acf4e68e3859e5483dd668b2da469\",\n    \"git_blob_sha\": \"63e10263fe2754dc01739259e9911f8341966e6f\"\n  },\n  \"edits\": [\n    {\n      \"before\": \"IMAGE=(0,'UNBOUND_ROOT_IMAGE')\",\n      \"after\": \"IMAGE=(16482304,'be5e355ac40e6ef6328b2bad329f9e7aa1ff29d399a5e78bcfeb371e8e64249c')\"\n    },\n    {\n      \"before\": \"'UNBOUND_ROOT_NATIVE_BINDING_SCHEMA'\",\n      \"after\": \"'heptatorch.exact4dcfd0d7.native65-image-binding.v1'\"\n    }\n  ],\n  \"whole_forward_inverse_exact\": true,\n  \"all6_nonmain_functions_identical\": true,\n  \"main_only_schema_string_changed\": true,\n  \"original_source_profile_counts_client_reference_and_resources_unchanged\": true\n}\n")
carrier=read(R/'COMPLETE_REFERENCE44_CARRIER.v1.json',json.loads("{\"bytes\":250549,\"sha256\":\"3c8e47ddc27258d7ce6a27e0186ae1d3987b3634cb556e20bc13086c0848a49b\"}"))
carrier=json.loads(carrier);archive=base64.b64decode(carrier['content_base64'],validate=True);need(pin(archive)==carrier['archive'],'whole68 archive content')
indexraw=read(R/'REFERENCE44_INDEX.v1.json',json.loads("{\"bytes\":36261,\"sha256\":\"2fd41398bf85a6811e0f6503f1bd9fa65502a6c63dc4afa670aeb45ff24bb455\"}"));index=json.loads(indexraw)
need(index['archive']==pin(archive)and len(index['members'])==68 and index['decoded_bytes']==2562994,'whole original population')
decoded={}
with zipfile.ZipFile(io.BytesIO(archive))as z:
 need(z.namelist()==[m['path']for m in index['members']],'all ordered original members')
 for m in index['members']:
  n=m['path'];p=Path(n);need(not p.is_absolute()and'..'not in p.parts,'safe original path');b=z.read(n);need(pin(b)==m['content'],'every original member SHA')
  decoded[n]=b;target=O/'reference-originals'/n;put(target,b);os.chmod(target,int(m['mode']));os.utime(target,ns=(int(m['mtime_ns']),int(m['mtime_ns'])));need(pin(target.read_bytes())==m['content'],'complete restored bytes after metadata')
reference_path=O/'reference-originals/actual-reference44-v1/result/REPORT.json';reference=json.loads(decoded['actual-reference44-v1/result/REPORT.json'])
terminal=json.loads(decoded['actual-reference44-v1/process/TERMINAL.json'])
need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_CLONE_COHORT'and reference['completed_cases']==reference['passed_cases']==44 and reference['completed_stages']==132,'complete original44/132 oracle')
need(terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['cleanup_complete']and terminal['protocol_pass'],'original actual strict terminal')
need(reference['site_before']==reference['site_after']and reference['site_before']['files']==15400 and reference['site_before']['bytes']==794430212,'two complete original fixed-site audits')
D=O/'prepared';D.mkdir()
worker0=decoded['reference-controls-v1/CHECK_CLONE44.py'].decode();need(pin(worker0.encode())==relation['parent'],'whole original worker')
worker=worker0
for e in relation['edits']:need(worker.count(e['before'])==1,'exact identity edit once');worker=worker.replace(e['before'],e['after'],1)
need(pin(worker.encode())==relation['candidate'],'whole fixed new worker')
back=worker
for e in reversed(relation['edits']):need(back.count(e['after'])==1,'exact reverse identity edit once');back=back.replace(e['after'],e['before'],1)
need(back==worker0,'whole worker forward and inverse')
def funcs(s):
 return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
before=funcs(worker0);after=funcs(worker)
need(set(before)==set(after)and all(before[n]==after[n]for n in before if n!='main'),'all six non-main function ASTs unchanged')
def ftext(s,n):
 a=ast.parse(s);f=next(x for x in a.body if isinstance(x,ast.FunctionDef)and x.name==n);return ''.join(s.splitlines(keepends=True)[f.lineno-1:f.end_lineno])
need(all(ftext(worker0,n)==ftext(worker,n)for n in before if n!='main'),'all six complete non-main texts unchanged')
controls={}
controls['CHECK_CLONE44.py']=put(D/'CHECK_CLONE44.py',worker.encode())
for n in ['RUN_CLONE44_ONCE.py','PLAN44.json','SUM_COMMON.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py']:
 b=decoded['reference-controls-v1/'+n];controls[n]=put(D/n,b)
 if n.endswith('.py'):ast.parse(b,filename=n)
controls['COMPLETE_NATIVE_WORKER_INVERSE.json']=put(D/'COMPLETE_NATIVE_WORKER_INVERSE.json',enc(relation))
controls['ORIGINAL_REFERENCE_WORKER.py']=put(D/'ORIGINAL_REFERENCE_WORKER.py',worker0.encode())
brraw=read(Path(pins['binding']['path']),pins['binding']['content']);br=json.loads(brraw)
need(br['schema']==pins['schema']and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','actual root binding')
need(br['source_counts']==dict(functions=4740,blocks=45915,instructions=218197,units_planned=64)and br['source_units']==64 and br['completed_native_processes']==65 and len(br['checked_inputs'])==316 and len(br['whole64_objects'])==64 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'complete original source/build populations')
need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==(16481275,'4dcfd0d79523bca6759272e183e1549c72e8260e35f8f8714bbd5696e27b729a'),'exact4dcf source')
need((br['profile']['content']['bytes'],br['profile']['content']['sha256'])==(68093,'4c8679b556fe4ae32b803662438698739b77e24dd21ec6c467a4dff97a1240fd'),'exact4dcf PROFILE')
need((br['image']['content']['bytes'],br['image']['content']['sha256'])==(16482304,'be5e355ac40e6ef6328b2bad329f9e7aa1ff29d399a5e78bcfeb371e8e64249c'),'exact actual image')
for item in br['checked_inputs']:read(Path(item['path']),item['content'],item['physical'])
mraw=read(Path(pins['machine']['path']),pins['machine']['content']);machine=json.loads(mraw)
need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['all64_machine_frames_decoded']is True and machine['imported_call_occurrences']==28099 and machine['native']['sha256']==br['image']['content']['sha256'],'complete same-image MACHINE64')
client=R/'client-source-v1/client';mp=R/'client-source-v1/CLIENT16_MANIFEST.json';mb=read(mp,dict(bytes=3506,sha256='da2060a1875090fc751a32537b84b16bc21f1c279a2ba35bed81ae1362512e50'));manifest=json.loads(mb)
need(manifest['schema']=='heptatorch.client16.lowp-clone-explicit-format.v1'and len(manifest['files'])==16,'exact candidate16 manifest')
need(set(manifest['files'])=={p.relative_to(client).as_posix()for p in client.rglob('*.py')},'complete physical candidate16 population')
for n,w in manifest['files'].items():ast.parse(read(client/n,w),filename=n)
need(manifest['files']['heptatorch/_tensor.py']==dict(bytes=205111,sha256='257f6509726f8c4d731c463a585e4e12213ab1183d7ebf4c234cb803cec62528',git_blob_sha='22e241e9a27e7693b3ef6b071c2a5a7ffa6e1e62'),'only frozen clone candidate admitted')
original_request=decoded['reference-controls-v1/REFERENCE_REQUEST.v1.json'];oldq=json.loads(original_request);plan=json.loads((D/'PLAN44.json').read_bytes())
need(len(reference['cases'])==44 and len(plan['cases'])==44 and all(x['spec']==y for x,y in zip(reference['cases'],plan['cases'])),'whole fixed reference specs in order')
ci=[dict(path=str(D/n),content=p)for n,p in controls.items()]+[dict(path=str(reference_path),content=pin(reference_path.read_bytes())),dict(path=str(mp),content=pin(mb)),pins['binding'],pins['machine']]
q=dict(schema=oldq['schema'],identity='owner-clone44-native-exact4dcf-r74-v1',kind='candidate-native',limits=oldq['limits'],cohort_name=oldq['cohort_name'],cohort=oldq['cohort'],worker=dict(path=str(D/'CHECK_CLONE44.py'),content=controls['CHECK_CLONE44.py']),control_inputs=ci,plan=dict(path=str(D/'PLAN44.json'),content=controls['PLAN44.json']),reference=dict(path=str(reference_path),content=pin(reference_path.read_bytes())),client=str(client),client_manifest=dict(path=str(mp),content=pin(mb)),image_binding=pins['binding'],machine=pins['machine'],output=str(O/'run-v1/result'),worker_report_path=str(O/'run-v1/result/REPORT.json'),persistent_report=str(O/'ACTUAL_NATIVE44_REPORT.v1.json'),expected_worker_status='PASS_COMPLETE_NATIVE_CLONE_COHORT',expected_native_sha256=br['image']['content']['sha256'],automatic_retry=False)
need(q['limits']==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)and q['cohort']==dict(cases=44,stages=132),'unchanged original resources and cohort')
qb=enc(q);qp=put(O/'REQUEST.json',qb)
request_inverse=dict(schema='heptatorch.clone44.reference-to-native-request-complete-relation.v1',before=original_request.decode(),after=qb.decode(),before_pin=pin(original_request),after_pin=qp,whole_text_forward_inverse=True,unchanged_limits=q['limits']==oldq['limits'],unchanged_PLAN_content=q['plan']['content']==oldq['plan']['content'],new_role='candidate-native',root_only_application_launcher=True,reference_rerun=False)
irp=put(O/'COMPLETE_REQUEST_INVERSE.json',enc(request_inverse))
for p,(v,w)in inputs.items():need(phys(Path(p))==v and pin(Path(p).read_bytes())==w,'all admitted original inputs unchanged')
observed=put(O/'COMPLETE_ADMITTED_INPUTS.json',enc(dict(inputs=[dict(path=p,content=w,physical_decimal_strings=v)for p,(v,w)in inputs.items()])))
report=dict(schema='heptatorch.clone44.exact4dcf.native-controls-preparation.v1',status='PASS_FULL_REFERENCE_RESTORE_WORKER_INVERSE_AND_ACTUAL_NATIVE_INPUT_PREFLIGHT',request=qp,request_inverse=irp,worker=controls['CHECK_CLONE44.py'],worker_inverse=controls['COMPLETE_NATIVE_WORKER_INVERSE.json'],binding=pins['binding'],machine=pins['machine'],source=br['runtime']['content'],profile=br['profile']['content'],image=br['image']['content'],client_manifest=pin(mb),controls=controls,original_reference_members_restored=68,reference_report=pin(reference_path.read_bytes()),unchanged_case_specs=44,unchanged_reference_stages=132,original_native_inputs=316,source_counts=br['source_counts'],imported_calls=28099,all6_nonmain_functions_text_identical=True,source_and_parent_client_unchanged=True,complete_admitted_inputs=observed,admitted_files=len(inputs),limits=dict(CPU_seconds=10,alarm_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19),application_limits=q['limits'],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,native_execution=False,Torch_execution=False,HIA_VM_execution=False)
rp=put(O/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=rp,request=qp,request_inverse=irp,complete_admitted_inputs=observed,admitted_files=len(inputs),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'])))
