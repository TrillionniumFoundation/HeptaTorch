import hashlib,json,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1");control=root/"control-v2";run=root/"typed-controls-run-v3"
payload=json.load(sys.stdin)
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):
 raw=p.read_bytes();return dict(bytes=len(raw),sha256=sha(raw))
for name,text in payload.items():
 p=control/name
 if p.exists():assert p.read_bytes()==text.encode()
 else:
  with p.open("xb")as f:f.write(text.encode())
 assert p.read_bytes()==text.encode()
a=json.loads(payload["typed-v3-authority.sdk.json"]);s=json.loads(payload["typed-v3-complete-streams.sdk.json"])
assert a["job_id"]==s["job_id"]=="1a27a237cfc-10ced-1d9a1"
assert a["state"]=="succeeded"and a["exit_code"]==0 and not a["timed_out"]and not a["cancelled"]
assert a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]and a["log_errors"]==dict(stdout=None,stderr=None)
for kind in ("stdout","stderr"):
 row=s[kind];raw=bytes.fromhex(row["bytes_hex"])
 assert row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)==a["log_bytes"][kind]["stored"]==a["log_bytes"][kind]["seen"]
 assert row["eof"]and not a["log_truncated"][kind]and a["log_synced"][kind]
assert s["stderr"]["size"]==0
terminal=json.loads(bytes.fromhex(s["stdout"]["bytes_hex"]))
q=json.loads((run/"report.json").read_bytes());p=json.loads((run/"complete1175-physical-replay.json").read_bytes())
assert terminal=={k:q.get(k)for k in ("status","tensor_cases","physical_sessions","frames","checks","error")}
assert q["status"]=="PASS_CURRENT2019_F64_NOAD_WITH_TWO_EXPLICIT_TYPED_CONTROLS"
assert(q["tensor_cases"],q["physical_sessions"],q["frames"],q["checks"],q["owner_reads"],q["mapping_reads"])==(1124,1175,55586,392226,30218,14)
for key in ("native_executed","Torch_executed","original_failure_replayed","original1124_F64_inputs_unchanged","original1175_population_unchanged","complete_original1175_physical_replay","complete_current117_artifacts_and_ancestry_before_after_equal","complete_original_source_proof_before_after_equal","complete_private_before_after_equal","complete_producers_before_after_equal"):
 assert q[key]is True,key
assert q["original_successful_sessions_reused"]==1174 and q["fresh_complete_successor_sessions"]==1 and q["new_reference_cases"]==2
assert not q["old_failure_relabelled"]and not q["whole_original1175_reexecuted"]and not q["original1124_reference_replaced"]
assert p["status"]=="PASS_PHYSICAL_F64_VIEW_WITH_TWO_EXPLICIT_TYPED_CONTROLS"and p["actual_allocation_refusals"]==p["identical_request_recoveries"]==3
correction=control/"proof-field-scope-correction.json"
assert ident(correction)==dict(bytes=1843,sha256="dabdfbd52b229b491324114405e47666f912643dff4737e3006cbae1ac69d0e5")
summary={k:v for k,v in q.items()if k not in ("inputs","source_relation","qualifier_relation","original_report","original_outer_report")}
summary.update(schema="heptatorch.common2019.f64-noad.actual-complete-qualification-index.v1",
 actual_qualified_report=ident(run/"report.json"),actual_physical_report=ident(run/"complete1175-physical-replay.json"),
 actual_combined_native_observations=ident(run/"combined-native-observations.json"),
 full_qualified_input_count=len(q["inputs"]),authority_job_id=a["job_id"],authority_exit_code=a["exit_code"],actual_complete_streams=True,
 actual_allocation_refusals=3,identical_request_recoveries=3,all84_live_descriptor_words_checked=p["all84_live_descriptor_words_checked"],
 all8_live_owner_table_inventories_checked=p["all8_live_owner_table_inventories_checked"],original35_groups_executed_here=False,
 whole_original1175_reexecuted=False,all17_retained_control_expectations_unchanged=True,explicit_typed_expectation_changes=[dict(dtype=5,before=7,after=0),dict(dtype=6,before=7,after=0)],
 proof_field_scope_correction=ident(correction),raw_overbroad_proof_field_retained_and_explicitly_corrected=True,
 complete_archive_publication_pending=True)
summary_bytes=(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
summary_path=control/"qualified-summary.json"
if summary_path.exists():assert summary_path.read_bytes()==summary_bytes
else:
 with summary_path.open("xb")as f:f.write(summary_bytes)
print(json.dumps(dict(status=summary["status"],summary=ident(control/"qualified-summary.json"),report=summary["actual_qualified_report"],physical=summary["actual_physical_report"],inputs=summary["full_qualified_input_count"],elapsed_seconds=q["elapsed_seconds"]),sort_keys=True))
