from pathlib import Path
import ast,hashlib,json,resource,signal,sys,time,types
R=Path('/workspace/library-files/heptatorch-execution-cp175/source/adam-lowpe1fca-native65-machine64-v1')
P=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-admission-v1/actual-source-v7-v1/result')
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90)
start=time.monotonic();cpu=time.process_time();b=(R/'RUN_LOWP_NATIVE65_ONCE.py').read_bytes()
assert len(b)==12238 and hashlib.sha256(b).hexdigest()=='9cfc7b3791bf7c27e193f963d32cfcea5e93e7cdddbaca95b0d32fa682220060'
ast.parse(b);m=types.ModuleType('_lowp_native_inputs_only');m.__file__=str(R/'RUN_LOWP_NATIVE65_ONCE.py');exec(compile(b,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
profile,inputs=m.inspect_inputs();assert not m.OUT.exists()
raw,row=m.read(P/'REPORT.json',{'bytes':169877,'sha256':'259a4b9f834bde85616d53ac93893bd2eeef1cfdb388f085599e463bf2f1ace9'})
s=json.loads(raw);assert s['status']=='PASS_PREPARED_HIA_COMPLETE113_ORIGINAL64_SOURCE_ONLY' and s['source_counts']==profile['source_counts']
report={'schema':'heptatorch.lowpe1fca.native-input-admission.v1','status':'PASS_COMPLETE113_AND_NATIVE_FIXED_INPUTS','whole_inputs':inputs,'original_source_gate':row,'profile':m.EXPECTED_PROFILE,'source':m.SOURCE,'counts':profile['source_counts'],'native_started':False,'machine_started':False,'aggregate_cgroup_qualification':False,'runtime_qualified':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
p=m.put(R/'PRE_NATIVE_INPUT_ADMISSION.v2.json',report);print(json.dumps({'status':report['status'],'report':p,'counts':report['counts'],'CPU_seconds':report['CPU_seconds'],'wall_seconds':report['wall_seconds']},sort_keys=True))

