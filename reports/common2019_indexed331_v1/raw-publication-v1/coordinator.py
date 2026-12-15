import sys,os,json,hashlib,importlib.util,concurrent.futures,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-indexed331-publication-v1")
OUT=ROOT/"concurrent-v1";REPO=Path("/home/qian-qi/heptatorch-1b03-run/repo")
PARENT="94bb99fed95a66c7e0158a0d2f06f55e461626ed"
raw=sys.stdin.buffer.read();payload=json.loads(raw);os.umask(0o077);OUT.mkdir(exist_ok=False)
(OUT/"input.json").write_bytes(raw);(OUT/"controller.py").write_text(sys.argv[1])
def save(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def fact(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for name,value in payload["files"].items():
 p=OUT/name;assert p.parent==OUT;p.open("x").write(value)
orig=(OUT/"original-process.py").read_text();current=(OUT/"process.py").read_text();der=json.loads((OUT/"process-derivation.json").read_bytes())
assert hashlib.sha256(orig.encode()).hexdigest()==der["source_sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
assert len(der["edits"])==1
e=der["edits"][0];assert orig.count(e["before"])==1 and current.count(e["after"])==1 and current.replace(e["after"],e["before"])==orig
compile(current,str(OUT/"process.py"),"exec");compile((ROOT/"publisher.py").read_bytes(),str(ROOT/"publisher.py"),"exec")
assert fact(ROOT/"publisher.py")["sha256"]==json.loads((ROOT/"source-validation.json").read_bytes())["publisher_sha256"]
prep=json.loads((ROOT/"manifest-preparation.json").read_bytes())
assert prep["status"]=="PASS_SAME_ARCHIVE_6MIB_TRANSPORT_AND_COMPLETE_MANIFESTS"
assert prep["total_explicit_files"]==123 and prep["total_explicit_bytes"]==433314433
assert len(prep["phases"])==70 and prep["archive_sha256"]=="8a5c95ce5d181bcfd8b152247df30847cb1f36e87126c0a4cea0ae09053991b6"
for i,p in enumerate(prep["phases"]):assert p["phase"]==i and Path(p["manifest"])==ROOT/("phase-%02d.json"%i)
spec=importlib.util.spec_from_file_location("publication_process",OUT/"process.py");supervisor=importlib.util.module_from_spec(spec);spec.loader.exec_module(supervisor)
save(OUT/"source-validation.json",dict(status="PASS_SOURCE_INVERSE_AND_EXPLICIT_PLAN",publisher=fact(ROOT/"publisher.py"),supervisor=fact(OUT/"process.py"),plan=fact(ROOT/"manifest-preparation.json"),original_numeric_reference_supervisor_unchanged=True,workers=4))
def worker(w):
 branch="codex/hia-indexed331-full-raw-20261215-shard-%02d"%w;parent=PARENT;completed=[]
 result=dict(worker=w,branch=branch,status="RUNNING",completed=completed)
 try:
  for j,p in enumerate(prep["phases"][w::4]):
   number=p["phase"];phase=OUT/("phase-%02d"%number);phase.mkdir(exist_ok=False)
   argv=["/usr/bin/python3.12","-I","-S","-B",str(ROOT/"publisher.py"),"--repository",str(REPO),"--manifest",p["manifest"],"--output",str(phase/"git"),"--objects",str(OUT/"objects"),"--parent",parent,"--branch",branch,"--message","Publish indexed331 complete raw evidence phase %02d/70"%number]
   if j==0:argv.append("--create-branch")
   save(phase/"request.json",dict(argv=argv,transport_budget_seconds=3600,parent=parent,expected_files=p["files"],expected_bytes=p["bytes"]))
   receipt=supervisor.execute(argv,phase,3600,cwd=str(REPO))
   assert receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt.get("timed_out")and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]
   report=json.loads((phase/"git/report.json").read_bytes())
   assert report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
   assert report["parent"]==parent and report["branch"]==branch and report["remote_readback"]==report["commit"]
   assert len(report["staged"])==p["files"]and sum(x["bytes"]for x in report["staged"])==p["bytes"]
   parent=report["commit"];completed.append(dict(phase=number,commit=parent,report=str(phase/"git/report.json"),report_identity=fact(phase/"git/report.json"),supervision=fact(phase/"runner.json")))
   save(phase/"complete.json",completed[-1]);print(json.dumps(dict(phase=number,worker=w,commit=parent,status="PUSHED_EXACT_PHASE"),sort_keys=True),flush=True)
  result.update(status="PASS_ALL_ASSIGNED_PHASES",head=parent)
 except BaseException as error:
  result.update(status="FAIL_RETAIN_ALL_COMPLETED_AND_FAILED_PHASES",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),last_confirmed_head=parent)
 finally:save(OUT/("worker-%02d.json"%w),result)
 return result
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:results=list(pool.map(worker,range(4)))
complete=all(x["status"]=="PASS_ALL_ASSIGNED_PHASES"for x in results);allstaged=[];phases=[]
for w in results:
 for p in w["completed"]:
  r=json.loads(Path(p["report"]).read_bytes());allstaged.extend(r["staged"]);phases.append(p["phase"])
assert len({x["path"]for x in allstaged})==len(allstaged)
save(OUT/"complete-staged.json",sorted(allstaged,key=lambda x:x["path"]))
if complete:assert sorted(phases)==list(range(70))and len(allstaged)==123 and sum(x["bytes"]for x in allstaged)==433314433
report=dict(status="PASS_ALL_FOUR_SHARDS_PUBLISHED"if complete else"FAIL_PARTIAL_PUBLICATION_RETAINED",workers=results,completed_phases=len(phases),files=len(allstaged),bytes=sum(x["bytes"]for x in allstaged),staged=fact(OUT/"complete-staged.json"),application_qualification_claimed=False,final_union_complete=False,whole_remote_blob_readback_complete=False,main_modified=False)
save(OUT/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
sys.exit(0 if complete else 1)
