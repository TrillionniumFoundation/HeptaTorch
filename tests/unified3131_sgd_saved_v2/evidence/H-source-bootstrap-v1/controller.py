#!/usr/bin/env python3
"""Only full-source checks. Never invoke a native image or import Torch."""
import gzip, hashlib, importlib.util, json, os, stat, sys, time, traceback
from pathlib import Path
PAYLOAD=Path("/tmp/HeptaTorch-unified3131-sgd-saved-warning-payload-v1.json.gz")
EXPECTED="ff24b7f78e67af8563caf09a143d0af3d72647f03a042f8665d049cbf017fb52"
GROUP=Path("/tmp/HeptaTorch-unified3131-sgd-saved-warning-source-v1")
ROOT=GROUP/"repository"
SHARED=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/build/strict-oracle.lock")
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary entire source: "+str(path))
 with path.open("rb") as stream:digest=hashlib.file_digest(stream,"sha256").hexdigest()
 b=path.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"source unchanged during read")
 return dict(bytes=b.st_size,sha256=digest,mode=stat.S_IMODE(b.st_mode),device=b.st_dev,inode=b.st_ino,mtime_ns=b.st_mtime_ns,ctime_ns=b.st_ctime_ns)
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write(chr(10))
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated Python, all assertions enabled")
 need(not GROUP.exists(),"fresh create-only source-check task")
 before_payload=identity(PAYLOAD);need(before_payload["sha256"]==EXPECTED,"entire immutable transport payload")
 payload_raw=gzip.decompress(PAYLOAD.read_bytes())
 need(len(payload_raw)==1173095 and hashlib.sha256(payload_raw).hexdigest()=="99c5f49c60227799b88e225eea15ea3396a5d9bfaf09fd3cf64f9597e8bece2c","whole decoded immutable source payload")
 payload=json.loads(payload_raw)
 need(payload["schema"]=="heptatorch.unified3131.sgd-saved.warning-source-bootstrap-payload.v2" and payload["source_commit"]=="940e4e43c0f95fe9f95a50ace2b9ca4160093eba","one immutable source revision")
 need(len(payload["files"])==133,"all complete old source files, warning originals and new successor files")
 GROUP.mkdir();ROOT.mkdir();started=time.monotonic()
 result=dict(schema="heptatorch.unified3131.sgd-saved.actual-warning-source-bootstrap.v2",status="RUNNING",native_executed=False,Torch_executed=False,cold_admission_executed=False,numerical_qualification=False)
 processes={}
 before={}
 try:
  for relative,text in sorted(payload["files"].items()):
   path=Path(relative)
   need(not path.is_absolute() and ".." not in path.parts and "." not in path.parts,"literal repository-relative path")
   target=ROOT/path;target.parent.mkdir(parents=True,exist_ok=True);raw=text.encode()
   with target.open("xb") as stream:stream.write(raw)
   target.chmod(0o644);actual=identity(target)
   need(actual["bytes"]==len(raw) and actual["sha256"]==hashlib.sha256(raw).hexdigest(),"every restored entire byte and mode")
   before[str(target)]=actual
  save(GROUP/"sources-before.json",before)
  root_lock=ROOT/"build/strict-oracle.lock"
  shared=SHARED.lstat()
  need(stat.S_ISREG(shared.st_mode) and not SHARED.is_symlink(),"mandatory original shared Oracle lock already exists")
  root_lock.parent.mkdir(parents=True,exist_ok=True)
  os.link(SHARED,root_lock,follow_symlinks=False)
  current=root_lock.lstat();again=SHARED.lstat()
  need(stat.S_ISREG(current.st_mode) and not root_lock.is_symlink() and (current.st_dev,current.st_ino)==(again.st_dev,again.st_ino)==(shared.st_dev,shared.st_ino),"same existing D lock physical inode, never a new private lock")
  save(GROUP/"shared-lock.json",dict(original=str(SHARED),current=str(root_lock),device=current.st_dev,inode=current.st_ino,same_existing_physical_inode=True,private_lock_created=False,lock_acquired_during_source_checks=False))
  resource=load(ROOT/"tools/ci/common2699_original_groups_v1/resource.py","unified3131_source_check_original_resource")
  need(identity(ROOT/"tools/ci/common2699_original_groups_v1/resource.py")["sha256"]=="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3","entire original resource")
  limits=dict(schema="heptatorch.unified3131.sgd-saved.source-only-resource.v1",startup_disk_bytes=1<<30,disk_reserve_bytes=512<<20,startup_memory_bytes=1<<30,memory_reserve_bytes=512<<20,group_output_cap_bytes=64<<20,stop_before_group_bytes=60<<20,sample_interval_seconds=2,only_source_checks=True,native_and_reference_profiles_modified=False)
  initial=resource.observation(GROUP,GROUP);save(GROUP/"resource-start.json",dict(profile=limits,actual=initial))
  need(resource.violation(initial,limits,startup=True) is None,"explicit source-only startup reserves")
  suite=ROOT/"tests/unified3131_sgd_saved_v2"
  plan=[("warning-source",[sys.executable,"-I","-S","-B",str(suite/"check_warning.py"),"--output",str(GROUP/"warning-source-check-v1")],300),
        ("reference-source",[sys.executable,"-I","-S","-B",str(suite/"check_reference.py"),"--output",str(GROUP/"reference-source-check-v1")],300),
        ("full-source",[sys.executable,"-I","-S","-B",str(suite/"check.py"),"--output",str(GROUP/"full-source-check-v1")],300)]
  save(GROUP/"plan.json",[dict(name=n,argv=a,timeout=t) for n,a,t in plan])
  for name,argv,timeout in plan:
   row=resource.observation(GROUP,GROUP)
   need(resource.violation(row,limits,startup=True) is None,"each source stage explicit startup reserves")
   receipt=resource.execute(argv,GROUP/"processes"/name,timeout,GROUP,GROUP,limits);processes[name]=receipt
   need(receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and not receipt.get("timed_out") and not receipt.get("resource_violation") and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup") and not receipt.get("execution_error"),"whole actual source-stage process "+name)
   need((GROUP/"processes"/name/"runner.stderr").read_bytes()==b"","whole strict source-stage stderr")
  warning=json.loads((GROUP/"warning-source-check-v1/report.json").read_bytes())
  need(warning["status"]=="PASS_COMPLETE_SOURCE_INVERSES_AND_WARNING_REFUSALS" and warning["control_count"]==13,"complete actual new warning-source inverses and refusal controls")
  refs=json.loads((GROUP/"reference-source-check-v1/report.json").read_bytes())
  gate=json.loads((GROUP/"full-source-check-v1/report.json").read_bytes())
  need(refs["status"]=="PASS_COMPLETE_REFERENCE_SOURCE_ONLY" and gate["status"]=="PASS_COMPLETE_SOURCE_ONLY","both complete actual source reports")
  result.update(status="PASS_133_WHOLE_SOURCES_AND_EXACT_WARNING_SUCCESSOR_INVERSES",actual_Python=sys.version,reference_source_report=identity(GROUP/"reference-source-check-v1/report.json"),full_source_report=identity(GROUP/"full-source-check-v1/report.json"),all133_sources=True,warning_source_report=identity(GROUP/"warning-source-check-v1/report.json"),source_commit=payload["source_commit"])
 except BaseException:
  result.update(status="FAIL_SOURCE_BOOTSTRAP_RETAINED",traceback=traceback.format_exc());raise
 finally:
  after={path:identity(path) for path in before};save(GROUP/"sources-after.json",after)
  unchanged=before==after and identity(PAYLOAD)==before_payload
  result.update(processes=processes,all_sources_unchanged=unchanged,elapsed_seconds=time.monotonic()-started,payload=before_payload)
  if not unchanged:result["status"]="FAIL_SOURCE_DRIFT_RETAINED"
  save(GROUP/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","elapsed_seconds","native_executed","Torch_executed")}),flush=True)
if __name__=="__main__":main()
