import hashlib,json,os,stat,sys
from pathlib import Path
base=Path("/tmp/HeptaTorch-inplace-float-noad2788-unqualified-capture-v2")
out=Path("/tmp/HeptaTorch-inplace-float-native-result-join-v1")
assert not out.exists()
out.mkdir(mode=0o700)
def read(p): return json.loads(p.read_text())
def pin(p):
 s=p.stat()
 with p.open("rb") as h: sha=hashlib.file_digest(h,"sha256").hexdigest()
 return {"path":str(p),"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),"sha256":sha}
report_path=base/"native/report.json"
report_pin=pin(report_path)
assert report_pin["bytes"]==19480223 and report_pin["sha256"]=="21df35be5e5e39d8e5edf3f2591fdf0236a985dea873563f39fc7590b90a574c"
r=read(report_path)
assert r["schema"]=="heptatorch.inplace-float.full-native-literal-capture.v1"
assert r["status"]=="FLOAT_NOAD_CAPTURE_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"
assert r["native_cases"]==836 and r["native_literal_matching_calls"]==1672
assert r["complete_sessions"]==839 and r["complete_frames"]==8482 and r["complete_owner_observations"]==12880
assert r["complete_original630_cases_preserved"] is True
assert r["floating_noad_recipes"]==194 and r["floating_noad_rows"]==206 and r["floating_noad_calls"]==412
assert r["all_original_inputs_unchanged"] is True and r["actual_Torch_executed_this_run"] is False
assert r["expected_zero_stride_refusals"]==48 and r["expected_float_bitwise_dtype_refusals"]==24 and r["total_expected_refusals"]==72
assert r["source_sha256"]=="fdf7008c06db3fb06f2342570721dafa473e23d8d7ff81d7de5e97760b47fa5b"
assert r["native_sha256"]=="8c48e8525e25760f576408852fa7702a629e45faca9a3e8386bf4d98fed3c0ca"
rows=[json.loads(x) for x in (base/"native/cases.jsonl").read_text().splitlines()]
assert rows==r["literal_results"] and len(rows)==836
old=[e for row in rows[:630] for e in row["events"]]; new=[e for row in rows[630:] for e in row["events"]]
assert len(old)==1260 and sum(e["expected_status"]==0 for e in old)==1228 and sum(e["expected_status"]==7 for e in old)==32
assert len(new)==412 and sum(e["expected_status"]==0 for e in new)==372 and sum(e["expected_status"]==7 for e in new)==40
ss=read(base/"native/sessions.json"); assert ss==r["sessions"] and len(ss)==839 and len({s["name"] for s in ss})==839
build=read(base/"native/complete-build-before.json")
after=read(base/"native/complete-build-after.json")
assert build==after==r["complete_build"] and build["total_actual_cold_builds"]==10
ref=read(base/"native/complete-reference-before.json")
assert ref==read(base/"native/complete-reference-after.json")==r["complete_reference"]
phases={}
for label in ("complete_build_before","complete_build_after","complete_reference_before","complete_reference_after"):
 p=base/"native"/(label.replace("_","-")+".json")
 a=pin(p); expected=r[label]
 assert a["bytes"]==expected["bytes"] and a["sha256"]==expected["sha256"]
 if "mode" in expected: assert a["mode"]==expected["mode"]
 phases[label]={"actual":a,"complete_declared_pin":expected}
controls=read(base/"native/controls.json"); assert controls==r["controls"]
inventory=read(base/"native/native-files.json")
assert len(inventory)==r["complete_native_files"] and sum(v["bytes"] for v in inventory.values())==r["complete_native_bytes"]
ip=pin(base/"native/native-files.json"); assert ip["bytes"]==r["native_file_inventory"]["bytes"] and ip["sha256"]==r["native_file_inventory"]["sha256"]
process=read(base/"control/process.json");resource=read(base/"control/process/resource-report.json")
assert process["started"] is process["stdout_EOF"] is process["stderr_EOF"] is True
assert process["exit_code"]==process["stderr_bytes"]==0
assert not process["forced_cleanup"] and not process["cleanup_errors"] and process["running_descendants_after_cleanup"]==[]
assert resource["actual_process_resource_violation"] is resource["final_resource_violation"] is None
artifact_names=("control/process.json","control/process/resource-report.json","control/terminal.json","native/controls.json","native/allocator-domain.json","native/cases.jsonl","native/sessions.json","native/native-files.json")
result={
"schema":"heptatorch.inplace-float.complete-native-report-join.v1",
"status":"PASS_COMPLETE_NATIVE_REPORT_JOIN_PHYSICAL_REFERENCE_ADMISSION_BLOCKED",
"runtime_qualified":False,"physical_reference_admission":"BLOCKED","actual_Torch_executed_by_join":False,"native_executed_by_join":False,
"source_sha256":r["source_sha256"],"native_sha256":r["native_sha256"],"original_native_status":r["status"],
"native_cases":836,"native_literal_matching_calls":1672,"complete_sessions":839,"complete_frames":8482,"complete_owner_observations":12880,
"original630_subset":{"cases":630,"calls":1260,"successes":1228,"refusals":32},
"added_float_noad_subset":{"recipes":194,"rows":206,"calls":412,"successes":372,"refusals":40,"AD_rows_included":False},
"old_original630_numeric_population_unchanged":True,"zero_stride_refusals":48,"float_bitwise_dtype_refusals":24,
"total_actual_cold_builds":10,"whole_build_before_after_and_report_equal":True,"whole_reference_before_after_and_report_equal":True,
"all_four_complete_phase_bytes_sha_equal":True,"phase_proofs":phases,"original_native_report":report_pin,
"owner_cas_complete_original_fields":r["owner_cas"],"complete_native_files":r["complete_native_files"],"complete_native_bytes":r["complete_native_bytes"],
"all_original_inputs_unchanged":r["all_original_inputs_unchanged"],"actual_Torch_executed_this_run":r["actual_Torch_executed_this_run"],
"artifacts":{name:pin(base/name) for name in artifact_names},
"complete_original_control_keys":sorted(controls),"pure_replay_status_at_join":"SEPARATE_ORIGINAL_READER_RUNNING_NOT_YET_QUALIFIED",
"original_process":{"elapsed_seconds":process["elapsed_seconds"],"exit_code":process["exit_code"],"stdout_EOF":process["stdout_EOF"],"stderr_EOF":process["stderr_EOF"],"stderr_bytes":process["stderr_bytes"],"forced_cleanup":process["forced_cleanup"],"cleanup_errors":process["cleanup_errors"],"running_descendants_after_cleanup":process["running_descendants_after_cleanup"]},
"complete_original_raw_bytes_not_reexecuted_by_this_report_join":True
}
assert pin(report_path)==report_pin
(out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":result["status"],"report":pin(out/"report.json")},sort_keys=True))
