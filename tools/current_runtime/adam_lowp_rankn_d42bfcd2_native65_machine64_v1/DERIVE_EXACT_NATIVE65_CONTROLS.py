#!/usr/bin/env python3
"""Derive one new runtime-bound original65 control; no native execution."""
from pathlib import Path
import ast,hashlib,json
B=Path('/workspace/library-files/heptatorch-execution-cp175')
OLD=B/'source/adam-lowp-rankn-fb49ad9f-native65-machine64-v1'
R=B/'source/adam-lowp-rankn-d42bfcd2-native65-machine64-v1'
P=B/'owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return pin(b)
def pair(p,b):
 z=p.read_bytes();assert pin(z)==b;return z
old=pair(OLD/'RUN_LOWP_RANKN_NATIVE65_ONCE.py',{'bytes':12251,'sha256':'455a93d1b30f60acb3f71f9e05f0c9402d8c6061a84f67dcea4e7769e8c8bc61','git_blob_sha':'57e29749011c716bbc96733fc85c2c7620d977a4'})
before=old.decode()
edits=[
 ('/owner/adam-lowprecision-rankn-v1/actual-source-planner-v1/result/package','/owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result/package'),
 ('nativefb49ad9f-lowp-adam-rankn-local-v1','natived42bfcd2-lowp-adam-rankn-local-v1'),
 ('{"bytes":33807,"sha256":"b091ce37e32e48298bd6f0b3e92cdfaf766dfd2328bbe8d191d12951eb33bfa0"}','{"bytes":36380,"sha256":"b415729c28f54fa75e26812672b8bb45d9ebd56d94d22e40dc860915b47ffc34"}'),
 ('{"bytes":16095469,"sha256":"fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80"}','{"bytes":16105630,"sha256":"d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395"}'),
 ('{"blocks":44985,"functions":4627,"instructions":212917,"units_planned":64}','{"blocks":45024,"functions":4633,"instructions":213059,"units_planned":64}'),
 ('build["complete_core_bodies_matched"]==4627','build["complete_core_bodies_matched"]==4633'),
 ('exactfb49ad9f high-rank low-precision Adam runtime','exactd42bfcd2 scoped-metadata low-precision Adam runtime'),
 ('heptatorch.currentfb49ad9f-lowprecision-adam-rankn.new-local-original65-diagnostic.v1','heptatorch.currentd42bfcd2-lowprecision-adam-rankn.new-local-original65-diagnostic.v1')
]
after=before;rows=[]
for a,b in edits:
 n=after.count(a);assert n==(2 if a.startswith('{"blocks"') else 1),(a,n);assert b not in after
 rows.append({'before':a,'after':b,'occurrences':n});after=after.replace(a,b)
inverse=after
for a,b in reversed(edits):inverse=inverse.replace(b,a)
assert inverse==before
ast.parse(after)
put(R/'ORIGINAL_FB49_NATIVE65_CONTROLLER.py',old)
nativepin=put(R/'RUN_LOWP_RANKN_NATIVE65_ONCE.py',after.encode())
relation={'schema':'heptatorch.d42bfcd2.native65-runtime-binding-inverse.v1','before':{'text':before,**pin(old)},'after':{'text':after,**nativepin},'edits':rows,'full_reverse_equal':True,'original_algorithms_and14caps_unchanged':True,'original_wall_seconds':600,'original_per_tool_wall_seconds':120,'original_AS_bytes':4294967296,'native_executed':False,'VM_resource_failure_not_transferred':True}
put(R/'COMPLETE_NATIVE_CONTROLLER_INVERSE.json',enc(relation))
preflight="""from pathlib import Path
import ast,hashlib,json,resource,signal,sys,time,types
R=Path(__R__)
P=Path(__P__)
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90)
start=time.monotonic();cpu=time.process_time();b=(R/'RUN_LOWP_RANKN_NATIVE65_ONCE.py').read_bytes()
assert len(b)==__NB__ and hashlib.sha256(b).hexdigest()==__NS__
ast.parse(b);m=types.ModuleType('_lowp_native_inputs_only');m.__file__=str(R/'RUN_LOWP_RANKN_NATIVE65_ONCE.py');exec(compile(b,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
profile,inputs=m.inspect_inputs();assert not m.OUT.exists()
raw,row=m.read(P/'REPORT.json',{'bytes':2495,'sha256':'b37a2da013608e63c1c6db0ade34a8b4c8d80df1735cc446b4054872469d2584'})
s=json.loads(raw);assert s['status']=='PASS_COMPLETE113_SCOPED_METADATA_SOURCE_ONLY' and {k:s[k] for k in ('functions','blocks','instructions')}=={k:profile['source_counts'][k] for k in ('functions','blocks','instructions')} and s['units']==profile['source_counts']['units_planned']
assert s['profile']==m.EXPECTED_PROFILE and s['runtime']==m.SOURCE and s['all_original14_limits']==m.LIMITS and s['whole_inverse_equal'] is True and s['native_or_VM_or_Torch_executed'] is False
assert s['complete113_files']==113 and s['limits']=={'AS':2147483648,'CPU':60,'wall':90} and s['hard_cgroup_qualification'] is False and s['application_qualification'] is False and s['whole_Owner_qualification'] is False
extra={}
for name,p,w in [('entry',P/'ENTRY.py',{'bytes':11421,'sha256':'a9ba5b98b48bbd8ff4a0288a349b63c9afb2fd88e4bec9d647420a5ebfe9fc73'}),('source_terminal',P.parent/'TERMINAL.json',{'bytes':734,'sha256':'6386b6306e1fc90445abfe5b3f3468a2aa20e2d9c7d1c19fa166c84a3c9aa9af'}),('source_request',P.parent/'REQUEST.json',{'bytes':1185,'sha256':'a33088ea6df831d2356f86c4442e629b89c42d0f8df80f00b67c692e3b23ab1f'})]:
 z,e=m.read(p,w);extra[name]={'bytes':z,'entity':e}
terminal=json.loads(extra['source_terminal']['bytes']);request=json.loads(extra['source_request']['bytes'])
assert terminal['status']=='PASS_SOURCE_ONLY' and terminal['exit_code']==0 and terminal['wait_returned'] is True and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True and terminal['timed_out'] is False and terminal['process_group_absent'] is True
assert terminal['original_limits']==request['inner_limits']==s['limits'] and terminal['native_VM_Torch'] is False and terminal['child_cpu_seconds']<=60 and terminal['wall_seconds']<=90
assert request['argv'][-2:]==['--output',str(P)] and request['single_child'] is True and request['native_VM_Torch'] is False and request['outer_transport_wall']==100
for role in ('stdout','stderr'):
 z,e=m.read(P.parent/(role+'.bin'),terminal[role]);extra['source_'+role]={'bytes':z,'entity':e}
assert not extra['source_stderr']['bytes']
for name,e in list(inputs.items()):assert m.read(Path(name),e)[1]==e
for role,item in extra.items():assert m.read(Path(item['entity']['path']),item['entity'])[1]==item['entity']
report={'schema':'heptatorch.lowp-rankn-d42bfcd2.native-input-admission.v1','status':'PASS_COMPLETE113_AND_NATIVE_FIXED_INPUTS','whole_inputs':inputs,'original_source_gate':row,'original_source_execution':{k:v['entity'] for k,v in extra.items()},'profile':m.EXPECTED_PROFILE,'source':m.SOURCE,'counts':profile['source_counts'],'all_inputs_physically_reread_equal':True,'native_started':False,'machine_started':False,'aggregate_cgroup_qualification':False,'runtime_qualified':False,'VM_failure_not_transferred':True,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
assert report['CPU_seconds']<=60 and report['wall_seconds']<=90
p=m.put(R/'PRE_NATIVE_INPUT_ADMISSION.json',report);signal.alarm(0);print(json.dumps({'status':report['status'],'report':p,'counts':report['counts'],'CPU_seconds':report['CPU_seconds'],'wall_seconds':report['wall_seconds']},sort_keys=True))
"""
for a,b in [('__R__',repr(str(R))),('__P__',repr(str(P))),('__NB__',str(nativepin['bytes'])),('__NS__',repr(nativepin['sha256']))]:
 assert preflight.count(a)==1;preflight=preflight.replace(a,b)
ast.parse(preflight);oldpre=(OLD/'PREPARE_NATIVE_INPUTS.py').read_bytes()
put(R/'PREPARE_NATIVE_INPUTS.py',preflight.encode())
put(R/'COMPLETE_PREFLIGHT_INVERSE.json',enc({'schema':'heptatorch.d42bfcd2.preflight-whole-replacement-inverse.v1','before':{'text':oldpre.decode(),**pin(oldpre)},'after':{'text':preflight,**pin(preflight.encode())},'inverse':'replace the complete new text by the complete before text; both full pins are exact','reason':'new source report schema has no all_fixed_inputs_unchanged claim; independently reread every native input and bind the exact completed source request, terminal, entry and dual streams; original resource and full113 predicates retained','native_started':False}))
wrapper=(OLD/'RUN_BOUNDED.py').read_bytes();put(R/'RUN_BOUNDED.py',wrapper)
files={p.name:pin(p.read_bytes()) for p in sorted(R.iterdir()) if p.is_file()}
put(R/'COMPLETE_ACTUAL_MATERIALIZATION.json',enc({'status':'PASS_EXACT_NEW_NATIVE65_BINDINGS_ONLY','files':files,'source_package':str(P/'package'),'source_counts':{'functions':4633,'blocks':45024,'instructions':213059,'units_planned':64},'native_started':False,'VM_failure_not_transferred':True}))
print(json.dumps({'status':'PASS_EXACT_NATIVE_CONTROLS_DERIVATION_ONLY','native':nativepin,'files':len(files)},sort_keys=True))
