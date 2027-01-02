#!/usr/bin/env python3
"""Read-only admission of the new compiler-only complete113 and actual source process."""
from pathlib import Path
import hashlib,json,resource,signal,sys,time,types
B=Path('/workspace/library-files/heptatorch-execution-cp175');D=B/'source/frame-disp8-compiler-v1';R=D/'runtime-e15765-v1'
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));signal.alarm(90)
start=time.monotonic();cpu=time.process_time()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
raw=(R/'RUN_NATIVE65_ONCE.py').read_bytes()
assert pin(raw)=={'bytes':12259,'sha256':'b8ef5cc1164cf0e991804e013b32ad2aba9d33b6875f52e97418e077b00f1fc3'}
m=types.ModuleType('_exact_new_disp8_native_inputs');m.__file__=str(R/'RUN_NATIVE65_ONCE.py');exec(compile(raw,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
profile,watched=m.inspect_inputs();assert not m.OUT.exists()
extra={}
def whole(p,w=None):
 b,r=m.read(p,w);extra[str(p)]=r;return b
report=json.loads(whole(D/'runtime-e157-binding-v1/REPORT.json',{'bytes':195638,'sha256':'c3023992c4b8d1bd1fa42859746e6b734a16247f18b71afa141cb625877cc9ae'}))
assert report['status']=='PASS_COMPLETE113_COMPILER_BINDING_ONLY' and report['native_executed']is False and report['runtime_qualified']is False and report['full_SOURCE_admission']is None
assert all(report['source_check'][k]==v for k,v in profile['source_counts'].items()) and report['source_check']['complete_core_bodies_matched']==4634 and report['source_check']['source_sha256']==m.SOURCE['sha256']
assert len(report['new113'])==113
for name,row in report['new113'].items():
 b,r=m.read(Path(row['path']),row);assert r==row and r['path']==str(m.PACKAGE/name) and r==watched[r['path']]
for name,row in report['tools'].items():
 b,r=m.read(Path(row['path']),row);assert r==row and r==watched[r['path']]
pr=json.loads(whole(Path(report['complete_relation']['path']),report['complete_relation']))
assert pr['whole_forward_and_inverse']is True and pr['all111_other_bodies_equal']is True
before=json.loads(pr['before_profile_complete_utf8']);after=json.loads(pr['after_profile_complete_utf8'])
assert m.enc(after)==m.enc(profile)
trial=json.loads(pr['after_profile_complete_utf8']);trial['builder']['sha256']=before['builder']['sha256'];trial['toolchain']['compiler']=before['toolchain']['compiler'];assert m.enc(trial)==m.enc(before)
a=pr['builder_literal_before'];z=pr['builder_literal_after'];old=pr['before_builder_complete_utf8'];new=pr['after_builder_complete_utf8']
assert old.count(a)==new.count(z)==1 and old.replace(a,z)==new and new.replace(z,a)==old
assert new.encode()==m.read(m.PACKAGE/profile['builder']['path'])[0] and pr['profile_fields_changed']==['toolchain.compiler','builder.sha256']
process=D/'runtime-e157-preparation-process-v1'
terminal=json.loads(whole(process/'TERMINAL.json',{'bytes':868,'sha256':'4e7d37aa5fbf38ec0ac6f822fcf7761ed85c782fa4b26b3629e09d9036a061d2'}))
request=json.loads(whole(process/'REQUEST.json',terminal['request']))
assert terminal['status']=='PASS' and terminal['exit_code']==0 and terminal['wait_returned']is True and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True and terminal['actual_resources_pass']is True and terminal['timed_out']is False and terminal['native_started']is False
assert request['cpu_seconds']==60 and request['wall_seconds']==90 and request['RLIMIT_AS_bytes']==2147483648 and request['nice']==19 and request['native_started']is False
assert request['argv']==[sys.executable,'-I','-S','-B',str(D/'runtime-controls-v1/PREPARE_DISP8_E157_COMPLETE113.py')]
assert terminal['total_child_CPU_seconds']<=60 and terminal['elapsed_seconds']<=90
for role in ('stdout','stderr'):whole(process/role,terminal[role])
assert terminal['stderr']['bytes']==0
boot=json.loads(whole(D/'native-bootstrap-v1/REPORT.json',{'bytes':48076,'sha256':'601f969aa872220ebf8a83a9f816b57976e6712530af0d0b6d8728cce8a10d08'}))
assert boot['status']=='PASS_NATIVE_MOV32_DISP8_BOOTSTRAP_COMPONENT' and boot['actual_native_processes']==17 and boot['self_hosted_generation1_equals_generation2']is True
assert {k:boot['new_compiler'][k]for k in('bytes','sha256')}==profile['toolchain']['compiler']
whole(Path(boot['new_compiler']['path']),profile['toolchain']['compiler'])
whole(D/'runtime-controls-v1/ENTRY.py',{'bytes':11421,'sha256':'10d1724c40531b8bcd24386611dd9076ba22c12821570b56b9cdd075cef137f3'})
for path,row in watched.items():assert m.read(Path(path),row)[1]==row
for path,row in extra.items():assert m.read(Path(path),row)[1]==row
out={'schema':'heptatorch.e157-disp8.native-fixed-input-admission.v1','status':'PASS_NEW_COMPLETE113_EXACT_COMPILER_BINDING_AND_ACTUAL_SOURCE_GATE','source':m.SOURCE,'profile':m.EXPECTED_PROFILE,'whole_new_native_inputs':watched,'actual_source_and_bootstrap_roles':extra,'source_counts':profile['source_counts'],'original14_limits':m.LIMITS,'all111_nonbinding_members_unchanged':True,'runtime_source_unchanged':True,'native_started':False,'machine_started':False,'aggregate_cgroup_qualification':False,'runtime_qualified':False,'full_SOURCE_admission':None,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
assert out['CPU_seconds']<=60 and out['wall_seconds']<=90
p=m.put(R/'PRE_NATIVE_INPUT_ADMISSION.json',out);signal.alarm(0);print(json.dumps({'status':out['status'],'report':p},sort_keys=True))
