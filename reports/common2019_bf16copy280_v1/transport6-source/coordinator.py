"""Publish exact BF16copy280 35 archive slices plus all65 metadata files, one shared-lock Git phase at a time."""
import contextlib,fcntl,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-publication-v1")
OUT=ROOT/"serial-http11-v1";REPO=Path("/home/qian-qi/heptatorch-1b03-run/repo");LOCK=Path("/data/heptatorch-1b03-publication-http11.lock")
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"));assert expected is None or hashlib.sha256(b).hexdigest()==expected,str(p);return b
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def pin(p):
 b=read(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unwrap(v):return v.get("structuredContent")or json.loads(next(x["text"]for x in v["content"]if x["type"]=="text"))
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o077);OUT.mkdir(exist_ok=False);(OUT/"coordinator.py").write_text(sys.argv[1]);payload_raw=sys.stdin.buffer.read();(OUT/"authority.json").write_bytes(payload_raw);payload=json.loads(payload_raw)
state=unwrap(payload["preparation_status"]);streams=unwrap(payload["preparation_streams"])
assert state["job_id"]==streams["job_id"]=="1a27bbff401-10ced-1ea07"and state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]
for ch in("stdout","stderr"):assert streams[ch]["offset"]==0 and streams[ch]["eof"]and streams[ch]["size"]==streams[ch]["next_offset"]==state["log_bytes"][ch]["stored"]
publisher=read(ROOT/"publisher.py","d80c9eed29d6b0ea63b507e74344fcae8faef5164846153cf5050e4bd1aa24ba")
process_raw=read(ROOT/"process.py","5ec0face333b9ca5659285d2e3c26875352f18355a6ffdcfd3c1b3b2e887025e")
spec=importlib.util.spec_from_file_location("bf16copy280_http11_publication_process",ROOT/"process.py");process=importlib.util.module_from_spec(spec);exec(compile(process_raw,str(ROOT/"process.py"),"exec"),process.__dict__)
ready_raw=read(ROOT/"preparation-report.json","9a426f1c1c834e958f852ca4850cb495d9ed3a140c26f8cc38fd1c1d692ff889");ready=json.loads(ready_raw)
assert ready["status"]=="PASS35_EXACT_PARTS_AND_ORIGINAL_METADATA_PREPARED"and(ready["part_count"],ready["metadata_files"],ready["all_files"],ready["phases"])==(35,65,100,36)
all_raw=read(ROOT/"all-files-manifest.json","7d37e545b4660759ebe5f76bc4adfae95e50fd34c0c2c8c03f896ca8d5bff836");allfiles=json.loads(all_raw);assert len(allfiles)==100 and len({x["path"]for x in allfiles})==100
phases=[];flat=[]
for i in range(36):
 p=ROOT/("phase-%02d.json"%i);raw=read(p);files=json.loads(raw)["files"]
 assert len(files)==(1 if i<35 else 65)
 if i<35:assert files[0]["path"].endswith("transport6/complete.tar.xz.part-%03d"%i)and files[0]["bytes"]<=6291456
 phases.append(dict(ordinal=i,path=p,raw=raw,files=files));flat.extend(files)
assert flat==allfiles
def all_inputs():
 for x in allfiles:
  b=read(x["source"],x["sha256"]);assert len(b)==x["bytes"]and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==x["git_blob_sha1"]
 assert read(ROOT/"all-files-manifest.json")==all_raw and read(ROOT/"preparation-report.json")==ready_raw
all_inputs()
report=dict(status="RUNNING",branch="codex/hia-bf16copy280-full-raw-20261215",initial_parent="b8fd2ad98508dd19607480ec4042317fccbc7948",initial_remote_expected_absent=True,phases=[],planned_phases=36,files=100,archive_parts=35,metadata_files=65,original_each_Git_timeout_seconds=1800,original_phase_timeout_seconds=3600,phase_timer_starts_after_shared_lock_acquired=True,archive_bytes=217764580,archive_sha256="e09d362417f5b28a751e7288bc21ccb6f6646eeaa4190204614eff611a856843",native_executed=False,Torch_executed=False,complete_numeric_and_Owner_scope_unchanged=True,remote_range_and_archive_members_readback_pending=True)
dump(OUT/"report.json",report);parent=report["initial_parent"];failure=None
fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
try:
 for item in phases:
  i=item["ordinal"];r=dict(ordinal=i,expected_parent=parent,expected_remote=None if i==0 else parent,manifest=dict(path=str(item["path"]),**pin(item["path"])),status="WAITING_FOR_SHARED_LOCK");report["phases"].append(r);dump(OUT/"report.json",report)
  fd=None;locked=False
  try:
   fd=os.open(LOCK,os.O_RDONLY|os.O_NOFOLLOW);a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==0 and stat.S_IMODE(a.st_mode)==0o600 and fields(a)==fields(LOCK.lstat())
   r["shared_lock"]=dict(path=str(LOCK),physical=fields(a),mode="LOCK_EX",acquired=False);waiting=time.monotonic();dump(OUT/"report.json",report)
   fcntl.flock(fd,fcntl.LOCK_EX);locked=True;held=time.monotonic();r["shared_lock"].update(acquired=True,wait_seconds=held-waiting,acquired_unix_ms=time.time_ns()//1000000)
   assert fields(a)==fields(os.fstat(fd))==fields(LOCK.lstat());r["status"]="RUNNING";dump(OUT/"report.json",report)
   phase=OUT/("phase-%02d-execution"%i);phase.mkdir();pub=ROOT/("published-phase-%02d-v1"%i);receipt=None
   argv=[sys.executable,"-I","-S","-B",str(ROOT/"publisher.py"),"--repository",str(REPO),"--manifest",str(item["path"]),"--output",str(pub),"--objects",str(ROOT/"objects"),"--parent",parent,"--branch",report["branch"],"--message","Publish exact BF16copy280 complete-raw phase %02d; preserve original280 gate and all4206 members"%i]
   if i==0:argv.append("--create-branch")
   try:
    with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):receipt=process.execute(argv,phase,3600,cwd=REPO,mirror_stderr=False)
   finally:
    if(phase/"runner.json").is_file():r["execution"]=json.loads(read(phase/"runner.json"));dump(OUT/"report.json",report)
   assert receipt==r["execution"]and receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt.get("timed_out")and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]and not receipt["terminated_process_groups"]
   for ch in("stdout","stderr"):
    b=read(phase/("runner."+ch));assert len(b)==receipt[ch+"_bytes"]and hashlib.sha256(b).hexdigest()==receipt[ch+"_sha256"]
   p=json.loads(read(pub/"report.json"));assert p["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and p["parent"]==parent and p["commit"]==p["remote_readback"]and p["files"]==item["files"]and p["shared_worktree_not_modified"]
   assert read(ROOT/"publisher.py")==publisher and read(ROOT/"process.py")==process_raw and read(item["path"])==item["raw"]
   r.update(status="PASS_EXACT_PHASE_PUSHED_AND_REF_READ_BACK",commit=p["commit"],tree=p["tree"],publisher_report=dict(path=str(pub/"report.json"),**pin(pub/"report.json")),files=len(p["files"]),bytes=sum(x["bytes"]for x in p["files"]))
   parent=p["commit"];report["last_completed_commit"]=parent
  finally:
   if fd is not None:
    if locked:r["shared_lock"]["held_seconds"]=time.monotonic()-held;fcntl.flock(fd,fcntl.LOCK_UN);r["shared_lock"]["released"]=True
    os.close(fd)
   dump(OUT/"report.json",report)
  print(json.dumps(dict(ordinal=i,status=r["status"],commit=parent),sort_keys=True),flush=True)
 assert len(report["phases"])==36 and all(r["status"]=="PASS_EXACT_PHASE_PUSHED_AND_REF_READ_BACK"and r["shared_lock"]["released"]for r in report["phases"])
 all_inputs();report.update(status="PASS_ALL_BF16COPY280_RAW_PARTS_AND_METADATA_PUBLISHED",commit=parent,all100_explicit_files_published=True)
except BaseException as e:failure=e;report.update(status="FAIL_RETAINED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:dump(OUT/"report.json",report)
print(json.dumps({k:report.get(k)for k in("status","commit","last_completed_commit","error")},sort_keys=True),flush=True)
raise SystemExit(0 if failure is None else 1)
