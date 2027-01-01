#!/usr/bin/env python3
"""Independent whole input audit, real local sparse Git checkout, unchanged preflight; no HIA."""
import ast,hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent;REPO=ROOT/"repository"
P="tools/current_runtime/currentaf72_native22_once_v1/"
MAIN="1eef280da49ba3ab4a0a61b7f621fe012b60f85f"
LEDGERS={"REVIEWED80_INSTALL_LEDGER.json":"3e4c73f715150b46779dd2f3a4673c441e1e374a","SOURCE54_LEDGER.json":"3705560b237df67e29b9020cb94421a8c7cc14b2","PRECISION53_LEDGER.json":"d60bd4f7f8c4fc3dea9e5edcf4aa3bf68f0f4e32"}
SEEN={}
def need(x,m):
 if not x:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(p):
 s=p.lstat();return{k:getattr(s,"st_"+k)for k in("dev","ino","mode","nlink","uid","gid","size","mtime_ns","ctime_ns")}
def read(p,w=None):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symbolic link")
 a=physical(p);need(stat.S_ISREG(a["mode"])and a["nlink"]==1,"regular single-link file")
 with p.open("rb")as f:b=f.read();need(f.read()==b"","actual EOF")
 need(a==physical(p)and len(b)==a["size"],"complete stable metadata")
 h=pin(b)
 if w:
  for k in("bytes","sha256","git_blob_sha"):
   if k in w:need(h[k]==w[k],"whole "+k+" "+str(p))
 row={"path":str(p),"content":h,"physical":a,"EOF":True};key=str(p)
 need(key not in SEEN or SEEN[key]==row,"same repeated input");SEEN[key]=row;return b
def save(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete saved proof");return pin(b)
def obj(b):
 def pairs(x):
  d={}
  for k,v in x:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(AssertionError(x)))
def git(*args,input=None):
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_AUTHOR_NAME":"HeptaTorch local audit","GIT_AUTHOR_EMAIL":"audit@example.invalid","GIT_COMMITTER_NAME":"HeptaTorch local audit","GIT_COMMITTER_EMAIL":"audit@example.invalid","GIT_AUTHOR_DATE":"2000-01-01T00:00:00+0000","GIT_COMMITTER_DATE":"2000-01-01T00:00:00+0000"}
 p=subprocess.run(["/usr/bin/git","--no-replace-objects","-C",str(REPO),*args],input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=10)
 need(p.returncode==0 and not p.stderr,"actual local Git terminal "+str(args));return p.stdout
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("whole15-second static boundary")));signal.alarm(15)
 start=time.monotonic();cpu=time.process_time();report={"status":"FAIL","schema":"heptatorch.af72.independent-whole68-30-installation-check.v1","remote_ref_mutation":False,"HIA_native_executed":False,"source_model_executed":False,"Torch_executed":False,"hard_cgroup_qualification":False}
 try:
  L={n:obj(read(ROOT/n,{"git_blob_sha":sha}))for n,sha in LEDGERS.items()}
  own=L["REVIEWED80_INSTALL_LEDGER.json"];source=L["SOURCE54_LEDGER.json"];precision=L["PRECISION53_LEDGER.json"]
  need(own["file_count"]==len(own["files"])==80,"whole80")
  need(source["file_count"]==len(source["files"])==54,"whole source54")
  need(precision["total_files"]==len(precision["files"])==53,"whole precision53")
  own_by={r["path"]:r for r in own["files"]};need(len(own_by)==80,"unique80")
  for path,w in own_by.items():read(REPO/path,w)
  B=obj(read(REPO/P/"BUNDLE_INPUTS.json"));S=obj(read(REPO/P/"CHAIN_INPUTS.json"))
  bmap={r["path"]:r for r in B["files"]};smap={r["path"]:r for r in S["inputs"]}
  need(len(B["files"])==len(bmap)==68 and len(S["inputs"])==len(smap)==30,"complete68/30")
  for path,w in bmap.items():read(REPO/path,w)
  for path,w in smap.items():need(path in bmap and all(bmap[path].get(k)==w.get(k)for k in("bytes","sha256","git_blob_sha")),"whole30 subset")
  external={r["path"]:r for r in own["required_same_commit_external_inputs"]}
  need(len(external)==31 and set(external)==set(bmap)-set(own_by),"exact31 external")
  for path,w in external.items():need(w==bmap[path],"complete external literal")
  c9a_map={r["install_target"]:r for r in source["files"]}
  c9a=[r for r in external.values()if "/current4483_exact_c9a_optimized_v1/"in r["path"]]
  need(len(c9a)==8,"exact c9a entry plus7 inputs");matches=[]
  for r in c9a:
   peer=c9a_map[r["path"]];need(all(peer[k]==r[k]for k in("bytes","sha256","git_blob_sha")),"source54 exact target")
   matches.append({"path":r["path"],"peer_target":peer["install_target"],"peer_ledger":LEDGERS["SOURCE54_LEDGER.json"],**pin(read(REPO/r["path"]))})
  pm={r["target"]:r for r in precision["files"]};selected=[r for r in bmap.values()if "/dependencies/af72-v5/"in r["path"]]
  need(len(selected)==7,"exact af72 entry plus6 inputs")
  for r in selected:
   relative=r["path"].split("/dependencies/af72-v5/",1)[1];target=precision["target_prefix"].rstrip("/")+"/"+relative;peer=pm[target]
   need(all(peer[k]==r[k]for k in("bytes","sha256","git_blob_sha")),"precision53 exact alias")
   matches.append({"path":r["path"],"peer_target":target,"peer_ledger":LEDGERS["PRECISION53_LEDGER.json"],**pin(read(REPO/r["path"]))})
  original=obj(read(ROOT/"FIXED_CP178_SOURCE23.json"));need(len(original)==23,"remaining23 main inputs")
  need({r["path"]for r in original}==set(external)-{r["path"]for r in c9a},"exact complementary23")
  for r in original:
   need(r["requested_fixed_commit"]==MAIN and r["complete_tool_content_read"]is True,"actual fixed retrieval commit")
   need(pin(read(REPO/r["path"]))["git_blob_sha"]==r["git_blob_sha"],"whole original commit path/body")
  workflow=obj(read(REPO/own["workflow"]["path"],own["workflow"]))
  need(workflow["concurrency"]=={"group":"heptatorch-af72-original65-native22-once-v1","cancel-in-progress":False},"dedicated concurrency")
  need(workflow["on"]=={"push":{"branches":["main"],"paths":[P+"TRIGGER.json"]}},"one exact trigger")
  trigger=obj(read(REPO/P/"TRIGGER.json",own["canonical_trigger"]))
  for role,name in(("bundle","BUNDLE_INPUTS.json"),("chain_inputs","CHAIN_INPUTS.json")):
   h=pin(read(REPO/P/name));need(all(trigger[role][k]==h[k]for k in h),"whole trigger "+role)
  h=pin(read(REPO/own["workflow"]["path"]));need(all(trigger["workflow"][k]==h[k]for k in h),"whole workflow trigger")
  need(S["source_successor_evidence"]["upstream_c9a_local_terminal"]=="UNKNOWN"and not S["source_successor_evidence"]["aggregate_CI_qualification_inherited"],"unknown not promoted")
  for phase,var in((S["phases"][1],"FIXED"),(S["phases"][2],"FROZEN")):
   tree=ast.parse(read(REPO/phase["entry"]));values=[ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==var for t in n.targets)]
   need(len(values)==1,"one fixed declaration")
   for name,w in values[0].items():
    w=w if type(w)is dict else{"bytes":w[0],"sha256":w[1]};target=phase["frozen"]+"/"+name
    need(target in smap,"each actual declared frozen input is in30");read(REPO/target,w)
  git("init","-q");git("add","--all");tree=git("write-tree").decode().strip()
  commit=git("commit-tree",tree,"-m","Independent exact68/30 checkout audit only").decode().strip()
  need(git("for-each-ref")==b"","no local branch/tag reference")
  patterns=next(x for x in workflow["jobs"]["cold-build"]["steps"]if x.get("uses","").startswith("actions/checkout@"))["with"]["sparse-checkout"]
  (REPO/".git/info/sparse-checkout").write_text(patterns)
  git("config","core.sparseCheckout","true");git("config","core.sparseCheckoutCone","false");git("read-tree","-mu",commit)
  state={x[2:]:x[:1]for x in git("ls-files","-t").decode().splitlines()}
  need(all(state[path]=="H"for path in bmap)and state[own["workflow"]["path"]]=="H","real non-cone checkout retains all inputs")
  before=resource.getrusage(resource.RUSAGE_CHILDREN);t=time.monotonic();manifest=pin(read(REPO/P/"BUNDLE_INPUTS.json"))
  argv=[sys.executable,"-I","-S","-B",str(REPO/P/"VERIFY_CHECKOUT.py"),"--repo",str(REPO),"--head",commit,"--output",str(ROOT/"actual-preflight"),"--manifest-bytes",str(manifest["bytes"]),"--manifest-sha256",manifest["sha256"]]
  save(ROOT/"CHECKOUT_REQUEST.json",enc({"argv":argv,"HIA_executed":False,"original_entry":pin(read(REPO/P/"VERIFY_CHECKOUT.py"))}))
  child=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd="/",start_new_session=True)
  try:out,err=child.communicate(timeout=min(15,max(.001,start+15-time.monotonic())))
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);out,err=child.communicate();raise
  save(ROOT/"CHECKOUT.stdout",out);save(ROOT/"CHECKOUT.stderr",err);after=resource.getrusage(resource.RUSAGE_CHILDREN)
  terminal={"pid":child.pid,"exit_code":child.returncode,"stdout_EOF":True,"stderr_EOF":True,"elapsed_seconds":time.monotonic()-t,"waited_CPU_seconds":after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,"stdout":pin(out),"stderr":pin(err)}
  save(ROOT/"CHECKOUT_TERMINAL.json",enc(terminal));need(child.returncode==0 and not err,"unchanged preflight terminal")
  raw=read(ROOT/"actual-preflight/REPORT.json");inner=obj(raw);printed=obj(out)
  need(inner["status"]==printed["status"]=="PASS_WHOLE_FIXED_CHECKOUT_AND_ALL_AST_ONLY"and inner["files"]==68,"original complete checkout gate")
  need(printed["report"]=={k:pin(raw)[k]for k in("bytes","sha256")},"whole preflight stdout/report")
  for path,row in list(SEEN.items()):read(Path(path),row["content"])
  need(git("for-each-ref")==b"","no refs after verification")
  report.update(status="PASS_INDEPENDENT_ALL80_PAYLOADS_ALL68_FIXED_INPUTS_ALL30_SOURCE_INPUTS_AND_REAL_CHECKOUT_PREFLIGHT",
   own_payloads=80,fixed_inputs=68,source_inputs=30,external_inputs=31,source54_exact_inputs=8,precision53_exact_aliases=7,original_CP178_exact_inputs=23,
   complete_peer_matches=matches,complete_original_main_matches=original,source_stage_frozen_declarations_complete=True,workflow_sparse_checkout_applied_by_real_Git=True,canonical_trigger_all_bindings_equal=True,
   local_unreferenced_tree=tree,local_unreferenced_commit=commit,local_refs=[],original_preflight_terminal=terminal,original_preflight_report=pin(raw),original_preflight_AST_files=inner["complete_AST_files"],
   all_complete_file_inputs_unchanged=True,original14_caps=B["original14_caps"],next_actual_CI_still_unexecuted=True,upstream11116_terminal="UNKNOWN")
 except BaseException:report["error"]=traceback.format_exc()
 finally:
  signal.alarm(0);report["elapsed_seconds"]=time.monotonic()-start;report["CPU_seconds"]=time.process_time()-cpu
  report["whole_read_count"]=len(SEEN);report["observed_RLIMIT_CPU"]=list(resource.getrlimit(resource.RLIMIT_CPU));report["observed_RLIMIT_AS"]=list(resource.getrlimit(resource.RLIMIT_AS))
  if report["elapsed_seconds"]>15 or report["CPU_seconds"]>10:report["status"]="FAIL_OBSERVED_RESOURCE_BOUND"
  raw=enc(report);save(ROOT/"REPORT.json",raw);save(ROOT/"COMPLETE_INPUT_OBSERVATIONS.json",enc(SEEN))
  print(json.dumps({"status":report["status"],"report":pin(raw),"error":report.get("error")},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
