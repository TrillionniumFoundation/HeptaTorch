import hashlib,json,pathlib,sys,types
q=json.loads(sys.argv[1])
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
rp=pathlib.Path(q["runner"]["path"]);raw=rp.read_bytes()
need(pin(raw)=={k:q["runner"][k]for k in("bytes","sha256")},"whole new reader")
M=types.ModuleType("_ci17_actual_portable_readonly_review");M.__file__=str(rp);exec(compile(raw,str(rp),"exec"),M.__dict__)
old=q["original15"]["whole_utf8"].encode();need(pin(old)=={k:q["original15"][k]for k in("bytes","sha256")},"whole fixed original15 reader")
P=M.module("_ci17_readonly_fixed15",old,rp.with_name("RUN_CI15.original.py"))
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("readonly verification cannot execute child or network")
sys.addaudithook(audit)
package=pathlib.Path(q["package"]);cfg=q["config"];original_namespace=cfg["source"]["namespace"]
cfg["source"]["namespace"]=package.name;repo=package.parent
actual_package,files=P.verify_package(repo,cfg["source"])
need(actual_package==package,"actual package location")
result=M.verify_combined_at(P,repo,pathlib.Path(q["parent_root"]),pathlib.Path(q["result_root"]),cfg,files)
need(rp.read_bytes()==raw,"unchanged reader")
print(json.dumps({"schema":"r47.ci17.actual-portable-readonly-verifier-check.v1","status":"PASS_COMPLETE_EXISTING_PORTABLE_OUTPUT_READER_ONLY","runner":q["runner"],"original15":pin(old),"original_namespace":original_namespace,"actual_package":str(package),"explicit_parent_root":q["parent_root"],"actual_result_root":q["result_root"],"integration":result,"CI_executed":False,"source_stage_executed":False,"compiler_executed":False,"native_executed":False},sort_keys=True))
