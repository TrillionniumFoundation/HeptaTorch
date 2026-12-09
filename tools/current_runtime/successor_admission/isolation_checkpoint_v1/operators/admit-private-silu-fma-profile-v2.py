#!/usr/bin/env python3
import gzip,hashlib,json,sys,types
from pathlib import Path
T=Path("/home/qq/heptatorch-work/20261209-4aeb")
ISO=T/"isolated-silu-fma-v2"
ROOT=ISO/"HeptaTorch"
OUT=ISO/"profile-admission"
FIRST=T/"silu-fma-f32/two-cold-v1/native-1"
SECOND=T/"silu-fma-f32/two-cold-v1/native-2"
COMMON="6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
PROJECT="e7aa0e39b2b6f7e92f8d247864f537f4c1ffad448ac91f5ef26a8690b51ea690"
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
project_path=ROOT/"tools/current_runtime/silu_fma_f32/project.py"
project=common.load(project_path,"isolated_actual_silu_fma1015_inverse",inputs,PROJECT)
profile,admission=common.admit_pair(FIRST,SECOND,project.verify_source,
 expected_build_sha256=("f7e4a782288389b89cf4e147baa8545b7b7a90f22ee1bd20a15793c972df5217",
 "b71238db0e771d47680f0aaf59bd55e1475ab17a4929d5400e628e1d67fa3ea6"),bind=inputs.bind)
assert profile["functions"]==1015
assert profile["source_sha256"]=="a40ce0d133c76ef6c6bab7ed619dedb757504d06930380eb773382eabc0f6dc2"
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
