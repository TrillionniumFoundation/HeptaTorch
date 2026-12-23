import hashlib,io,json,os,stat,sys,traceback
from pathlib import Path
w=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();ph={k:str(getattr(s,k))for k in F};assert ph=={k:str(getattr(p.lstat(),k))for k in F};return b,{**pin(b),"physical":ph}
O=Path(w["output"]);O.mkdir(parents=True,exist_ok=False)
def put(n,b):
 p=O/n
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert read(p)[0]==b;return{"path":str(p),**pin(b)}
put("controller.py",w["controller"].encode());put("request.json",enc(w));raw,oldpin=read(w["basis"]["path"]);assert oldpin=={k:w["basis"][k]for k in("bytes","sha256","physical")};before=json.loads(raw);q=json.loads(raw)
for e in w["edits"]:
 p=q
 for k in e["path"][:-1]:p=p[k]
 k=e["path"][-1]
 if e["existed"]:assert (isinstance(p,list)and isinstance(k,int)and 0<=k<len(p)or isinstance(p,dict)and k in p)and p[k]==e["before"]
 else:assert k not in p
 p[k]=e["after"]
reverse=json.loads(json.dumps(q))
for e in reversed(w["edits"]):
 p=reverse
 for k in e["path"][:-1]:p=p[k]
 k=e["path"][-1];assert p[k]==e["after"]
 if e["existed"]:p[k]=e["before"]
 else:del p[k]
assert reverse==before and enc(reverse)==raw
assert q["root"]==w["root"]and q["source_proof"]==w["source_proof"]and q["image"]==w["image"]and len(q["phases"])==7
request_pin=put("derived-full-request.json",enc(q));put("REQUEST_DERIVATION.json",enc({"before":w["basis"],"after":request_pin,"edits":w["edits"],"whole_request_inverse":True,"all_frozen_observers_numerical_and_protocol_expectations_unchanged":True}))
assert read(w["basis"]["path"])[1]==oldpin
sys.stdin=io.StringIO(json.dumps(q));code=0;error=None
try:exec(compile(q["controller"],str(O/"original-launcher.py"),"exec"),{"__name__":"__main__"})
except SystemExit as e:code=e.code if isinstance(e.code,int)else 0 if e.code is None else 1
except BaseException as e:code=1;error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
assert read(w["basis"]["path"])[1]==oldpin
r={"status":"ORIGINAL_LAUNCHER_COMPLETED"if error is None else"FAILURE_PRESERVED","inner_exit_code":code,"error":error,"entire_request_inverse":True,"basis_input_bytes_and_nine_fields_unchanged":True,"derived_request":request_pin};put("REPORT.json",enc(r));print(json.dumps(r),flush=True);raise SystemExit(code)
