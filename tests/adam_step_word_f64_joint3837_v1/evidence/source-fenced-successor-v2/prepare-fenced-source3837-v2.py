"""Derive one independent source-only successor after the original launch is formally future-fenced."""
import ast,hashlib,json
from pathlib import Path
W=Path("/run/heptatorch-optimizer-joint3836-workbench-v1")
OLD=W/"joint3837-consumer-prepared-v1/source-transfer-v1"
OUT=W/"joint3837-source-successor-v2"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def write(n,b):
 with(OUT/n).open("xb")as f:f.write(b)
 (OUT/n).chmod(0o644)
def main():
 old=(OLD/"controller.py").read_bytes();need(pin(old)==dict(bytes=3432,sha256="04fbebbc16b9bb33ea79f3a355df6aa3bbd4e48e842c720990ce7ce68084fef9"),"entire original8bbc source controller")
 fence=(OUT/"official-fence.json").read_bytes();need(pin(fence)==dict(bytes=820,sha256="581a4bcd680da7a6268cc3276933c4315034eec865e54daee469e1cdab759bc5"),"entire official original fence")
 guard="""fence_path=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28e86d7d0-774e-8bbc/launch.json")
fence_stat=fence_path.lstat();assert stat.S_ISREG(fence_stat.st_mode)and not fence_path.is_symlink()and fence_stat.st_nlink==1
fence_raw=fence_path.read_bytes();fence_now=fence_path.lstat()
physical_keys=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
assert [getattr(fence_stat,k)for k in physical_keys]==[getattr(fence_now,k)for k in physical_keys]
assert len(fence_raw)==820 and hashlib.sha256(fence_raw).hexdigest()=="581a4bcd680da7a6268cc3276933c4315034eec865e54daee469e1cdab759bc5"
fence_record=json.loads(fence_raw)
assert fence_record["schema"]=="hepta.remote-launch-retirement.v1"and fence_record["backend"]=="retired_unobserved"and fence_record["original_request_must_not_be_replayed"]is True
assert fence_record["job_id"]=="1a28e86d7d0-774e-8bbc"and fence_record["request_digest"]=="b908754d588a45357932b5a9cfacb79a63fb293115e33f748a676880f1f4b789"
assert fence_record["historical_execution_outcome"]=="unknown"and fence_record["current_process_quiescence_verified"]is False and fence_record["business_effects_reverted"]is False
fence_directory=fence_path.parent.lstat();fence_lock=(fence_path.parent/"launch.lock").lstat()
assert stat.S_ISDIR(fence_directory.st_mode)and not fence_path.parent.is_symlink()
assert dict(device=fence_directory.st_dev,inode=fence_directory.st_ino,uid=fence_directory.st_uid)==fence_record["directory_identity"]
assert stat.S_ISREG(fence_lock.st_mode)and fence_lock.st_nlink==1 and fence_lock.st_size==0 and dict(device=fence_lock.st_dev,inode=fence_lock.st_ino,uid=fence_lock.st_uid)==fence_record["launch_lock_identity"]
original_output=Path("/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v1")
assert not original_output.exists()and not original_output.is_symlink(),"original UNKNOWN output root must remain absent"
successor_fence=dict(schema="heptatorch.f64-step16.joint3837.exact-original-fence-admission.v1",job_id=fence_record["job_id"],request_digest=fence_record["request_digest"],fence=dict(bytes=len(fence_raw),sha256=hashlib.sha256(fence_raw).hexdigest()),actual_fence_physical=[getattr(fence_stat,k)for k in physical_keys],original_output_root=str(original_output),original_output_absent_at_admission=True,historical_execution_outcome="unknown",current_process_quiescence_verified=False,business_effects_reverted=False,original_request_replayed=False,source_package_unchanged=True)
"""
 value=old.decode();changes=[]
 def replace(before,after,count=1):
  nonlocal value
  need(value.count(before)==count and before!=after,"whole successor counted edit");value=value.replace(before,after);changes.append(dict(before=before,after=after,count=count))
 replace("from pathlib import Path\n","from pathlib import Path\n"+guard)
 replace('root=Path("/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v1");root.mkdir(parents=True,exist_ok=False)','root=Path("/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v2");root.mkdir(parents=True,exist_ok=False)\n(root/"original-launch-fence.json").write_bytes(fence_raw)\n(root/"successor-fence-admission.json").write_text(json.dumps(successor_fence,sort_keys=True,indent=2)+"\\n")')
 after=value.encode();ast.parse(after);b=after
 for e in reversed(changes):
  x=e["before"].encode();y=e["after"].encode();need(b.count(y)==e["count"],"whole successor reverse count");b=b.replace(y,x)
 need(b==old,"whole original source controller recovered")
 original_request=(OLD/"request.json").read_bytes();q=json.loads(original_request);need(q["args"][4].encode()==old and q["timeout_seconds"]==1800,"entire original source request")
 q["args"][4]=value;q["idempotency_key"]="heptatorch-F64step16-joint3837-retain800-source-v2-after-fenced8bbc"
 request=(json.dumps(q,sort_keys=True,indent=2)+"\n").encode()
 inverse=dict(schema="heptatorch.f64-step16.joint3837.fenced-source-successor-inverse.v1",original=pin(old),derived=pin(after),changes=changes,whole_forward_reverse=True,original_source_package_index=dict(bytes=19680,sha256="47041e339a57711c692e94471a097bffd6d20fbe08c7b88402f29afc5afd2752"),original_source_package_and_stdin_unchanged=True,original_child_timeout_seconds=1200,original_outer_timeout_seconds=1800)
 write("previous-controller.py",old);write("controller.py",after);write("controller-inverse.json",(json.dumps(inverse,sort_keys=True,indent=2)+"\n").encode());write("previous-request.json",original_request);write("request.json",request)
 original=(W/"prepare-numeric-request3837.py").read_bytes();before=b'NEW_ROOT="/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v1"';after_text=b'NEW_ROOT="/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v2"';need(original.count(before)==1,"one exact future observer root binding");derived=original.replace(before,after_text);need(derived.replace(after_text,before)==original,"whole request preparer reverse");ast.parse(derived)
 write("previous-prepare-numeric-request.py",original);write("prepare-numeric-request.py",derived);write("request-preparer-inverse.json",(json.dumps(dict(original=pin(original),derived=pin(derived),changes=[dict(before=before.decode(),after=after_text.decode(),count=1)],whole_forward_reverse=True),sort_keys=True,indent=2)+"\n").encode())
 report=dict(schema="heptatorch.f64-step16.joint3837.fenced-source-successor-preparation.v1",status="PASS_COMPLETE_FENCE_BOUND_SUCCESSOR_PREPARATION_ONLY",controller=pin(after),request=pin(request),source_index=inverse["original_source_package_index"],whole_original_source_controller_recovered=True,whole_successor_edits=2,stdin_unchanged=True,original_child_timeout_seconds=1200,original_outer_timeout_seconds=1800,historical_execution_outcome="unknown",current_process_quiescence_verified=False,old_reference_unchanged=True,source_job_started=False,native_job_started=False,pure_job_started=False)
 write("report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
