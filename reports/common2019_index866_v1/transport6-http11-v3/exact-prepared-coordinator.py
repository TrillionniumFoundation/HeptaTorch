"""Run one exact prepared-commit reconciliation under the existing shared phase lock."""
import ast,contextlib,fcntl,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
payload=json.loads(sys.stdin.buffer.read());cfg=payload["configuration"];OUT=Path(cfg["coordinator_output"]);os.umask(0o077);OUT.mkdir(exist_ok=False)
(OUT/"coordinator.py").write_text(sys.argv[1]);(OUT/"payload.json").write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n")
source=payload["source"];raw=source.encode();assert len(raw)==7509 and hashlib.sha256(raw).hexdigest()=="0d90866c13ae0e44bb68dafbcef0daba87c9fa134afb776093454ff78e17ff99"
ast.parse(source);compile(source,"reconcile.py","exec");(OUT/"reconcile.py").write_bytes(raw)
(OUT/"configuration.json").write_text(json.dumps(cfg,sort_keys=True,indent=2)+"\n")
process_path=Path("/home/qian-qi/heptatorch-1b03-index866-publication-v1/serial-http11-v3/process.py");pr=process_path.read_bytes();assert hashlib.sha256(pr).hexdigest()=="5ec0face333b9ca5659285d2e3c26875352f18355a6ffdcfd3c1b3b2e887025e"
spec=importlib.util.spec_from_file_location("exact_prepared_quiet_supervisor",process_path);process=importlib.util.module_from_spec(spec);exec(compile(pr,str(process_path),"exec"),process.__dict__)
LOCK=Path("/data/heptatorch-1b03-publication-http11.lock");fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
report=dict(status="WAITING_FOR_SHARED_LOCK",commit=cfg["commit"],parent=cfg["parent"],branch=cfg["branch"],old_failed_execution_retained=True,original_phase_timeout_seconds=3600,original_git_timeout_seconds=1800,phase_timer_starts_after_lock_acquired=True,native_executed=False,Torch_executed=False)
def dump():(OUT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
fd=None;locked=False;failure=None
try:
 fd=os.open(LOCK,os.O_RDONLY|os.O_NOFOLLOW);a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==0 and stat.S_IMODE(a.st_mode)==0o600 and fields(a)==fields(LOCK.lstat())
 report["shared_lock"]=dict(path=str(LOCK),physical=fields(a),acquired=False,mode="LOCK_EX");dump();waiting=time.monotonic();fcntl.flock(fd,fcntl.LOCK_EX);locked=True;held=time.monotonic()
 assert fields(a)==fields(os.fstat(fd))==fields(LOCK.lstat())
 report["shared_lock"].update(acquired=True,wait_seconds=held-waiting,acquired_unix_ms=time.time_ns()//1000000);report["status"]="RUNNING";dump()
 phase=OUT/"execution";phase.mkdir();argv=[sys.executable,"-I","-S","-B",str(OUT/"reconcile.py"),str(OUT/"configuration.json")]
 receipt=None
 try:
  with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):receipt=process.execute(argv,phase,3600,cwd=Path("/home/qian-qi/heptatorch-1b03-run/repo"),mirror_stderr=False)
 finally:
  if(phase/"runner.json").is_file():report["execution"]=json.loads((phase/"runner.json").read_bytes());dump()
 assert receipt==report["execution"]and receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt.get("timed_out")and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]and not receipt["terminated_process_groups"]
 for channel in("stdout","stderr"):
  b=(phase/("runner."+channel)).read_bytes();assert len(b)==receipt[channel+"_bytes"]and hashlib.sha256(b).hexdigest()==receipt[channel+"_sha256"]
 rr=(Path(cfg["output"])/"report.json").read_bytes();r=json.loads(rr);assert r["status"]=="PASS_EXACT_PREPARED_COMMIT_RECOVERED_AND_REMOTE_REF_READ_BACK"and r["commit"]==cfg["commit"]==r["remote_after"]and r["shared_checkout_and_index_unchanged"]and r["all_original_failure_files_unchanged"]
 assert process_path.read_bytes()==pr and(OUT/"reconcile.py").read_bytes()==raw
 report.update(status="PASS_EXACT_PREPARED_PHASE_RECOVERED",child_report=dict(path=str(Path(cfg["output"])/"report.json"),bytes=len(rr),sha256=hashlib.sha256(rr).hexdigest()),remote_whole_blob_readback_pending=True)
except BaseException as e:
 failure=e;report.update(status="FAIL_RETAINED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:
 if fd is not None:
  if locked:report["shared_lock"]["held_seconds"]=time.monotonic()-held;fcntl.flock(fd,fcntl.LOCK_UN);report["shared_lock"]["released"]=True
  os.close(fd)
 dump()
print(json.dumps({k:report.get(k)for k in("status","commit","error")},sort_keys=True),flush=True)
raise SystemExit(0 if failure is None else 1)
