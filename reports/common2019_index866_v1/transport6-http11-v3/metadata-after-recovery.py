"""Publish original complete Index866 metadata after exact tail010 recovery."""
import ast,contextlib,fcntl,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-index866-publication-v1/serial-http11-v3")
OUT=ROOT/"metadata-after-recovery-v1";PUB=ROOT/"publish-metadata-after-recovery-v1";REPO=Path("/home/qian-qi/heptatorch-1b03-run/repo")
def read(p,sha=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"));assert sha is None or hashlib.sha256(b).hexdigest()==sha;return b
def dump(v):(OUT/"report.json").write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o077);OUT.mkdir(exist_ok=False);(OUT/"coordinator.py").write_text(sys.argv[1])
publisher=read(ROOT/"publisher.py","7ba08a37dbe44bf4ff5f5a5c837874031b829358bdce12c97068296ecd457346");manifest=read(ROOT.parent/"phase-19.json","69ba5805eb78a02cff34eeab52a1dd3f5067db8edd7ad9ca3b66b367ad128061")
process_raw=read(ROOT/"process.py","5ec0face333b9ca5659285d2e3c26875352f18355a6ffdcfd3c1b3b2e887025e");spec=importlib.util.spec_from_file_location("index866_http11_quiet_supervisor",ROOT/"process.py");process=importlib.util.module_from_spec(spec);exec(compile(process_raw,str(ROOT/"process.py"),"exec"),process.__dict__)
proof=json.loads(read(ROOT/"source-admission.json"));assert proof["status"]=="PASS_EXACT_NAMESPACE_ONLY_HTTP11_PUBLISHER_INVERSE"and proof["whole_upstream_inverse_exact"]and not proof["git_executed"]
report=dict(status="RUNNING",original_metadata_files=60,expected_parent="5a198ab69eb3ceccca39f90e76605828d4e51208",original_each_git_timeout_seconds=1800,original_publisher_phase_timeout_seconds=3600,phase_timer_starts_after_shared_lock_acquired=True,original_archive_and_numeric_scope_unchanged=True,native_executed=False,Torch_executed=False)
recovery_raw=read(ROOT/"tail10-exact-recovery-v1/report.json","7db9135110625ee16a435fd04c1f391b61e2d9b3f07a824158d5b86caa4415cf");recovery=json.loads(recovery_raw)
assert recovery["status"]=="PASS_EXACT_PREPARED_PHASE_RECOVERED"and recovery["commit"]==report["expected_parent"]and recovery["shared_lock"]["released"]
assert len(json.loads(manifest)["files"])==60
fd=None;locked=False
try:
 lock=Path("/data/heptatorch-1b03-publication-http11.lock");fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW);a=os.fstat(fd)
 fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
 assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==0 and stat.S_IMODE(a.st_mode)==0o600 and fields(a)==fields(lock.lstat())
 report["shared_lock"]=dict(path=str(lock),physical=fields(a),mode="LOCK_EX",acquired=False);dump(report);waiting=time.monotonic()
 fcntl.flock(fd,fcntl.LOCK_EX);locked=True;report["shared_lock"].update(acquired=True,wait_seconds=time.monotonic()-waiting,acquired_unix_ms=time.time_ns()//1000000);assert fields(a)==fields(os.fstat(fd))==fields(lock.lstat());dump(report)
 phase=OUT/"execution";phase.mkdir();receipt=None
 argv=[sys.executable,"-I","-S","-B",str(ROOT/"publisher.py"),"--repository",str(REPO),"--manifest",str(ROOT.parent/"phase-19.json"),"--output",str(PUB),"--objects",str(ROOT/"objects"),"--parent",report["expected_parent"],"--branch","codex/hia-index866-full-raw-20261215","--message","Publish all60 unchanged original Index866 metadata after exact tail recovery; retain all866 original raw evidence"]
 try:
  with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):receipt=process.execute(argv,phase,3600,cwd=REPO,mirror_stderr=False)
 finally:
  if(phase/"runner.json").is_file():report["execution"]=json.loads(read(phase/"runner.json"));dump(report)
 assert receipt==report["execution"]and receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt.get("timed_out")and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]and not receipt["terminated_process_groups"]
 for channel in("stdout","stderr"):
  b=read(phase/("runner."+channel));assert len(b)==receipt[channel+"_bytes"]and hashlib.sha256(b).hexdigest()==receipt[channel+"_sha256"]
 p=json.loads(read(PUB/"report.json"));assert p["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and p["parent"]==report["expected_parent"]and p["commit"]==p["remote_readback"]and p["files"]==json.loads(manifest)["files"]and p["shared_worktree_not_modified"]
 assert read(ROOT/"publisher.py")==publisher and read(ROOT.parent/"phase-19.json")==manifest and read(ROOT/"process.py")==process_raw
 report.update(status="PASS_EXACT_INDEX866_ALL60_METADATA_PUBLISHED_AND_REF_READ_BACK",commit=p["commit"],tree=p["tree"],publisher_report=dict(path=str(PUB/"report.json"),bytes=len(read(PUB/"report.json")),sha256=hashlib.sha256(read(PUB/"report.json")).hexdigest()),remote_blob_whole_http_range_readback_pending=True)
except BaseException as e:
 report.update(status="FAIL_RETAINED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc());raise
finally:
 if fd is not None:
  if locked:
   report["shared_lock"]["held_seconds"]=time.time_ns()//1000000/1000-report["shared_lock"]["acquired_unix_ms"]/1000;fcntl.flock(fd,fcntl.LOCK_UN);report["shared_lock"]["released"]=True
  os.close(fd)
 dump(report)
print(json.dumps({k:report.get(k)for k in("status","commit","tree","original_metadata_files")},sort_keys=True),flush=True)
