"""Verify complete official mixed2230 CI completion and finalized artifact identity."""
import hashlib,json,sys
from pathlib import Path
out=Path("/home/qian-qi/heptatorch-1b03-cross2230-ci-official-v1")
out.mkdir(exist_ok=False);payload=json.load(sys.stdin)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,raw):
 b=raw.encode();(out/name).write_bytes(b);return dict(bytes=len(b),sha256=sha(b))
def dump(name,value):return save(name,json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
pins={k:save(k,v)for k,v in payload.items()};pins["verify.py"]=save("verify.py",sys.argv[1])
run=json.loads(payload["official-run.json"]);jobs=json.loads(payload["official-jobs.json"]);artifacts=json.loads(payload["official-artifacts.json"])
log=payload["official-job.log"];lines=log.splitlines()
assert run["id"]==49571829338 and run["status"]=="completed"and run["conclusion"]=="success"
assert run["head_sha"]=="90898bb13f3bcbfd540e56eca3f68304ad0a57f1"and run["event"]=="push"and run["head_branch"]=="main"and run["run_attempt"]==1
assert run["path"]==".github/workflows/hia-cross-family2230.yml"
assert len(jobs["jobs"])==1
job=jobs["jobs"][0];assert job["id"]==152639149878 and job["status"]=="completed"and job["conclusion"]=="success"and job["run_id"]==run["id"]
assert job["steps"]and all(s["status"]=="completed"and(s["conclusion"]=="success"or(s["name"]=="Retry a failed artifact upload once"and s["conclusion"]=="skipped"))for s in job["steps"])
assert len(artifacts["artifacts"])==1;artifact=artifacts["artifacts"][0]
assert artifact["id"]==16898115755 and artifact["size_in_bytes"]==1246808417 and not artifact["expired"]
digest="ea1e3c8934262faa5dc30e31d7c2f16e50d0c4e0662f94cc3157ba7edf9f8dad"
assert artifact["name"]=="hia-cross-family2230-49571829338-1"and artifact["digest"]=="sha256:"+digest
assert artifact["workflow_run"]["id"]==run["id"]and artifact["workflow_run"]["head_sha"]==run["head_sha"]
assert "SHA256 digest of uploaded artifact zip is "+digest in log and "Artifact ID is 16898115755"in log
assert "Final size is 1246808417 bytes"in log and "PRIMARY_ID: 16898115755"in log and "PRIMARY_DIGEST: "+digest in log
assert "##[error]"not in log
observed=[]
for line in lines:
 if "Z {"in line:
  try:observed.append(json.loads(line[line.index("{"):]))
  except json.JSONDecodeError:pass
def rows(status):return[v for v in observed if v.get("status")==status]
def one(status):
 r=rows(status);assert len(r)==1,(status,len(r));return r[0]
gate=one("PASS_TWO_COLD_BUILDS_AND_COMPLETE_FRESH_MIXED88_PENDING_ARTIFACT")
assert gate["workflow_commit"]==run["head_sha"]and gate["functions"]==2230 and gate["units"]==40
assert gate["source_sha256"]=="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"
assert gate["native_sha256"]=="528f61f9257ead7ee460830d3176485453d6fd1e7fe51947cad20ff9db62eb76"
assert gate["cold_builds"]==gate["parent_cold_builds"]==2 and gate["compared_artifacts_per_native_build"]==126
assert gate["rebuilt_parent_artifacts_per_build"]==527 and gate["linker_complete_compared_files"]==440
assert gate["fresh_reference_cases"]==88 and gate["supported_cases"]==80 and gate["refusals"]==8
assert gate["frames"]==5440 and gate["owner_observations"]==18268 and gate["ordered_events"]==23708
assert gate["fields"]==117232 and gate["raw_files_consumed"]==2675
assert gate["complete_private_installation_files"]==17467 and gate["wheel_members"]==12567
assert gate["all_original_numerical_lifecycle_rollback_and_count_predicates_preserved"]and gate["whole_source_inverses_and_all_physical_build_files_unchanged"]
assert gate["full_pytorch_rewrite_complete"]is False and gate["original35_cases_added"]==0
assert gate["full_contracts_closed"]==dict(declarations=0,derivatives=0,subsystems=0)
assert gate["multi_parent_Add_qualified"]is False and gate["native_allocator_faults_executed"]is False and gate["retained_graph_only"]is True
counts=dict(backwards=500,chain_holds_reclaimed=352,clears=80,create_refusals=304,create_rollbacks=352,domain_refusals=8,
 format_refusals=264,gradients_created=160,late_rollbacks=500,legacy_family_refusals=352,private_chain_backwards=80,
 private_intermediates_retained=236,private_leaf_backwards=100,snapshots=6896,tensors_retired=692,views_created=352)
assert gate["actual_counts"]==counts and counts["snapshots"]*17==gate["fields"]
completed=[r for r in observed if "completed"in r and "name"in r and "counts"in r]
assert [r["completed"]for r in completed]==list(range(1,89))and len({r["name"]for r in completed})==88
totals={}
for r in completed:
 for k,v in r["counts"].items():totals[k]=totals.get(k,0)+v
assert totals==counts
native=one("PASS_COMPLETE_TYPED_BACKWARD88_NATIVE");raw=one("PASS_COMPLETE_TYPED_BACKWARD88_RAW_REPLAY")
supervised=one("PASS_SUPERVISED_TYPED_BACKWARD88_WITH_COMPLETE_RAW_REPLAY")
for r in(native,raw,supervised):
 assert r["actual_counts"]==counts and r["frames"]==5440 and r["owner_observations"]==18268 and r["ordered_events"]==23708
assert raw["children"]==88 and raw["files_consumed"]==2675 and raw["fields"]==117232
assert raw["every_original_frame_and_Owner_object_consumed"]and raw["all80_actual_backward_cases_rechecked"]
assert raw["all_full_Owner_rollback_predicates_reexecuted"]and raw["all_gradient_math_full17_leaf_binding_accumulation_clear_and_release_reexecuted"]
assert raw["replay_executable_or_Torch_launched"]is False and raw["reader_is_not_independent_numerical_oracle"]is True
actual=one("PASS_INDEPENDENT_COLD2230_MIXED88_NATIVE_AND_COMPLETE_REPLAY")
assert actual["original_reference_cases"]==88 and actual["actual_supported_cases"]==80 and actual["files_consumed"]==2675 and actual["fields"]==117232
cold=rows("PASS_CURRENT_NATIVE_BUILD_ONLY")
assert len(cold)==2 and all(r["native"]==dict(bytes=8417280,sha256=gate["native_sha256"])and r["functions"]==2230 and r["units"]==40 for r in cold)
parents=rows("PASS_UNIFIED_NATIVE_BUILD_ONLY")
assert len(parents)==2 and all(r["native"]==dict(bytes=8347648,sha256="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18")and r["functions"]==2191 and r["units"]==40 for r in parents)
parent_bindings=rows("PASS_COMPLETE_UNIFIED2191_COLD_PAIR");assert len(parent_bindings)==2 and parent_bindings[0]==parent_bindings[1]
assert parent_bindings[0]["artifacts_per_build"]==527 and parent_bindings[0]["final_compile_link_processes"]==82
mixed_bindings=rows("PASS_COMPLETE_COLD2230_CI_BINDING");assert len(mixed_bindings)==2 and mixed_bindings[0]==mixed_bindings[1]
assert mixed_bindings[0]["all_build_files"]==366 and mixed_bindings[0]["gate_sources"]==34 and mixed_bindings[0]["compared_native_artifacts"]==126
image_pairs=rows("PASS_IMAGE16_COMPLETE_COLD_TOOL_BYTE_IDENTITY");assert len(image_pairs)==2 and image_pairs[0]==image_pairs[1]and image_pairs[0]["compared_files"]==440
image16=rows("PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY")
assert len(image16)==2 and all(r["native_bytes"]==450560 and r["native_sha256"]=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"for r in image16)
compiler=one("PASS_NATIVE_TOOLCHAIN_BUILD_ONLY")["tools"]["compiler"]
assert compiler["bytes"]==729088 and compiler["sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
recovery=one("PASS_COMPLETE_TEXT_SOURCE_RECOVERY")
assert recovery["tar_members"]==93625 and recovery["original_bytes"]==592613668 and recovery["source_files"]==491 and recovery["inherited_native_executed"]is False
dependencies=rows("PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT")
assert len(dependencies)==3 and all(r["torch_version"]=="2.15.0+cpu"and r["torch_git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"and r["wheels"]==11 for r in dependencies)
archive=one("EVIDENCE_ARCHIVED")
assert archive["members"]==28280 and archive["missing_inputs"]==[]and archive["qualification"]=="transport-only"
assert archive["archive_sha256"]=="05f4a5c57e3359af3b9c65d9c843757f0a76619444d371e51f1086a2458ed7a8"
proof=dict(schema="heptatorch.cross2230.mixed88-ci.official-completion.v1",
 status="PASS_OFFICIAL_CI_COMPLETE_COLD_MIXED88_AND_FINALIZED_ARTIFACT",
 official_workflow_success_verified=True,independent_GitHub_Actions_execution=True,
 run_id=run["id"],job_id=job["id"],workflow_commit=run["head_sha"],workflow_url=run["html_url"],
 run_created_at=run["created_at"],run_updated_at=run["updated_at"],run_attempt=run["run_attempt"],
 all_steps_succeeded_except_unused_upload_retry=True,artifact=artifact,original_ci_gate=gate,
 original_ci_pending_artifact_resolved_by_official_completion=True,all88_complete_case_totals_independently_summed=True,
 original_native_and_replay_totals_equal=True,all_decoded_job_log_characters_read=len(log),
 all_decoded_job_log_lines=len(lines),original_responses_and_log=pins,
 artifact_zip_downloaded_or_independently_rehashed=False,original_archive=archive,
 source_archive_members_read_in_CI=93625,source_archive_original_bytes_read_in_CI=592613668,
 original35_cases_added=0,full_pytorch_rewrite_complete=False,
 complete_PyTorch_contracts_closed=dict(declarations=0,derivatives=0,subsystems=0))
identity=dump("qualification.json",proof)
for name,pin in pins.items():
 b=(out/name).read_bytes();assert len(b)==pin["bytes"]and sha(b)==pin["sha256"]
print(json.dumps(dict(status=proof["status"],qualification=identity,log=pins["official-job.log"],run_id=run["id"],artifact_id=artifact["id"],native_cases=88,supported_cases=80,backwards=500,late_rollbacks=500),sort_keys=True))
