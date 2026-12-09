#!/usr/bin/env python3
import gzip,hashlib,json,sys,types
from pathlib import Path
T=Path("/home/qq/heptatorch-work/20261209-4aeb")
ISO=T/"isolated-softplus1020-resources-v1"
ROOT=ISO/"HeptaTorch"
OUT=ISO/"profile-admission"
FIRST=T/"softplus-cpu-f32/two-cold-v1/native-1"
SECOND=T/"softplus-cpu-f32/two-cold-v1/native-2"
COMMON="6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
PROJECT="e262028e3ad5aa888c46b46ad14f0db1dd425c0ac9725d5fde8558e58a173a11"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
path=ROOT/"tools/current_runtime/successor_admission/profile.py"
raw=path.read_bytes();assert sha(raw)==COMMON
common=types.ModuleType("isolated_exact_original_common_admission");common.__file__=str(path)
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),common.__dict__)
inputs=common.Inputs()
inputs.bind(Path(__file__).resolve())
inputs.bind(path,COMMON)
preparation_raw=inputs.bind(ISO/"report.json")
preparation=json.loads(preparation_raw)
assert preparation["status"]=="PREPARED_PRIVATE_ORACLE_AND_ACTUAL_TWO_COLD_SOURCE_ONLY"
assert preparation["old_and_private_regular_inode_sets_disjoint"] is True
assert preparation["complete_source_inverse_project_admission_executed"] is True
assert preparation["new_numerical_execution_performed"] is False
project_path=ROOT/"tools/current_runtime/softplus_cpu_f32/project.py"
project=common.load(project_path,"isolated_actual_softplus1020_inverse",inputs,PROJECT)
profile,admission=common.admit_pair(FIRST,SECOND,project.verify_source,
 expected_build_sha256=("6c3875209e180775eb5c287b7f521122c77d71a6995b430926048a3da377f84d",
 "8174cf40b4939ab31e7ffb10c8275d7075d488bb4933bd29ee86a42c694a302f"),bind=inputs.bind)
assert profile["functions"]==1020
assert profile["source_sha256"]=="241bdef757c0a1c7785c841ec648190a4d8f779bbb18f13231c55051b71234dc"
assert profile["source_sha256"]==preparation["source_sha256"] and profile["native_sha256"]==preparation["native_sha256"]
admission["source_inverse_implementation"]=dict(path=str(project_path),sha256=PROJECT,callable="verify_source")
admission["private_oracle_preparation"]=dict(path=str(ISO/"report.json"),sha256=sha(preparation_raw))
admission["operator_inputs"]=inputs.records
inputs.recheck()
OUT.mkdir(exist_ok=False)
for name,value in (("profile.json",profile),("admission.json",admission)):
 raw=common.encoded(value);(OUT/name).write_bytes(raw)
 compressed=gzip.compress(raw,compresslevel=9,mtime=0)
 assert gzip.decompress(compressed)==raw
 (OUT/(name+".gz")).write_bytes(compressed)
print(json.dumps(dict(status=admission["status"],profile_sha256=sha((OUT/"profile.json").read_bytes()),
 admission_sha256=sha((OUT/"admission.json").read_bytes()),source_sha256=profile["source_sha256"],
 native_sha256=profile["native_sha256"],functions=profile["functions"],units=profile["units"],
 native_tool_processes=admission["native_tool_processes"],complete_byte_comparisons=len(admission["full_byte_comparisons"]),
 repository=str(ROOT),python=preparation["python"],oracle_lock=preparation["oracle_lock"],
 native_executed=False,Torch_executed=False,historical_numeric_PASS_transferred=False),sort_keys=True))
