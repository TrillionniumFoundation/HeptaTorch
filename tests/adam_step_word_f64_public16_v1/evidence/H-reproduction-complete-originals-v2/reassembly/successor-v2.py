import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
old=Path("/tmp/HeptaTorch-adam-step-word-H-complete-archive-reassembly-v1");assert not old.exists()and not old.is_symlink(),"fenced UNKNOWN output remains absent"
root=Path("/tmp/HeptaTorch-adam-step-word-H-complete-archive-reassembly-v2");root.mkdir(parents=True,exist_ok=False)
raw=sys.stdin.buffer.read();assert len(raw)==5672 and hashlib.sha256(raw).hexdigest()=="50ddddbaf859f9b6c438bd1eaa493284ab425bf5e10be5518e003e86ce9bc811"
with(root/"restore.py").open("xb")as f:f.write(raw)
(root/"restore.py").chmod(0o644)
process=Path("/tmp/HeptaTorch-joint-scalar67-ad3836-native-H-v1/package/basis-process.py")
assert hashlib.sha256(process.read_bytes()).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
spec=importlib.util.spec_from_file_location("original_process",process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
control=root/"control";control.mkdir()
argv=[sys.executable,"-I","-S","-B",str(root/"restore.py"),"--package","/tmp/HeptaTorch-adam-step-word-original16-H-complete-archive-v1","--cold-package","/tmp/HeptaTorch-primary-offline-recovery-v1/repository/tools/current_runtime/optimizer_scalar67_step64_v1/evidence/complete-actual-native-v3","--output",str(root/"actual-v1")]
receipt=P.execute(argv,control,1200,cwd=root,mirror_stderr=False)
result=dict(schema="heptatorch.step-word-F64.archive-reassembly-supervision.v1",process=receipt,restore_source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),native_executed=False,Torch_executed=False,status="PASS"if receipt["exit_code"]==0 else "FAIL")
(root/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True),flush=True)
assert receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and receipt["stderr_bytes"]==0 and not any(receipt.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
