import hashlib,json,sys,types
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-public2541-current2019-src-v3/repository")
RUN=Path("/home/qian-qi/heptatorch-1b03-public2541-current2019-run-v1")
OUT=Path("/home/qian-qi/heptatorch-1b03-public2541-proof-serialization-diagnostic-v1")
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,h=None):
 b=p.read_bytes();assert h is None or sha(b)==h;return b
OUT.mkdir(exist_ok=False);(OUT/"diagnose.py").write_text(sys.orig_argv[-1])
p=ROOT/"tests/public_f64_arithmetic/run.py";raw=read(p,"4914261657795747042c152a8dec06c3abf3ed8a7df20aa0013b09b9b237cd37")
m=types.ModuleType("public2541_serialization_diagnostic_original");m.__file__=str(p);sys.modules[m.__name__]=m
exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__)
inputs=m.Inputs();inputs.bind(p)
read(ROOT/"tests/common2019_public_f64_arithmetic2541_v1/source_binding.py","5ab4e6299e8acbce5d40214022d7837cc50383e0147b497a8ecb1b8a8eb6bdd0")
native_raw=read(RUN/"native/report.json","b4cefa24c6e839078bcfffb2c0a79729b44cf39ae397a2ec2c59cd62abc55e78")
native=json.loads(native_raw)
complete=json.loads(inputs.bind(RUN/"complete-current2019-before.json"))
built=dict(source_sha256="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",native_sha256="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",functions=2019,common2019_complete_binding=complete)
inverse=m.source_inverse(built,inputs);normalized=json.loads(json.dumps(inverse,sort_keys=True,allow_nan=False))
assert normalized==native["source_inverse"]==json.loads(inputs.bind(RUN/"complete-source-before.json"))==json.loads(inputs.bind(RUN/"complete-source-after.json"))
tuple_paths=[]
def walk(a,b,path):
 if isinstance(a,tuple):
  assert isinstance(b,list)and len(a)==len(b);tuple_paths.append(path)
  for i,(x,y)in enumerate(zip(a,b)):walk(x,y,path+[i])
 elif isinstance(a,list):
  assert isinstance(b,list)and len(a)==len(b)
  for i,(x,y)in enumerate(zip(a,b)):walk(x,y,path+[i])
 elif isinstance(a,dict):
  assert isinstance(b,dict)and set(a)==set(b)
  for k in a:walk(a[k],b[k],path+[k])
 else:assert type(a)is type(b)and a==b
walk(inverse,normalized,[]);assert tuple_paths and inverse!=normalized
in_memory=dict(native,source_inverse=inverse)
assert in_memory!=json.loads(native_raw)and json.loads(json.dumps(in_memory,allow_nan=False))==json.loads(native_raw)
other=dict(schema=native["schema"]=="heptatorch.public-f64-arithmetic.native-observation.v1",
 status=native["status"]=="PASS",group=native["group"]=="public_f64_arithmetic",
 cases=native["cases"]==native["expected_cases"]==len(m.CASES)==m.CASE_COUNT==2541,
 case_sha=native["case_sha256"]==m.CASE_SHA256,failures=not native["failures"],
 source=native["source_sha256"]==built["source_sha256"],image=native["native_sha256"]==built["native_sha256"],
 build=native["actual_build_sha256"]=="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae",
 native=native["native_executed"]is True,Torch=native["Torch_executed"]is True,
 host=native["host_expected_values_computed"]is False,unchanged=native["all_inputs_unchanged"]is True)
assert all(other.values());inputs.recheck();assert read(RUN/"native/report.json")==native_raw
report=dict(schema="heptatorch.public2541.provenance-serialization.diagnostic.v1",
 status="PASS_IDENTIFIED_ONLY_PROVENANCE_TUPLE_LIST_MISMATCH",original_report_sha256=sha(native_raw),
 regenerated_whole_source_proof_json_equals_actual_before_native_after=True,
 tuple_to_list_paths=tuple_paths,tuple_to_list_count=len(tuple_paths),all_other_source_proof_values_unchanged=True,
 all_other_original_complete_report_admission_predicates=other,original_report_file_unchanged=True,
 actual_original_native_cases=len(native["results"]),actual_original_failures=native["failures"],
 original_coordinator_exit1_preserved=True,native_executed_by_diagnostic=False,Torch_executed_by_diagnostic=False,
 current117_build_not_requalified_by_this_source_diagnostic=True,source_inputs=inputs.records)
(OUT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
print(json.dumps({k:v for k,v in report.items()if k not in("source_inputs","tuple_to_list_paths")},sort_keys=True))
