"""Continue only Index866 tail003..010 and unchanged original metadata under a shared per-phase upload lock."""
import ast,contextlib,fcntl,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-index866-publication-v1/serial-http11-v3")
PUBROOT=ROOT.parent;OUT=ROOT/"suffix03-10-and-metadata-v1";REPO=Path("/home/qian-qi/heptatorch-1b03-run/repo")
LOCK=Path("/data/heptatorch-1b03-publication-http11.lock")
def read(p,sha=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 assert sha is None or hashlib.sha256(b).hexdigest()==sha,str(p);return b
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def pin(p):
 b=read(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(p,name):
 b=read(p);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);exec(compile(b,str(p),"exec"),m.__dict__);return m
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o077);OUT.mkdir(exist_ok=False);(OUT/"coordinator.py").write_text(sys.argv[1]);(OUT/"authority.json").write_bytes(sys.stdin.buffer.read())
publisher=read(ROOT/"publisher.py","7ba08a37dbe44bf4ff5f5a5c837874031b829358bdce12c97068296ecd457346")
process_raw=read(ROOT/"process.py","5ec0face333b9ca5659285d2e3c26875352f18355a6ffdcfd3c1b3b2e887025e");process=load(ROOT/"process.py","index866_http11_suffix_supervisor")
plan_raw=read(PUBROOT/"transport6-tail-v3/plan.json","ed1400eb247038376138c389ba25987fdc4fccf2696741f3d2eded82dc872ecd");plan=json.loads(plan_raw)
assert plan["selected_bytes"]==230635760 and plan["sha256"]=="edeae772ba6092dbd7070e622757539ad3324d53612d233cd71a9f4a8092b219"and len(plan["selected_parts"])==24
first=json.loads(read(ROOT/"first-tail02-v1/report.json","b437b791b236b330ea44fd9c9799438bbf7415e8d37072804c1d89f7d3bab339"))
assert first["status"]=="PASS_EXACT_INDEX866_TAIL02_PUBLISHED_AND_REF_READ_BACK"and first["commit"]=="b90c018dfd2bea5127cb3fb54a12cabc6c360de2"and first["shared_lock"]["released"]
phases=[]
for ordinal in range(3,11):
 item=next(x for x in plan["selected_parts"]if x.get("tail_ordinal")==ordinal)
 expected={k:item[k]for k in("path","source","bytes","sha256","git_blob_sha1")}
 raw=read(PUBROOT/("transport6-tail-v3/phase-%02d.json"%ordinal));manifest=json.loads(raw)
 assert manifest["files"]==[expected]and len(raw)<2000
 dest=OUT/("phase-tail%02d.json"%ordinal);dest.write_bytes(raw);phases.append(dict(label="tail%02d"%ordinal,manifest=dest,raw=raw))
raw=read(PUBROOT/"phase-19.json","69ba5805eb78a02cff34eeab52a1dd3f5067db8edd7ad9ca3b66b367ad128061")
assert json.loads(raw)["files"]==plan["original_metadata_files"]and len(plan["original_metadata_files"])==60
dest=OUT/"phase-original-metadata.json";dest.write_bytes(raw);phases.append(dict(label="original-metadata",manifest=dest,raw=raw))
assert len(phases)==9
report=dict(status="RUNNING",initial_parent=first["commit"],branch="codex/hia-index866-full-raw-20261215",planned_phases=9,phases=[],original_each_git_timeout_seconds=1800,original_phase_timeout_seconds=3600,phase_timer_starts_after_shared_lock_acquired=True,native_executed=False,Torch_executed=False,original_archive_and_866_numerical_scope_unchanged=True,old_failed_transports_retained=True)
dump(OUT/"report.json",report);parent=first["commit"];failure=None
fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
try:
 for item in phases:
  label=item["label"];r=dict(label=label,expected_parent=parent,manifest=dict(path=str(item["manifest"]),**pin(item["manifest"])),status="WAITING_FOR_SHARED_LOCK");report["phases"].append(r);dump(OUT/"report.json",report)
  fd=None;locked=False
  try:
   fd=os.open(LOCK,os.O_RDONLY|os.O_NOFOLLOW);a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==0 and stat.S_IMODE(a.st_mode)==0o600 and fields(a)==fields(LOCK.lstat())
   r["shared_lock"]=dict(path=str(LOCK),mode="LOCK_EX",physical=fields(a),acquired=False);waiting=time.monotonic();dump(OUT/"report.json",report)
   fcntl.flock(fd,fcntl.LOCK_EX);locked=True;held=time.monotonic();r["shared_lock"].update(acquired=True,wait_seconds=held-waiting,acquired_unix_ms=time.time_ns()//1000000)
   assert fields(a)==fields(os.fstat(fd))==fields(LOCK.lstat())
   r["status"]="RUNNING";dump(OUT/"report.json",report)
   phase=OUT/(label+"-execution");phase.mkdir();pub=ROOT/("publish-"+label+"-suffix-v1");receipt=None
   argv=[sys.executable,"-I","-S","-B",str(ROOT/"publisher.py"),"--repository",str(REPO),"--manifest",str(item["manifest"]),"--output",str(pub),"--objects",str(ROOT/"objects"),"--parent",parent,"--branch",report["branch"],"--message","Publish exact Index866 "+label+"; preserve complete original archive and failed transports"]
   try:
    with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):receipt=process.execute(argv,phase,3600,cwd=REPO,mirror_stderr=False)
   finally:
    if(phase/"runner.json").is_file():r["execution"]=json.loads(read(phase/"runner.json"));dump(OUT/"report.json",report)
   assert receipt==r["execution"]and receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt.get("timed_out")and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]and not receipt["terminated_process_groups"]
   for channel in("stdout","stderr"):
    b=read(phase/("runner."+channel));assert len(b)==receipt[channel+"_bytes"]and hashlib.sha256(b).hexdigest()==receipt[channel+"_sha256"]
   p=json.loads(read(pub/"report.json"));assert p["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and p["parent"]==parent and p["commit"]==p["remote_readback"]and p["files"]==json.loads(item["raw"])["files"]and p["shared_worktree_not_modified"]
   assert read(ROOT/"publisher.py")==publisher and read(ROOT/"process.py")==process_raw and read(item["manifest"])==item["raw"]and read(PUBROOT/"transport6-tail-v3/plan.json")==plan_raw
   r.update(status="PASS_EXACT_PHASE_PUSHED_AND_REF_READ_BACK",commit=p["commit"],tree=p["tree"],publisher_report=dict(path=str(pub/"report.json"),**pin(pub/"report.json")),files=len(p["files"]),bytes=sum(x["bytes"]for x in p["files"]))
   parent=p["commit"];report["last_completed_commit"]=parent
  finally:
   if fd is not None:
    if locked:r["shared_lock"]["held_seconds"]=time.monotonic()-held;fcntl.flock(fd,fcntl.LOCK_UN);r["shared_lock"]["released"]=True
    os.close(fd)
   dump(OUT/"report.json",report)
  print(json.dumps(dict(label=label,status=r["status"],commit=parent),sort_keys=True),flush=True)
 assert all(r["status"]=="PASS_EXACT_PHASE_PUSHED_AND_REF_READ_BACK"and r["shared_lock"]["released"]for r in report["phases"])and len(report["phases"])==9
 report.update(status="PASS_ALL_INDEX866_REMAINING_TAIL_AND_ORIGINAL_METADATA_PUBLISHED",commit=parent,all24archive_parts_present_by_exact_parent_chain=True,all60original_metadata_files_published=True,whole_remote_range_and_archive_member_readback_pending=True)
except BaseException as e:
 failure=e;report.update(status="FAIL_RETAINED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:dump(OUT/"report.json",report)
print(json.dumps({k:report.get(k)for k in("status","commit","last_completed_commit","error")},sort_keys=True),flush=True)
raise SystemExit(0 if failure is None else 1)
