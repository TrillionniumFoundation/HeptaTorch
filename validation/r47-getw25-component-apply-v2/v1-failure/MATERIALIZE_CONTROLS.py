import ast,hashlib,json,os,pathlib,resource,signal,sys,time
P=pathlib.Path
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
start=time.monotonic();raw=P(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()==sys.argv[2];q=json.loads(raw)
out=P(q["output"]);assert out.is_absolute()and not out.exists()and not any(p.is_symlink()for p in(out,*out.parents));out.mkdir(parents=True,exist_ok=False)
files={}
for n,e in q["files"].items():
 assert P(n).name==n and n not in(".","..");b=e["whole_utf8"].encode();assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 if n.endswith(".py"):ast.parse(b);compile(b,str(out/n),"exec")
 files[n]=write(out/n,b)
inv=json.loads((out/"COMPLETE_RUNNER_INVERSE.json").read_bytes());v=inv["before_utf8"]
for e in inv["edits"]:
 assert v.count(e["before_utf8"])==1;v=v.replace(e["before_utf8"],e["after_utf8"],1)
assert v==inv["after_utf8"]==(out/"RUN_COMPONENT.py").read_text()
for e in reversed(inv["edits"]):
 assert v.count(e["after_utf8"])==1;v=v.replace(e["after_utf8"],e["before_utf8"],1)
assert v==inv["before_utf8"]
launch=json.loads((out/"LAUNCH.json").read_bytes())
assert launch["controller"]==files["APPLY_COMPONENT.py"]and launch["inputs"][0]==files["INPUTS.json"]
report={"schema":"r47.getw25.component-control-preparation.v1","status":"PASS_COMPLETE_CONTROLS_AST_AND_INVERSE_ONLY","elapsed_seconds":time.monotonic()-start,"packet":pin(raw),"files":files,"runner_exact_edits":len(inv["edits"]),"all11_complete_readback":True,"component_executed":False,"source_qualification":False,"compiler_executed":False,"native_executed":False,"Torch_executed":False}
e=write(P(q["report"]),enc(report));print(json.dumps({"report":e,"status":report["status"],"files":len(files)},sort_keys=True),flush=True)
