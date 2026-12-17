#!/usr/bin/env python3
"""Seven corruption refusals for the complete archival metadata join; no native/Torch."""
import copy,hashlib,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"semantic-negative-controls-v1"
if OUT.exists():raise RuntimeError("fresh negative output required")
OUT.mkdir()
spec=importlib.util.spec_from_file_location("join37",ROOT/"join37-v4.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
a=m.Archive(ROOT)
env,source,typed=m.source_context(a,OUT)
before=hashlib.sha256(m.encoded(a.rows)).hexdigest()
source_before=m.file_identity(ROOT/"join37-v4.py")
native=a.json("execution/f64-native/report.json")
clone=a.json("execution/f64-clone-native/report.json")
pureclone=a.json("execution/f64-clone-replay/report.json")
core=a.json("execution/report.json")
phase=a.json("execution/clone-coexistence/report.json")
plans=a.json("execution/plan.json")
f32=a.json("execution/clone-coexistence/complete-original-f32-results.json")
comparison=a.json("execution/clone-coexistence/native-comparison/typed-normal4/report.json")
candidate=dict(bytes=10498048,sha256=m.NATIVE)
results=[]
def reject(name,action,change):
    try:action()
    except ValueError as e:results.append(dict(name=name,change=change,status="EXPECTED_REJECTION",error=str(e)))
    else:raise RuntimeError("corruption accepted "+name)

path="execution/common2764-build/native/hiaunion2764_00.o"
old=a.rows[path]["sha256"];a.rows[path]["sha256"]="0"*64
try:reject("compiled_object_hash",lambda:m.check_build(a,2764,53),dict(path=path,field="sha256",from_value=old,to_value="0"*64))
finally:a.rows[path]["sha256"]=old
path="execution/common2764-build/native/heptatorch";old=a.rows[path]["bytes"];a.rows[path]["bytes"]=old-1
try:reject("final_ELF_truncation",lambda:m.check_build(a,2764,53),dict(path=path,field="bytes",from_value=old,to_value=old-1))
finally:a.rows[path]["bytes"]=old
changed=copy.deepcopy(core);changed["processes"][0]["receipt"]["argv"].append("--unrecorded")
reject("actual_process_argv",lambda:m.check_stages(a,env,"core",changed,plans,f32),dict(path="execution/report.json",field="processes[0].receipt.argv",append="--unrecorded"))
changed=copy.deepcopy(core);changed["hosted_resource_profile"]["memory_reserve_bytes"]=1
reject("weakened_resource_profile",lambda:m.check_stages(a,env,"core",changed,plans,f32),dict(path="execution/report.json",field="hosted_resource_profile.memory_reserve_bytes",from_value=2147483648,to_value=1))
changed=copy.deepcopy(native);changed["results"][0]["error"]="injected preserved failure"
reject("hidden_direct_case_failure",lambda:env["qualify_report"](changed,"native"),dict(path="execution/f64-native/report.json",field="results[0].error",from_value=None,to_value="injected preserved failure"))
changed=copy.deepcopy(clone);changed["owner_reads"]=777
reject("clone_full_Owner_census",lambda:env["qualify_f64_clone"](changed,pureclone,candidate),dict(path="execution/f64-clone-native/report.json",field="owner_reads",from_value=778,to_value=777))
changed=copy.deepcopy(comparison);changed["frames_per_image"]=55
reject("typed_full_frame_census",lambda:env["qualify_comparison"](changed,"typed-normal4",candidate),dict(path="execution/clone-coexistence/native-comparison/typed-normal4/report.json",field="frames_per_image",from_value=56,to_value=55))
after=hashlib.sha256(m.encoded(a.rows)).hexdigest()
m.need(before==after and source_before==m.file_identity(ROOT/"join37-v4.py"),"all original rows/source restored without physical mutations")
report=dict(schema="heptatorch.common2764.hosted37.metadata-corruption-controls.v1",status="PASS_ALL7_MEANINGFUL_CORRUPTION_REFUSALS",controls=results,original_PAX_index_before_after_sha256=before,actual_join_source=source_before,unchanged_terminal_source=source,native_or_Torch_executed=False,physical_original_files_modified=False,original_numeric_failures_reclassified=False)
(OUT/"report.json").write_bytes(m.encoded(report))
print(json.dumps(dict(status=report["status"],controls=len(results),report=m.file_identity(OUT/"report.json"))))
