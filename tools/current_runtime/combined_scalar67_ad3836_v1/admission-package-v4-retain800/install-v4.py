import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
failed=Path("/tmp/HeptaTorch-joint3836-retain800-readonly-admission-H-v1/report.json").read_bytes();assert len(failed)==2626 and hashlib.sha256(failed).hexdigest()=="8cddb0f405da927ed7995bb58155e28c42357483cd46b6f0fa6246bd661e997a"
root=Path("/tmp/HeptaTorch-joint3836-retain800-readonly-admission-H-v2");root.mkdir(parents=True,exist_ok=False)
raw=sys.stdin.buffer.read()
assert len(raw)==185835 and hashlib.sha256(raw).hexdigest()=="4277cc7b0f06b61625a120980c8f72921bff99aa90f7f28924da9fe984495479"
bundle=json.loads(raw);package=root/"package";package.mkdir()
for row in bundle["files"]:
 p=package/row["path"];b=row["content"].encode();assert len(b)==row["bytes"]and hashlib.sha256(b).hexdigest()==row["sha256"]
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==0o644
process=Path("/tmp/HeptaTorch-joint-scalar67-ad3836-native-H-v1/package/basis-process.py")
assert hashlib.sha256(process.read_bytes()).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
s=importlib.util.spec_from_file_location("original_process",process);P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
control=root/"control";control.mkdir()
argv=[sys.executable,"-I","-S","-B",str(package/"run_admission.py"),"--source-root","/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/source","--build-root","/tmp/HeptaTorch-joint3836-retain800-native-H-v1/native/build","--basis","/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis","--source-package","/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/package","--output",str(root/"actual/report.json")]
receipt=P.execute(argv,control,1200,cwd=root,mirror_stderr=False)
report=dict(schema="heptatorch.joint3836-retain800.readonly-admission-supervision.v1",process=receipt,source_files=[{k:r[k]for k in("path","bytes","sha256")}for r in bundle["files"]],status="PASS"if receipt.get("exit_code")==0 else "FAIL")
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
assert receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and receipt["stderr_bytes"]==0 and not any(receipt.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
