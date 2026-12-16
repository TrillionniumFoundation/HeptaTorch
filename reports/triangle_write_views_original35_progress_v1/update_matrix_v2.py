import json,hashlib,copy
from pathlib import Path
old_path=Path("/tmp/heptatorch-audit-wide405-final-v1/matrix-execution-matrix.json");old_raw=old_path.read_bytes();old=json.loads(old_raw);m=copy.deepcopy(old)
out=Path("/tmp/heptatorch-audit-original35-matrix-v2");out.mkdir(exist_ok=False)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def bundle(directory):
 p=Path(directory);mapping=json.loads((p/"publication-map.json").read_bytes());rows={}
 for row in mapping["files"]:
  raw=Path(row["local_path"]).read_bytes()
  assert ident(raw)=={k:row[k] for k in ("bytes","sha256")}
  assert row.get("whole_git_readback_equal",row.get("complete_Git_readback_verified")) is True
  rows[Path(row["path"]).name]=row
 return p,rows
public=bundle("/tmp/heptatorch-audit-public2541-final-v1");same=bundle("/tmp/heptatorch-audit-same5088-final-v1");wide=bundle("/tmp/heptatorch-audit-wide2448-final-v1")
changes=[]
for group,data,cases,passed,failures,commit in (
 ("public_f64_arithmetic",public,2541,2536,["case-003","case-011","case-019","case-027","case-2532"],"5671179c3ec7320cc1e1f2a1ca25ebee6ad3eca4"),
 ("same_f64_arithmetic",same,5088,5084,["case-819","case-1641","case-2463","case-3285"],"2c981acfcd67b0b996b420b85a8175301d3b5671")):
 p,files=data;raw=(p/"qualification-complete.json").read_bytes();report=json.loads(raw)
 row=next(r for r in m["groups"] if r["group"]==group)
 assert row["status"]=="NOT_YET_EXECUTED_IN_TRACKED_EXACT2350_MIGRATION" and row["original_cases"]==cases
 assert report["source_sha256"]==m["source_sha256"] and report["native_sha256"]==m["native_sha256"]
 assert report["counts"]["cases"]==cases and report["counts"]["passed_cases"]==passed and report["counts"]["failed_cases"]==len(failures)
 assert report["original_native_status"]=="FAIL" and report["original_native_failures"]==failures
 assert report["numerical_qualification_PASS"] is False and report["complete_failure_replay_qualified"] is True
 assert report["unknown_opcode_substitution_performed"] is False and report["all_inputs_unchanged"] is True
 assert report["private_before_after_equal"] is True and report["original_numerical_owner_error_or_case_predicates_modified"] is False
 assert report["original_qualifier_result"] is None
 def citation(name):
  pin=files[name];return dict(path=pin["path"],blob_sha=pin.get("sha") or pin["blob_sha"],bytes=pin["bytes"],sha256=pin["sha256"])
 row.update(status="OPEN_ACTUAL_FAILURE_RETAINED",evidence=citation("qualification-index.json"),
  complete_report=citation("qualification-complete.json"),failure_diagnosis=citation("failure-diagnosis.json"),
  publication_commit=commit,observed_counts=report["counts"],original_failures=failures,
  complete_physical_replay=dict(status="PASS_INTEGRITY_WITH_ORIGINAL_FAILURES_REPRODUCED",
   files=report["complete_files_read"],Owner_archives=report["complete_captured_Owner_archives"],Owner_logical_bytes=report["complete_captured_Owner_logical_bytes"]),
  notes="All original cases, numerical/Owner/error assertions and opcode125 requests were executed unchanged. Failed children expected status4 after arithmetic plus opcode125; actual status7 had no response records. Complete independent replay reproduced each original failure. Later unexecuted controls are not inferred; numerical qualification remains OPEN.")
 changes.append(group)
assert len(m["groups"])==35 and sum(r["original_cases"] for r in m["groups"])==16365
for before,after in zip(old["groups"],m["groups"]):
 if before["group"] not in changes:assert before==after
buckets={}
for row in m["groups"]:
 b=buckets.setdefault(row["status"],dict(groups=0,original_cases=0));b["groups"]+=1;b["original_cases"]+=row["original_cases"]
assert buckets=={"QUALIFIED_UNDER_EXPLICIT_APPLICABLE_CONTRACT":dict(groups=23,original_cases=4801),
 "NOT_YET_EXECUTED_IN_TRACKED_EXACT2350_MIGRATION":dict(groups=8,original_cases=2754),
 "OPEN_ACTUAL_FAILURE_RETAINED":dict(groups=4,original_cases=8810)}
m["totals"]=dict(original_groups=35,original_cases=16365,buckets=buckets);m["schema"]="heptatorch.exact2350.original35.execution-matrix.v2"
m["checked_main_snapshot"]="2c981acfcd67b0b996b420b85a8175301d3b5671"
m["update_basis"]=dict(previous_matrix=ident(old_raw),previous_matrix_path=str(old_path),unchanged_original_coordinator=old["original_coordinator"],
 changed_groups=changes,all_other33_group_rows_byte_equivalent_as_JSON=True)
wraw=(wide[0]/"qualification-complete.json").read_bytes();wr=json.loads(wraw);pin=wide[1]["qualification-complete.json.gz"]
assert wr["status"]=="PASS_EXACT2448_WIDE405_UNARY5_SUCCESSOR_AND_COMPLETE_PHYSICAL_REPLAY"
m["other_image_observations_not_counted"]=[dict(group="wide_neg",image=2448,status=wr["status"],source_sha256=wr["source_sha256"],native_sha256=wr["native_sha256"],cases=405,
 explicit_F64_unary_successors=5,explicit_unknown_suffix_executions=4,complete_report=dict(path=pin["path"],blob_sha=pin["sha"],bytes=pin["bytes"],sha256=pin["sha256"],decoded=ident(wraw)),changes_any_exact2350_row=False)]
m["active_additional_qualification"]=dict(group="inherited4984",image=2478,cases=4984,
 source_sha256="bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7",
 native_sha256="6dc0901546bd53d49c0fba0d8b36f417f8e3f289bffdf3fee3685564b031b83d",
 status="ADMISSION_PREPARATION_NOT_EXECUTED",in_original16365_denominator=False,prior_PASS_transferred=False)
m["next_selected"]=dict(group="public_f64_logical192",original_cases=192,native_started=False,
 reason="Next independent remaining original35 group after assigned exact2478 inherited4984 qualification; no execution or source admission is claimed yet.")
m["limits"].update(complete_integrity_replay_relabels_a_failed_numerical_gate=False,different_image_success_changes_this_exact2350_matrix=False)
raw=(json.dumps(m,sort_keys=True,indent=2)+"\n").encode();(out/"execution-matrix.json").write_bytes(raw)
proof=dict(status="PASS_EXACT2350_MATRIX_RECOMPUTED_FROM_COMPLETE_ORIGINAL_REPORTS",previous_matrix=ident(old_raw),current_matrix=ident(raw),changed_groups=changes,
 all_other33_group_rows_unchanged=True,original_coordinator_metadata_unchanged=True,all_cases_recounted=16365,buckets=buckets,
 other_image_PASS_not_transferred=True,all_original_failure_outcomes_retained=True)
(out/"update-proof.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=proof["status"],buckets=buckets,files={p.name:dict(path=str(p),**ident(p.read_bytes())) for p in sorted(out.iterdir())})),flush=True)
