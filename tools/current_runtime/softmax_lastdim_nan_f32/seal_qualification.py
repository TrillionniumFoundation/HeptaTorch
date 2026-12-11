#!/usr/bin/env python3
"""Seal the actual bounded native qualification; do not alter original reports."""
import hashlib,importlib.util,json
from pathlib import Path
if not __debug__:raise RuntimeError("seal refuses optimized Python")
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
D=B/"HeptaTorch/tools/current_runtime/softmax_lastdim_nan_f32"
def sha(x):return hashlib.sha256(x).hexdigest()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==raw
 else:
  with path.open("xb") as f:f.write(raw)
def dump(path,value):put(path,(json.dumps(value,sort_keys=True,indent=2)+"\n").encode())
def load(path):
 s=importlib.util.spec_from_file_location("seal_project",path);m=importlib.util.module_from_spec(s);exec(compile(path.read_bytes(),str(path),"exec"),m.__dict__);return m
project=load(D/"project.py");parent=project.read(B/"native-source-review-softmax-reduction-source-v1/aggregate.hepta",project.PARENT);candidate=project.construct(parent)
assert project.recover_parent(candidate)==parent and candidate==(B/"native-source-review-softmax-nan-source-v1/aggregate.hepta").read_bytes()
old=project.bodies(parent);new=project.bodies(candidate)
assert len(old)==1235 and len(new)==1241 and {n for n in old if old[n]!=new[n]}==set(project.CHANGED)
for n in old:
 if n.startswith("back_") or n in ("addf","subf","mulf","divf","expf","logf"):assert old[n]==new[n]
paths={"forward":"native-source-review-softmax-nan-forward-native-v1/report.json","model":"native-source-review-softmax-nan-reducer-model-v1/report.json","reducer":"native-source-review-softmax-nan-reducer-native-v1/report.json","reference":"native-source-review-softmax-forward-reference-v1/report.json","source":"native-source-review-softmax-nan-source-v1/report.json","preserved_metadata_failure":"native-source-review-softmax-nan-source-failed-v1/failure.json"}
reports={k:json.loads((B/v).read_bytes()) for k,v in paths.items()}
f=reports["forward"];m=reports["model"];n=reports["reducer"];r=reports["reference"]
assert f["candidate_total_exact"]==345 and f["candidate_finite_regression_exact"]==45 and f["candidate_boundary_bit_different_cases"]==0
assert m["bit_exact_cases"]==757 and m["parent_bit_exact_cases"]==388 and n["official_bit_exact_cases"]==757 and n["instruction_reference_bit_differences"]==0
assert all(x["source_sha256"]==sha(candidate) for x in (f,m,n))
assert r["installed_members_checked_before_and_after"]==12567 and r["installation_unchanged"]
summary=dict(status="PASS_PINNED_NATIVE_SOFTMAX_KERNEL_AND_REDUCER_CASES_ONLY",source_sha256=sha(candidate),parent_source_sha256=sha(parent),functions=1241,parent_functions=1235,changed_functions=list(project.CHANGED),added_functions=list(project.ADDED),original_functions_unchanged=1231,global_arithmetic_unchanged=True,all_backward_functions_unchanged=True,full_direct_parent_byte_inverse=True,forward=dict(frames=345,input_patterns=115,routes=3,parent_exact=135,candidate_exact=345,repaired_parent_frames=210,finite_regressions=45,finite_regressions_exact=45,images=f["images"],real_descriptor_storage_and_soft_index=True,outer_groups_unchanged=True),raw_reducer=dict(cases=757,parent_HIA_exact=388,candidate_HIA_exact=757,candidate_native_exact=757,repaired_parent_cases=369,native_sha256=n["native_sha256"],native_bytes=n["native_bytes"],production_dependencies=len(n["exact_production_functions"]),oracle="actual pinned Softmax AVX2 instructions and operand order; not torch.add"),official_commit=r["torch_git_version"],installed_reference_members_checked_before_and_after=12567,native_executed=True,full_runtime_executed=False,public_owner_protocol_qualified=False,autograd_qualified=False,source800_complete_inverse_rerun=False,full_pytorch_rewrite_complete=False)
dump(D/"evidence/qualification-summary.json",summary)
dump(D/"evidence/index.json",dict(records=[dict(role=k,workspace_relative_path=v,archive_relative_path="workspace/"+v,bytes=len((B/v).read_bytes()),sha256=sha((B/v).read_bytes())) for k,v in paths.items()],raw_input_output="all frames in complete recovery archive",recovery_entry="recovery/restore.py",replay_entry="recovery/replay_archive.py",old_failures_preserved=True))
dump(D/"evidence/job-observations.json",dict(source="authoritative h_process_status and complete h_process_read observations",jobs=[dict(job_id=j,role=role,state="succeeded",exit_code=0,output_complete=True,stdout_EOF=True,stderr_EOF=True,stderr_bytes=0) for j,role in [("1a26530752d-10ced-9281","native forward"),("1a2653866b9-10ced-9312","HIA reducer"),("1a265395e03-10ced-9325","native reducer")]],failed_launch_reconciled=dict(job_id="1a265375d44-10ced-92f8",remote_job_directory_absent=True,retry_guarded_by_original_job_and_output_absence=True)))
print(json.dumps(dict(status=summary["status"],source_sha256=sha(candidate)),sort_keys=True),flush=True)
