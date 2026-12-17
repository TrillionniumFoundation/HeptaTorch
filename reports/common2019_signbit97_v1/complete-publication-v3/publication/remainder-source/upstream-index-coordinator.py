import hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-index866-publication-v1")
REPO=Path("/home/qian-qi/heptatorch-1b03-run/repo")
OUT=ROOT/"coordinator-v1";BRANCH="codex/hia-index866-full-raw-20261215"
def need(v,m):
 if not v:raise AssertionError(m)
def raw(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary explicit file")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete file");return b
def ident(p):
 b=raw(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"explicit isolated coordinator")
os.umask(0o077);OUT.mkdir(exist_ok=False);(OUT/"producer.py").write_bytes(raw(Path(__file__)))
plan=json.loads(raw(ROOT/"manifest-preparation.json"));source=json.loads(raw(ROOT/"source-validation.json"))
need(plan["status"]=="PASS_SAME_ARCHIVE_12MIB_TRANSPORT_AND_COMPLETE_MANIFESTS"and len(plan["phases"])==20,"all19 full archive parts and metadata")
need(source["status"]=="PASS_COMPLETE_PUBLISHER_NAMESPACE_INVERSE_AND_AST"and ident(ROOT/"publisher.py")["sha256"]==source["publisher_sha256"],"frozen namespace-only publisher")
parent="1f371721449beac8e93a0981d14606761917ce21";rows=[]
report=dict(schema="heptatorch.index866.exact-sequential-publication.v1",status="RUNNING",source=ident(OUT/"producer.py"),publisher=ident(ROOT/"publisher.py"),plan=ident(ROOT/"manifest-preparation.json"),branch=BRANCH,initial_parent=parent,phases=rows,automatic_retry=False,native_executed=False,application_qualification_claimed=False)
try:
 for i,item in enumerate(plan["phases"]):
  need(item["phase"]==i and item["manifest"]==str(ROOT/("phase-%02d.json"%i)),"complete ordered phase")
  manifest=Path(item["manifest"]);m=json.loads(raw(manifest));need(len(m["files"])==item["files"]and sum(x["bytes"]for x in m["files"])==item["bytes"],"exact complete phase manifest")
  out=ROOT/("run-phase%02d"%i);need(not out.exists(),"unique publication output; no overwriting or relaunching previous phase")
  argv=["/usr/bin/python3.12","-I","-S","-B",str(ROOT/"publisher.py"),"--repository",str(REPO),"--manifest",str(manifest),"--output",str(out),"--objects",str(ROOT/"objects"),"--parent",parent,"--branch",BRANCH,"--message","Publish Index866 complete original evidence phase %02d of20"%i]
  if i==0:argv.append("--create-branch")
  cp=OUT/("phase-%02d"%i);cp.mkdir();save(cp/"request.json",dict(argv=argv,cwd=str(REPO),manifest=ident(manifest),expected_parent=parent,timeout_seconds=3300,automatic_retry=False))
  started=time.monotonic();timed_out=False
  with (cp/"stdout").open("xb")as stdout,(cp/"stderr").open("xb")as stderr:
   child=subprocess.Popen(argv,cwd=REPO,stdout=stdout,stderr=stderr,start_new_session=True)
   save(cp/"started.json",dict(pid=child.pid,argv=argv,request=ident(cp/"request.json"),started_wall_time_ns=time.time_ns()))
   try:code=child.wait(timeout=3300)
   except subprocess.TimeoutExpired:
    timed_out=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
  process=dict(argv=argv,pid=child.pid,exit_code=code,timed_out=timed_out,elapsed_seconds=time.monotonic()-started,stdout=ident(cp/"stdout"),stderr=ident(cp/"stderr"),complete_regular_file_streams=True)
  save(cp/"process.json",process)
  row=dict(phase=i,parent=parent,process=process,process_receipt=ident(cp/"process.json"),publisher_output=str(out));rows.append(row)
  if (out/"report.json").exists():row["report"]=ident(out/"report.json")
  need(code==0 and not timed_out,"actual publisher failed; preserve complete prepared commit and streams, stop without retry")
  p=json.loads(raw(out/"report.json"))
  need(p["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and p["parent"]==parent and p["commit"]==p["remote_readback"],"actual exact original publisher pass and remote readback")
  need(p["checkout_head_before"]==p["checkout_head_after"]=="9417890f015a84467737e4565abf0b009487eeeb"and p["real_index_before"]==p["real_index_after"]and p["real_index_before"]["sha256"]=="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128","shared checkout and index unchanged")
  need(p["files"]==m["files"]and len(p["staged"])==item["files"],"complete staged population")
  row.update(commit=p["commit"],tree=p["tree"],files=item["files"],bytes=item["bytes"],status="PASS_EXACT_PHASE_AND_REMOTE_READBACK")
  save(cp/"complete.json",row);parent=p["commit"]
  print(json.dumps(dict(phase=i,status=row["status"],commit=parent,files=item["files"],bytes=item["bytes"]),sort_keys=True),flush=True)
 report.update(status="PASS_COMPLETE_SEQUENTIAL_INDEX866_PUBLICATION",remote_head=parent,phase_count=20,files=plan["total_explicit_files"],bytes=plan["total_explicit_bytes"])
except BaseException as e:
 report.update(status="FAIL_OR_INDETERMINATE_SEQUENTIAL_PUBLICATION",error_type=type(e).__name__,error=str(e),last_completed_parent=parent);raise
finally:save(OUT/"report.json",report)
print(json.dumps({k:report[k]for k in("status","remote_head","phase_count","files","bytes")},sort_keys=True),flush=True)
