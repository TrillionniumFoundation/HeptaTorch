import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path("/tmp/HeptaTorch-inplace-float-noad2788-unqualified-capture-v2")
PURE=Path("/tmp/HeptaTorch-inplace-float-noad2788-unqualified-pure-v2")
OUT=Path("/tmp/HeptaTorch-inplace-float-complete-native-pure-report-join-v1")
COMMON=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/rankn_inplace_not_v1/common.py")
assert sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__
def ident(p):
 st=p.lstat(); assert stat.S_ISREG(st.st_mode) and not p.is_symlink()
 with p.open("rb") as f: sha=hashlib.file_digest(f,"sha256").hexdigest()
 after=p.stat()
 assert tuple(getattr(st,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))==tuple(getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return dict(bytes=st.st_size,sha256=sha)
def pin(p): return dict(path=str(p),mode=stat.S_IMODE(p.stat().st_mode),**ident(p))
def read(p): return json.loads(p.read_text())
common_expected={"bytes":5664,"sha256":"792b7aa3e04952ef4082d1ca3babc028a41dc0ebec6a7046b600d0914f327806"}
assert ident(COMMON)==common_expected
spec=importlib.util.spec_from_file_location("whole_original_inplace_report_join_common",COMMON)
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
assert not OUT.exists();OUT.mkdir(mode=0o700)
np=BASE/"native/report.json";pp=PURE/"report.json"
n_id=dict(bytes=19480223,sha256="21df35be5e5e39d8e5edf3f2591fdf0236a985dea873563f39fc7590b90a574c")
p_id=dict(bytes=17853474,sha256="8854dada0d1949e1e23b5cfeebbe81a48f979147298774faeebdaf333279cb3f")
assert ident(np)==n_id and ident(pp)==p_id
n,p=read(np),read(pp)
assert n["schema"]=="heptatorch.inplace-float.full-native-literal-capture.v1"
assert p["schema"]=="heptatorch.inplace-float.complete-pure-literal-replay.v1"
assert n["status"]=="FLOAT_NOAD_CAPTURE_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"
assert p["status"]=="FLOAT_NOAD_REPLAY_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"
assert p["source_sha256"]==n["source_sha256"]=="fdf7008c06db3fb06f2342570721dafa473e23d8d7ff81d7de5e97760b47fa5b"
assert p["native_sha256"]==n["native_sha256"]=="8c48e8525e25760f576408852fa7702a629e45faca9a3e8386bf4d98fed3c0ca"
expected_counts=dict(cases=836,frames=8482,owners=12880,logical_owner_bytes=9003429120,
 rollback_bytes=678752304,readonly_bytes=2349419664,transaction_refusals=971,sessions=839,actual_matching_calls=1672)
assert p["counts"]==expected_counts
assert n["native_cases"]==836 and n["native_literal_matching_calls"]==1672
assert n["complete_sessions"]==839 and n["complete_frames"]==8482 and n["complete_owner_observations"]==12880
assert n["owner_cas"]["cumulative_raw_bytes"]==9003429120
assert n["complete_rollback_bytes"]==678752304 and n["complete_readonly_bytes"]==2349419664
assert n["complete_original630_cases_preserved"] is True
rows=[json.loads(s) for s in (BASE/"native/cases.jsonl").read_text().splitlines()]
assert rows==n["literal_results"] and len(rows)==836
old=[e for row in rows[:630] for e in row["events"]]
new=[e for row in rows[630:] for e in row["events"]]
assert len(old)==1260 and sum(e["expected_status"]==0 for e in old)==1228 and sum(e["expected_status"]==7 for e in old)==32
assert len(new)==412 and sum(e["expected_status"]==0 for e in new)==372 and sum(e["expected_status"]==7 for e in new)==40
assert n["expected_zero_stride_refusals"]==48 and n["expected_float_bitwise_dtype_refusals"]==24 and n["total_expected_refusals"]==72
assert n["floating_noad_recipes"]==194 and n["floating_noad_rows"]==206 and n["floating_noad_calls"]==412
assert p["original_native_report"]==n_id
for name in ("all_original_numeric_and_84_word_and_8_table_predicates_reexecuted","every_original_frame_owner_CAS_block_and_resource_observation_consumed","all_original_raw_bytes_modes_and_producers_unchanged"):
 assert p[name] is True,name
for name in ("actual_Torch_executed_by_reader","native_executed_by_reader","full_pytorch_rewrite_complete"):
 assert p[name] is False,name
assert n["all_original_inputs_unchanged"] is True and n["actual_Torch_executed_this_run"] is False
assert p["complete_floating_native_derivation"]==n["complete_floating_successor"]
for proof in (p["complete_floating_native_derivation"],p["complete_floating_replay_derivation"]):
 assert proof["runtime_qualified"] is False and proof["physical_reference_admission"]=="BLOCKED"
build=read(BASE/"native/complete-build-before.json")
assert build==read(BASE/"native/complete-build-after.json")==n["complete_build"]==p["complete_build"]
assert build["total_actual_cold_builds"]==10
ref=read(BASE/"native/complete-reference-before.json")
assert ref==read(BASE/"native/complete-reference-after.json")==n["complete_reference"]
for key in ("complete_build_before","complete_build_after","complete_reference_before","complete_reference_after"):
 assert ident(BASE/"native"/(key.replace("_","-")+".json"))==n[key]
inv=c.inventory(BASE/"native")
recorded=read(BASE/"native/native-files.json")
assert recorded=={k:v for k,v in inv.items() if k not in ("report.json","native-files.json")}
assert len(recorded)==n["complete_native_files"] and sum(v["bytes"] for v in recorded.values())==n["complete_native_bytes"]
assert ident(BASE/"native/native-files.json")==n["native_file_inventory"]
assert inv==p["original_native_inventory"]
assert len(inv)==p["complete_original_native_files"] and sum(v["bytes"] for v in inv.values())==p["complete_original_native_bytes"]
c.recheck(n["source_files"],BASE/"native/producer")
for name in ("reference-original","reference-control-original","float-reference-original"):
 c.recheck(read(BASE/"native"/(name+"-map.json")),BASE/"native"/name)
sessions=read(BASE/"native/sessions.json")
assert sessions==n["sessions"] and len(sessions)==839 and len({s["name"] for s in sessions})==839
controls=read(BASE/"native/controls.json");assert controls==n["controls"]
processes={}
for name,root in (("native",BASE),("pure",PURE)):
 process=read(root/"control/process.json");resource=read(root/"control/process/resource-report.json")
 assert process["started"] is process["stdout_EOF"] is process["stderr_EOF"] is True
 assert process["exit_code"]==process["stderr_bytes"]==0
 assert process["forced_cleanup"] is False and not process["cleanup_errors"] and process["running_descendants_after_cleanup"]==[]
 assert resource["actual_process_resource_violation"] is resource["final_resource_violation"] is None
 processes[name]=dict(process=pin(root/"control/process.json"),resource=pin(root/"control/process/resource-report.json"),
 elapsed_seconds=process["elapsed_seconds"],exit_code=0,stdout_EOF=True,stderr_EOF=True,stderr_bytes=0,
 forced_cleanup=False,cleanup_errors=[],running_descendants_after_cleanup=[],
 sampled_owned_RSS_bytes=resource["peaks"]["sampled_owned_RSS_bytes"],output_allocated_bytes=resource["final"]["group_allocated_bytes"])
result=dict(schema="heptatorch.inplace-float.complete-native-pure-report-join.v1",
 status="PASS_COMPLETE_NATIVE_AND_PURE_REPORT_JOIN_PHYSICAL_REFERENCE_ADMISSION_BLOCKED",
 runtime_qualified=False,physical_reference_admission="BLOCKED",source_sha256=n["source_sha256"],native_sha256=n["native_sha256"],
 native_status=n["status"],pure_status=p["status"],counts=p["counts"],
 original630_subset=dict(cases=630,calls=1260,successes=1228,refusals=32),
 added_float_noad_subset=dict(recipes=194,rows=206,calls=412,successes=372,refusals=40,AD_rows_included=False),
 total_actual_cold_builds=10,whole_build_native_before_after_and_pure_equal=True,whole_reference_native_before_after_equal=True,
 all_four_original_phase_bytes_sha_equal=True,all_original_raw_bytes_modes_and_producers_rechecked=True,
 complete_original_native_files=p["complete_original_native_files"],complete_original_native_bytes=p["complete_original_native_bytes"],
 original_native_report=pin(np),original_pure_report=pin(pp),complete_owner_cas=n["owner_cas"],
 original_numeric_84_word_8_table_CAS_limits_EOF_predicates_reexecuted_by_original_pure=True,
 report_join_does_not_repeat_numeric_replay=True,actual_Torch_executed_by_join=False,native_executed_by_join=False,
 complete_control_keys=sorted(controls),processes=processes,original_common=pin(COMMON),
 all_original_failure_and_reference_limitations_retained=True,Library_saved_by_this_join=False)
assert ident(np)==n_id and ident(pp)==p_id and ident(COMMON)==common_expected
(OUT/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=result["status"],report=pin(OUT/"report.json")),sort_keys=True))
