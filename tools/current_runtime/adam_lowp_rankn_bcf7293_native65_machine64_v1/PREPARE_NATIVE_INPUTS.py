from pathlib import Path
import ast,hashlib,json,resource,signal,sys,time,types
R=Path('/workspace/library-files/heptatorch-execution-cp175/source/adam-lowp-rankn-bcf7293-native65-machine64-v1')
P=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/actual-source-v2/result')
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90)
start=time.monotonic();cpu=time.process_time();b=(R/'RUN_LOWP_RANKN_NATIVE65_ONCE.py').read_bytes()
assert len(b)==12240 and hashlib.sha256(b).hexdigest()=='0df8a7bff86549873ea7620ca4c4ecf50a6708a581f823f189765b11cae4ace9'
ast.parse(b);m=types.ModuleType('_lowp_native_inputs_only');m.__file__=str(R/'RUN_LOWP_RANKN_NATIVE65_ONCE.py');exec(compile(b,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
profile,inputs=m.inspect_inputs();assert not m.OUT.exists()
raw,row=m.read(P/'REPORT.json',{'bytes':2020,'sha256':'12d194bd1170130d71fb680f1ac8adf6dc12da2fe24e06f0f456b167353163b4'})
s=json.loads(raw);assert s['status']=='PASS_COMPLETE113_SOURCE_ONLY' and {k:s[k] for k in ('functions','blocks','instructions')}=={k:profile['source_counts'][k] for k in ('functions','blocks','instructions')} and s['units']==profile['source_counts']['units_planned']
assert s['profile']==m.EXPECTED_PROFILE and s['runtime']==m.SOURCE and s['all_original14_limits']==m.LIMITS and s['all_inputs_unchanged'] is True and s['whole_inverse_equal'] is True and s['native_or_VM_or_Torch_executed'] is False
report={'schema':'heptatorch.lowp-rankn-bcf7293.native-input-admission.v1','status':'PASS_COMPLETE113_AND_NATIVE_FIXED_INPUTS','whole_inputs':inputs,'original_source_gate':row,'profile':m.EXPECTED_PROFILE,'source':m.SOURCE,'counts':profile['source_counts'],'native_started':False,'machine_started':False,'aggregate_cgroup_qualification':False,'runtime_qualified':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
p=m.put(R/'PRE_NATIVE_INPUT_ADMISSION.json',report);print(json.dumps({'status':report['status'],'report':p,'counts':report['counts'],'CPU_seconds':report['CPU_seconds'],'wall_seconds':report['wall_seconds']},sort_keys=True))

