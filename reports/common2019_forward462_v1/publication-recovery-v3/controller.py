import contextlib,hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-forward462-publication-v1");OUT=BASE/"serial-http11-v3"
OUT.mkdir(exist_ok=False);os.umask(0o077)
(OUT/"controller.py").write_text(sys.argv[1]);raw=sys.stdin.buffer.read();(OUT/"prior-authority.json").write_bytes(raw)
authority=json.loads(raw)
for key,expected in (("original",1),("recovery",0)):
 s=json.loads(authority[key]);assert s["exit_code"]==expected and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
def sha(b):return hashlib.sha256(b).hexdigest()
def fact(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=sha(b))
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
prior_raw=(BASE/"concurrent-v1/report.json").read_bytes();assert sha(prior_raw)=="0425f24e067afe6fa2cecc8742694bb9676e17931d48042f401d6fdf0af8e3c8"
prior=json.loads(prior_raw);done={};staged=[]
for worker in prior["workers"]:
 for item in worker["completed"]:
  p=Path(item["report"]);assert fact(p)==item["report_identity"]
  q=json.loads(p.read_bytes());assert q["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and q["commit"]==item["commit"]==q["remote_readback"]
  done[item["phase"]]=item;staged.extend(q["staged"])
assert len(done)==26
recovery=BASE/"serial-http11-v2/git/report.json"
assert fact(recovery)["sha256"]=="c1a1d52b1263e7cfacd4704a16987c399984a401e38cedc781ef68f9a3d61245"
q=json.loads(recovery.read_bytes());assert q["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and q["commit"]==q["remote_readback"]=="2985916a8041b3ab6d0a17ef7cb1bf5701dad5f2"
done[3]=dict(phase=3,commit=q["commit"],report=str(recovery));staged.extend(q["staged"]);parent=q["commit"];branch=q["branch"]
plan_raw=(BASE/"manifest-preparation.json").read_bytes();assert sha(plan_raw)=="967151563fea0a33fa267a34e4d06e4099880052a4c540afcef474853323bd26"
plan=json.loads(plan_raw);todo=[x for x in plan["phases"]if x["phase"]not in done]
assert [x["phase"]for x in todo]==[7,11,15,19,23,27,31,34,35,36]
publisher=BASE/"serial-http11-v2/publisher.py";assert fact(publisher)["sha256"]=="70be276aab27720a596fe16b978da086b9be85d2d196376b1a24be4053f0c574"
sup=BASE/"concurrent-v1/process.py";assert fact(sup)["sha256"]=="5ec0face333b9ca5659285d2e3c26875352f18355a6ffdcfd3c1b3b2e887025e"
spec=importlib.util.spec_from_file_location("forward_suffix_original_supervisor",sup);process=importlib.util.module_from_spec(spec);exec(compile(sup.read_bytes(),str(sup),"exec"),process.__dict__)
save(OUT/"plan.json",dict(previous_completed_phases=sorted(done),remaining=todo,all_previous_failures_retained=True,publisher=fact(publisher),supervisor=fact(sup),workers=1))
report=dict(status="RUNNING",completed=[],staged=staged,main_modified=False,whole_remote_blob_readback_complete=False,full_pytorch_rewrite_complete=False)
try:
 for item in todo:
  number=item["phase"];d=OUT/("phase-%02d"%number);d.mkdir()
  argv=[sys.executable,"-I","-S","-B",str(publisher),"--repository","/home/qian-qi/heptatorch-1b03-run/repo",
   "--manifest",item["manifest"],"--output",str(d/"git"),"--objects",str(BASE/"serial-http11-v2/objects"),
   "--parent",parent,"--branch",branch,"--message","Publish remaining original forward462 raw phase %02d with serial HTTP1.1"%number]
  save(d/"request.json",dict(argv=argv,transport_budget_seconds=3600,parent=parent))
  with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
   receipt=process.execute(argv,d,3600,cwd="/home/qian-qi/heptatorch-1b03-run/repo",mirror_stderr=False)
  for channel in("stdout","stderr"):
   b=(d/("runner."+channel)).read_bytes();assert len(b)==receipt[channel+"_bytes"]and sha(b)==receipt[channel+"_sha256"]
  assert receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt.get("timed_out")and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]
  r=json.loads((d/"git/report.json").read_bytes())
  assert r["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and r["parent"]==parent and r["branch"]==branch and r["remote_readback"]==r["commit"]
  assert len(r["staged"])==item["files"]and sum(x["bytes"]for x in r["staged"])==item["bytes"]
  parent=r["commit"];staged.extend(r["staged"]);done[number]=dict(phase=number,commit=parent,report=str(d/"git/report.json"),report_identity=fact(d/"git/report.json"))
  report["completed"].append(done[number]);report["head"]=parent;save(OUT/"report.json",report)
  print(json.dumps(dict(phase=number,status="PUSHED_EXACT_REMAINING_PHASE",commit=parent)),flush=True)
 expected=[]
 for item in plan["phases"]:expected.extend(json.loads(Path(item["manifest"]).read_bytes())["files"])
 assert sorted(done)==list(range(37))and len(staged)==len({x["path"]for x in staged})==83
 assert sum(x["bytes"]for x in staged)==plan["total_explicit_bytes"]==226419384
 got={x["path"]:x for x in staged}
 for item in expected:
  actual=got[item["path"]];assert all(actual[k]==item[k]for k in("path","source","bytes","sha256"))
  assert fact(Path(item["source"]))=={k:item[k]for k in("bytes","sha256")}
 assert (BASE/"concurrent-v1/report.json").read_bytes()==prior_raw and (BASE/"manifest-preparation.json").read_bytes()==plan_raw
 assert fact(publisher)["sha256"]=="70be276aab27720a596fe16b978da086b9be85d2d196376b1a24be4053f0c574"
 save(OUT/"complete-staged.json",sorted(staged,key=lambda x:x["path"]))
 report.update(status="PASS_ALL_ORIGINAL37_PHASES_PUBLISHED",all_completed_phases=sorted(done),complete_staged=fact(OUT/"complete-staged.json"),files=83,bytes=226419384)
except BaseException as ex:
 report.update(status="FAIL_PARTIAL_SUFFIX_RETAINED",error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc());raise
finally:save(OUT/"report.json",report)
print(json.dumps({k:report[k]for k in("status","head","files","bytes")}),flush=True)
