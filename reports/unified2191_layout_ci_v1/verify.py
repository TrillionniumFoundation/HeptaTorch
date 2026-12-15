"""Verify official GitHub completion against the entire decoded job log."""
import hashlib,json,sys
from pathlib import Path
out=Path("/home/qian-qi/heptatorch-1b03-unified2191-ci-official-v1")
assert not out.exists();out.mkdir()
payload=json.load(sys.stdin)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,raw):
 b=raw.encode();(out/name).write_bytes(b);return dict(bytes=len(b),sha256=sha(b))
def dump(name,value):return save(name,json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
pins={k:save(k,v)for k,v in payload.items()}
pins["verify.py"]=save("verify.py",sys.argv[1])
run=json.loads(payload["official-run.json"]);jobs=json.loads(payload["official-jobs.json"]);artifacts=json.loads(payload["official-artifacts.json"])
log=payload["official-job.log"];lines=log.splitlines()
assert run["id"]==49546739070 and run["status"]=="completed" and run["conclusion"]=="success"
assert run["head_sha"]=="a597432953ba9bbc162b9f19ee2729b184806814" and run["event"]=="push" and run["head_branch"]=="main" and run["run_attempt"]==1
assert run["path"]==".github/workflows/hia-unified2191-layout.yml"
assert len(jobs["jobs"])==1
job=jobs["jobs"][0];assert job["id"]==152549883969 and job["status"]=="completed" and job["conclusion"]=="success" and job["run_id"]==run["id"]
assert job["steps"] and all(s["status"]=="completed" and (s["conclusion"]=="success" or(s["name"]=="Retry a failed artifact upload once"and s["conclusion"]=="skipped"))for s in job["steps"])
assert len(artifacts["artifacts"])==1;artifact=artifacts["artifacts"][0]
assert artifact["id"]==16885238581 and artifact["size_in_bytes"]==1255686067 and not artifact["expired"]
digest="1123db681bc68a9798647e0eae28f90c0aa42143e8d9cb77f1985f0896d880eb"
assert artifact["digest"]=="sha256:"+digest and artifact["workflow_run"]["id"]==run["id"] and artifact["workflow_run"]["head_sha"]==run["head_sha"]
assert "SHA256 digest of uploaded artifact zip is "+digest in log
assert "Artifact ID is 16885238581" in log and "Final size is 1255686067 bytes" in log
assert "PRIMARY_ID: 16885238581" in log and "PRIMARY_DIGEST: "+digest in log
assert "##[error]"not in log
observed=[]
for line in lines:
 if "Z {"in line:
  try:observed.append(json.loads(line[line.index("{"):]))
  except json.JSONDecodeError:pass
gate=[v for v in observed if v.get("status")=="PASS_COLD_PAIR_AND_COMPLETE_FRESH_LAYOUT_GATES_PENDING_ARTIFACT"]
assert len(gate)==1;gate=gate[0]
assert gate["workflow_commit"]==run["head_sha"] and gate["native_matrix_cases"]==7050 and gate["fresh_actual_torch_cases"]==6912
assert gate["cold_builds"]==2 and gate["artifacts_per_build"]==527 and gate["source_files"]==491
assert gate["complete_outer_processes"]==15 and gate["complete_outer_streams"]==30 and gate["final_compile_link_processes"]==82 and gate["final_original_compile_streams"]==164
assert gate["private_files"]==17467 and gate["isolation_cases"]==8 and gate["integration_cases"]==36
assert gate["runtime_source_sha256"]=="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d" and gate["runtime_native_sha256"]=="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
assert gate["full_pytorch_rewrite_complete"]is False and gate["original35_cases_added"]==0 and gate["cross_family_mixed_graph_qualified"]is False
owner=gate["full_owner_replay"]
assert owner["status"]=="PASS_COMPLETE_OWNER_STORAGE_READBACK" and owner["observations"]==21951 and owner["unique_owners"]==16274 and owner["reconstructed_raw_bytes"]==102845845872 and owner["owner_bytes_sampled"]is False
cold=[v for v in observed if v.get("status")=="PASS_UNIFIED_NATIVE_BUILD_ONLY"]
assert len(cold)==2 and all(v["native"]["sha256"]==gate["runtime_native_sha256"]and v["native"]["bytes"]==8347648 and v["functions"]==2191 and v["units"]==40 for v in cold)
recovery=[v for v in observed if v.get("status")=="PASS_COMPLETE_TEXT_SOURCE_RECOVERY"]
assert len(recovery)==1 and recovery[0]["tar_members"]==93625 and recovery[0]["original_bytes"]==592613668 and recovery[0]["source_files"]==491 and recovery[0]["inherited_native_executed"]is False
dependencies=[v for v in observed if v.get("status")=="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT"]
assert len(dependencies)==3 and all(v["torch_version"]=="2.15.0+cpu" and v["torch_git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and v["wheels"]==11 for v in dependencies)
proof=dict(schema="heptatorch.unified2191.layout-ci.official-completion.v1",status="PASS_OFFICIAL_CI_COMPLETE_COLD_LAYOUT_AND_FINALIZED_ARTIFACT",official_workflow_success_verified=True,independent_GitHub_Actions_execution=True,run_id=run["id"],job_id=job["id"],workflow_commit=run["head_sha"],workflow_url=run["html_url"],run_created_at=run["created_at"],run_updated_at=run["updated_at"],run_attempt=run["run_attempt"],all_steps_succeeded_except_unused_upload_retry=True,artifact=artifact,original_ci_gate=gate,original_ci_pending_artifact_resolved_by_official_completion=True,all_decoded_job_log_characters_read=len(log),all_decoded_job_log_lines=len(lines),original_responses_and_log=pins,artifact_zip_downloaded_or_independently_rehashed=False,source_archive_members_read_in_CI=93625,source_archive_original_bytes_read_in_CI=592613668,original35_cases_added=0,full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
identity=dump("qualification.json",proof)
for name,pin in pins.items():
 b=(out/name).read_bytes();assert len(b)==pin["bytes"]and sha(b)==pin["sha256"]
print(json.dumps(dict(status=proof["status"],qualification=identity,log=pins["official-job.log"],run_id=run["id"],artifact_id=artifact["id"],native_cases=7050,fresh_actual_references=6912),sort_keys=True))
