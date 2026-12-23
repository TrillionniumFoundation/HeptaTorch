import hashlib,io,json,os,stat,sys
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(name,b):
 p=O/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
put("REQUEST.json",(json.dumps(q,sort_keys=True,indent=2)+"\n").encode());put("CONTROLLER.py",q["launcher"].encode());put("guard.py",q["guard_controller"].encode())
g=q["domain_gate"];p=Path(g["path"]);s=p.lstat();fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");physical={k:str(getattr(s,k))for k in fields};b=p.read_bytes()
assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and len(b)==g["bytes"]and hashlib.sha256(b).hexdigest()==g["sha256"]
v=json.loads(b);assert v["status"]=="PASS_DOMAIN_EXTENSION_WITH_PRESERVED_ORIGINAL4_REFUSALS"
sys.stdin=io.StringIO(json.dumps(q["guard_request"]));code=0
try:exec(compile(q["guard_controller"],str(O/"guard.py"),"exec"),{"__name__":"__main__"})
except SystemExit as e:code=0 if e.code is None else e.code if isinstance(e.code,int)else 1
assert p.read_bytes()==b and physical=={k:str(getattr(p.lstat(),k))for k in fields}
report={"schema":"heptatorch.nograd.broad-after-domain.r42.v1","status":"PASS"if code==0 else"FAIL","domain_gate":g,"inner_exit_code":code,"domain_gate_unchanged":True}
pin=put("REPORT.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());print(json.dumps({"status":report["status"],"report":pin}),flush=True);raise SystemExit(code)
