import ast,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(30)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,w):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary parents")
 a=p.stat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  b=os.fstat(f.fileno());raw=f.read(w["bytes"]+1);c=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(a,k)for k in keys)==tuple(getattr(b,k)for k in keys)==tuple(getattr(c,k)for k in keys),"stable read")
 need(pin(raw)==w,"entire pinned bytes");return raw
def put(p,b):
 need(not p.exists()and not p.is_symlink(),"create only")
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 need(read(p,pin(b))==b,"whole output readback");return {"path":str(p),**pin(b)}
started=time.monotonic();cpu=time.process_time();raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded request");q=json.loads(raw)
need(q["schema"]=="r47.source-binder1046.materialize.v1"and len(q["files"])==8,"fixed request")
root=Path(q["root"]);out=Path(q["output"])
need(root.is_dir()and out.parent==root and not out.exists()and not out.is_symlink(),"new output")
data={}
for r in q["files"]:
 p=Path(r["path"]);b=r["utf8"].encode()
 need(p.parent==root and p.name not in data and not p.exists()and not p.is_symlink(),"new unique owned file")
 need(pin(b)=={k:r[k]for k in("bytes","sha256")},"complete requested source")
 if p.suffix==".py":ast.parse(b,filename=str(p));compile(b,str(p),"exec")
 else:json.loads(b)
 data[p.name]=(p,b)
checks=[]
for row in q["inverses"]:
 v=json.loads(data[row["inverse"]][1]);a=v["before"]["whole_utf8"].encode();b=v["after"]["whole_utf8"].encode()
 need(pin(a)=={k:v["before"][k]for k in("bytes","sha256")}and pin(b)=={k:v["after"][k]for k in("bytes","sha256")},"whole inverse pins")
 need(b==data[row["output"]][1]and len(v["edits"])==row["edits"],"whole endpoint")
 s=a
 for e in v["edits"]:
  x,y=e["before"].encode(),e["after"].encode();need(s.count(x)==1,"unique edit");s=s.replace(x,y,1)
 need(s==b,"whole forward")
 for e in reversed(v["edits"]):
  x,y=e["before"].encode(),e["after"].encode();need(s.count(y)==1,"unique inverse");s=s.replace(y,x,1)
 need(s==a,"whole reverse");checks.append({"output":row["output"],"edits":len(v["edits"]),"before":pin(a),"after":pin(b)})
need(len(checks)==4,"all four complete inverses")
t=json.loads(data["PAGE_CURSOR_SOURCE_COLD_BINDING_UNBOUND_TEMPLATES.ai-v2.json"][1])
need(t["request_template"]["ready"]is False and t["source_contract_template"]["ready"]is False,"unbound actual SOURCE")
out.mkdir(mode=0o700);put(out/"CONTROL.py",q["control_utf8"].encode());put(out/"REQUEST.json",raw)
rows=[put(p,b)for p,b in data.values()]
for row in rows:read(Path(row["path"]),{k:row[k]for k in("bytes","sha256")})
report={"schema":"r47.source-binder1046.materialization-result.v1","status":"PASS_CREATE_ONLY_EIGHT_FILES_AST_AND_FULL_INVERSES","files":rows,"inverse_checks":checks,"python_sources_compiled":2,"actual_source_or_models_or_compiler_or_native_executed":False,"original32_negative_controls_executed":False,"full_SOURCE_admission":None,"elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,"maxrss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
r=put(out/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":r},sort_keys=True),flush=True)
