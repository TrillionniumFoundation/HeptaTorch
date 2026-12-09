#!/usr/bin/env python3
import gzip,hashlib,json,sys,types
from pathlib import Path
T=Path("/home/qq/heptatorch-work/20261209-4aeb")
ISO=T/"isolated-original35-1009-v1"
ROOT=ISO/"HeptaTorch"
OUT=ISO/"profile-admission"
FIRST=T/"canonical1009-two-cold-v1/native-1"
SECOND=T/"canonical1009-two-cold-v1/native-2"
COMMON="6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
PROJECT="344ba167a325e95f3ff162b3df3486c1b93efd07a5a46421495b78adc5862cf1"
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
project_path=ROOT/"tools/current_runtime/canonical1009_activations/source_inverse.py"
project=common.load(project_path,"isolated_actual_original35_1009_inverse",inputs,PROJECT)
profile,admission=common.admit_pair(FIRST,SECOND,project.verify,
 expected_build_sha256=("1a242b90eba828682b0a13d14433ee715f786decfb7eeb021ec143253395bdbb",
 "d0df6bd04830275b865423dbc72a7610f4fb9e2a7256e340bed967c585b2cbc0"),bind=inputs.bind)
assert profile["functions"]==1009
assert profile["source_sha256"]=="5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
assert profile["source_sha256"]==preparation["source_sha256"] and profile["native_sha256"]==preparation["native_sha256"]
admission["source_inverse_implementation"]=dict(path=str(project_path),sha256=PROJECT,callable="verify")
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
