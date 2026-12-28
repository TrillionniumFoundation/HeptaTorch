import ast,hashlib,json,os,pathlib,resource,signal,sys,time
P=pathlib.Path
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def write(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
start=time.monotonic();raw=P(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()==sys.argv[2];q=json.loads(raw);root=P(q["root"])
assert root.is_dir()and not any(p.is_symlink()for p in(root,*root.parents));files={}
for name,e in q["files"].items():
 assert P(name).name==name;b=e["whole_utf8"].encode();assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 if name.endswith(".py"):ast.parse(b);compile(b,str(root/name),"exec")
 files[name]=write(root/name,b)
inv=json.loads((root/"ARCHIVE_SUPERVISOR_INVERSE.json").read_bytes());v=inv["whole_before_utf8"]
for e in inv["edits"]:
 assert v.count(e["before_utf8"])==1;v=v.replace(e["before_utf8"],e["after_utf8"],1)
assert v==inv["whole_after_utf8"]==(root/"RUN_ARCHIVE.py").read_text()
for e in reversed(inv["edits"]):
 assert v.count(e["after_utf8"])==1;v=v.replace(e["after_utf8"],e["before_utf8"],1)
assert v==inv["whole_before_utf8"]
R={"schema":"r47.getw25.archive-control-preparation.v1","status":"PASS_ARCHIVE_CONTROLS_AST_AND_SUPERVISOR_INVERSE","elapsed_seconds":time.monotonic()-start,"packet":pin(raw),"files":files,"SOURCE_executed":False,"compiler_executed":False,"native_executed":False}
b=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();r=write(P(q["report"]),b);print(json.dumps({"status":R["status"],"report":r},sort_keys=True),flush=True)
