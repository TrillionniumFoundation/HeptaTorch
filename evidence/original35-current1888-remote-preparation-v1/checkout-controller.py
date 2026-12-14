import hashlib,json,os,pathlib,shutil,subprocess,sys,time
selection=json.load(sys.stdin)
assert selection["commit"]=="45966e3863942d14231604010af7f6f699f51382"
out=pathlib.Path("/home/qq/heptatorch-work/20261213-7806b6816f33/original35-current1888-v1")
out.mkdir(parents=True,exist_ok=False)
repo=out/"repository"
report={"schema":"heptatorch.original35-current1888.source-checkout.v1","status":"RUNNING","commit":selection["commit"],"remote":"https://github.com/TrillionniumFoundation/HeptaTorch.git","repository":str(repo),"stages":[],"native_executed":False,"Torch_executed":False,"Git_remote_refs_modified":False}
def dump():
 (out/"checkout-report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
def run(name,argv,stdin=None,timeout=600):
 t=time.time()
 r=subprocess.run(argv,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
 (out/(name+".stdout")).write_bytes(r.stdout);(out/(name+".stderr")).write_bytes(r.stderr)
 row={"name":name,"argv":argv,"exit_code":r.returncode,"elapsed_seconds":time.time()-t,"stdout_bytes":len(r.stdout),"stdout_sha256":hashlib.sha256(r.stdout).hexdigest(),"stderr_bytes":len(r.stderr),"stderr_sha256":hashlib.sha256(r.stderr).hexdigest()}
 report["stages"].append(row);dump()
 if r.returncode:raise ValueError(name+" failed, exit "+str(r.returncode))
 return r.stdout
try:
 (out/"checkout-selection.json").write_text(json.dumps(selection,sort_keys=True,indent=2)+"\n")
 run("init",["/usr/bin/git","init",str(repo)])
 run("origin",["/usr/bin/git","-C",str(repo),"remote","add","origin",report["remote"]])
 run("promisor",["/usr/bin/git","-C",str(repo),"config","remote.origin.promisor","true"])
 run("filter",["/usr/bin/git","-C",str(repo),"config","remote.origin.partialclonefilter","blob:none"])
 run("fetch-exact",["/usr/bin/git","-C",str(repo),"fetch","--depth=1","--filter=blob:none","--no-tags","origin",selection["commit"]])
 head=run("fetched-identity",["/usr/bin/git","-C",str(repo),"rev-parse","FETCH_HEAD"]).decode().strip()
 assert head==selection["commit"]
 run("sparse-init",["/usr/bin/git","-C",str(repo),"sparse-checkout","init","--no-cone"])
 patterns="".join("/"+p+"\n" for p in selection["files"]).encode()
 run("sparse-paths",["/usr/bin/git","-C",str(repo),"sparse-checkout","set","--no-cone","--stdin"],patterns)
 run("checkout",["/usr/bin/git","-C",str(repo),"checkout","--detach",selection["commit"]])
 head=run("head-identity",["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"]).decode().strip()
 assert head==selection["commit"]
 checked={}
 for relative,pin in selection["pipeline_inputs"].items():
  p=repo/relative;b=p.read_bytes()
  assert p.is_file() and not p.is_symlink() and len(b)==pin["bytes"] and hashlib.sha256(b).hexdigest()==pin["sha256"],relative
  checked[relative]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
 report.update(status="PASS_EXACT_COMMIT_SOURCE_CHECKOUT_ONLY",pipeline_inputs_verified=len(checked),selected_paths=len(selection["files"]),pipeline_inputs=checked,disk_free_bytes=shutil.disk_usage(out).free)
except BaseException as e:
 report.update(status="FAIL_EXACT_COMMIT_SOURCE_CHECKOUT",error=repr(e));dump();raise
dump()
print(json.dumps({k:report[k] for k in ["status","commit","repository","pipeline_inputs_verified","selected_paths","disk_free_bytes","native_executed","Torch_executed"]},sort_keys=True))
