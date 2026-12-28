import ast,hashlib,json,os,pathlib,resource,signal,sys,time
P=pathlib.Path
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
start=time.monotonic();raw=P(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()==sys.argv[2];q=json.loads(raw)
out=P(q["output"]);assert out.is_absolute()and not out.exists()and not any(p.is_symlink()for p in(out,*out.parents));out.mkdir(parents=True,exist_ok=False);files={}
for n,e in q["files"].items():
 assert P(n).name==n;b=e["whole_utf8"].encode();assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 if n.endswith(".py"):ast.parse(b);compile(b,str(out/n),"exec")
 files[n]=write(out/n,b)
inv=json.loads((out/"COMPLETE_CONTROL_INVERSE.json").read_bytes())
for name,e in inv["files"].items():
 a=e["whole_before_utf8"];b=e["whole_after_utf8"];v=a
 assert pin(a.encode())=={k:e["before"][k]for k in("bytes","sha256")}and pin(b.encode())=={k:e["after"][k]for k in("bytes","sha256")}
 for edit in e["edits"]:
  assert v.count(edit["before_utf8"])==1;v=v.replace(edit["before_utf8"],edit["after_utf8"],1)
 assert v==b==(out/name).read_text()
 for edit in reversed(e["edits"]):
  assert v.count(edit["after_utf8"])==1;v=v.replace(edit["after_utf8"],edit["before_utf8"],1)
 assert v==a
Q=json.loads((out/"REQUEST.json").read_bytes());L=json.loads((out/"LAUNCH.json").read_bytes());SC=json.loads((out/"SOURCE_CONTRACT.json").read_bytes())
assert Q["binding"]==files["SOURCE_COLD_BINDING.py"]and Q["source_contract"]==files["SOURCE_CONTRACT.json"]and Q["operator_records"]==files["OPERATOR_RECORDS.py"]
assert L["stdin"].encode()==(out/"REQUEST.json").read_bytes()and L["args"]==["-I","-S","-B","-c",(out/"COLD.py").read_text()]
assert L["timeout_seconds"]==600 and L["memory_max_bytes"]==4294967296 and L["env"]=={}and Q["machine_measurement_only"]is True
old=inv["files"]["SOURCE_COLD_BINDING.py"]["whole_before_utf8"];new=(out/"SOURCE_COLD_BINDING.py").read_text();assert old[old.index("def verify(read,q):"):]==new[new.index("def verify(read,q):"):]
R={"schema":"r47.getw25.machine-cold.control-preparation.v1","status":"PASS_COMPLETE_COLD_CONTROLS_AST_INVERSES_ONLY","elapsed_seconds":time.monotonic()-start,"files":files,"packet":pin(raw),"full_source_qualification":False,"compiler_executed":False,"native_executed":False}
b=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();e=write(P(q["report"]),b);print(json.dumps({"report":e,"status":R["status"]},sort_keys=True),flush=True)
