import ast,hashlib,json,os,pathlib,resource,signal,sys,time
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
P=pathlib.Path
start=time.monotonic()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
raw=P(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()==sys.argv[2];q=json.loads(raw);root=P(q["directory"]);assert root.is_dir()and not any(p.is_symlink()for p in(root,*root.parents))
seen={}
for name,e in q["fixed"].items():
 p=root/name;assert p.is_file()and not p.is_symlink();b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 if name.endswith(".py"):ast.parse(b);compile(b,str(p),"exec")
 seen[str(p)]=pin(b)
for name,e in q["files"].items():
 p=root/name;assert P(name).name==name;b=e["whole_utf8"].encode();assert pin(b)=={k:e[k]for k in("bytes","sha256")};json.loads(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;seen[str(p)]=pin(b)
Q=json.loads((root/"INPUTS.json").read_bytes());L=json.loads((root/"LAUNCH.json").read_bytes())
assert Q["budget"]=={"timeout_seconds":180,"address_space_limit_bytes":2147483648,"cgroup_limit_claimed":False}
assert L["controller"]=={"path":str(root/"STRUCTURE.py"),**seen[str(root/"STRUCTURE.py")]}
assert L["inputs"]==[{"path":str(root/"INPUTS.json"),**seen[str(root/"INPUTS.json")]}]
for e in(Q["component_index"],Q["component_report"]):assert pin(P(e["path"]).read_bytes())=={k:e[k]for k in("bytes","sha256")}
report={"schema":"r47.getw25.structure-input-preparation.v1","status":"PASS_COMPLETE_INPUTS_FIXED_GUARDS_AST_ONLY","elapsed_seconds":time.monotonic()-start,"files":seen,"packet":pin(raw),"structure_executed":False,"compiler_executed":False,"native_executed":False}
b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();p=P(q["report"])
with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==b;print(json.dumps({"report":{"path":str(p),**pin(b)},"status":report["status"]},sort_keys=True),flush=True)
