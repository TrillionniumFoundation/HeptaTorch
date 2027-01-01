from pathlib import Path
import ast,hashlib,json,resource,signal,sys,time,types
R=Path('/workspace/library-files/heptatorch-execution-cp175/source/adam-lowp-rankn-d42bfcd2-native65-machine64-v1')
P=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result')
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90)
start=time.monotonic();cpu=time.process_time();b=(R/'RUN_LOWP_RANKN_NATIVE65_ONCE.py').read_bytes()
assert len(b)==12285 and hashlib.sha256(b).hexdigest()=='86eade7b9aef373fbc84b695374934e6566cbbadf78668e6bc6dec71b7b85a97'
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
