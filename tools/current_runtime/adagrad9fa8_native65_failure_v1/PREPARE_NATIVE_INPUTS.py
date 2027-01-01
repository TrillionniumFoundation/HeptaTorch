from pathlib import Path
import ast,hashlib,json,resource,signal,sys,time,types
R=Path('/workspace/library-files/heptatorch-execution-cp175/source/adagrad9fa8-native65-machine64-v1')
P=Path('/workspace/library-files/heptatorch-execution-cp175/precision/adagrad-public-f32-v1/source-candidate-v1')
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90)
start=time.monotonic();cpu=time.process_time();b=(R/'RUN_ADAGRAD_NATIVE65_ONCE.py').read_bytes()
assert len(b)==12194 and hashlib.sha256(b).hexdigest()=='8bcbf50667af4b4a8da31a96d7a84b9c62883652ab02501751af1a1c7e886a9e'
ast.parse(b);m=types.ModuleType('_lowp_native_inputs_only');m.__file__=str(R/'RUN_ADAGRAD_NATIVE65_ONCE.py');exec(compile(b,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
profile,inputs=m.inspect_inputs();assert not m.OUT.exists()
raw,row=m.read(P/'REPORT.json',{'bytes':105083,'sha256':'0c57703a06aba90d6b2e5ecab2e855f0a4361b0bac51818a7aa77646a8bef441'})
s=json.loads(raw);assert s['status']=='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY' and s['source_counts']==profile['source_counts']
report={'schema':'heptatorch.adagrad9fa8.native-input-admission.v1','status':'PASS_COMPLETE113_AND_NATIVE_FIXED_INPUTS','whole_inputs':inputs,'original_source_gate':row,'profile':m.EXPECTED_PROFILE,'source':m.SOURCE,'counts':profile['source_counts'],'native_started':False,'machine_started':False,'aggregate_cgroup_qualification':False,'runtime_qualified':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
p=m.put(R/'PRE_NATIVE_INPUT_ADMISSION.json',report);print(json.dumps({'status':report['status'],'report':p,'counts':report['counts'],'CPU_seconds':report['CPU_seconds'],'wall_seconds':report['wall_seconds']},sort_keys=True))

