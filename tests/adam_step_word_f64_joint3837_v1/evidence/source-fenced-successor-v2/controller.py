import base64,hashlib,importlib.util,json,os,stat,sys,zlib
from pathlib import Path
fence_path=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28e86d7d0-774e-8bbc/launch.json")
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
os.umask(0o022)
root=Path("/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v2");root.mkdir(parents=True,exist_ok=False)
(root/"original-launch-fence.json").write_bytes(fence_raw)
(root/"successor-fence-admission.json").write_text(json.dumps(successor_fence,sort_keys=True,indent=2)+"\n")
compressed=base64.b64decode(sys.stdin.buffer.read(),validate=True)
assert len(compressed)==334096 and hashlib.sha256(compressed).hexdigest()=="2e07c56c8653f90b33c410a8bf03a225c0b8773c5a976d86eeb9489c2d336d39"
d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(compressed)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==1575990 and hashlib.sha256(raw).hexdigest()=="54dcafec90155efbd7ed668422e5af9376fa3b35dab460a43f4764fd3de10038"
bundle=json.loads(raw);assert bundle["schema"]=="heptatorch.f64-step16-joint3837.source-transfer.v1"and len(bundle["files"])==99
package=root/"source-package";package.mkdir();names=set()
for row in bundle["files"]:
 rel=Path(row["path"]);assert not rel.is_absolute()and ".."not in rel.parts and "\\"not in row["path"]and row["path"]not in names;names.add(row["path"])
 b=row["content"].encode();assert len(b)==row["bytes"]and hashlib.sha256(b).hexdigest()==row["sha256"]
 p=package/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b and p.stat().st_nlink==1 and stat.S_IMODE(p.stat().st_mode)==0o644
assert {p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==names
lock=(package/"source-lock.json").read_bytes();assert len(lock)==19680 and hashlib.sha256(lock).hexdigest()=="47041e339a57711c692e94471a097bffd6d20fbe08c7b88402f29afc5afd2752"
process=package/"basis-consumer/basis-process.py";assert hashlib.sha256(process.read_bytes()).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
s=importlib.util.spec_from_file_location("original_process",process);P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
control=root/"source-control";control.mkdir()
argv=[sys.executable,"-I","-S","-B",str(package/"source_gate.py"),"--package",str(package),"--source-lock-sha256","47041e339a57711c692e94471a097bffd6d20fbe08c7b88402f29afc5afd2752","--output",str(root/"source-actual-v1")]
receipt=P.execute(argv,control,1200,cwd=root,mirror_stderr=False)
data=(root/"source-actual-v1/report.json").read_bytes()if(root/"source-actual-v1/report.json").is_file()else None
report=dict(schema="heptatorch.f64-step16-joint3837.original-supervised-source.v1",status="PASS_ORIGINAL_F64_STEP16_CONSUMER_SOURCE99"if receipt["exit_code"]==0 else "FAIL_SOURCE",process=receipt,source_index=dict(bytes=len(lock),sha256=hashlib.sha256(lock).hexdigest()),source_report=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())if data is not None else None,compressed_source=dict(bytes=len(compressed),sha256=hashlib.sha256(compressed).hexdigest()),uncompressed_source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
assert receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and receipt["stderr_bytes"]==0 and not any(receipt.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
