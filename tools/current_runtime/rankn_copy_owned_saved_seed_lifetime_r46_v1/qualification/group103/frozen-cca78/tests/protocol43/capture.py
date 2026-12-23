import hashlib,io,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)

import subprocess
R=Path(q["root"]);R.mkdir(parents=True,mode=0o700,exist_ok=False)
def put(name,raw):
 p=R/name
 with p.open("xb")as f:need(f.write(raw)==len(raw),"whole write");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==raw,"whole readback");return {"path":str(p),**pin(raw)}
put("controller.py",q["controller"].encode());put("REQUEST.json",enc(q));worker=q["request"];put("worker.py",worker["worker"].encode());plan=put("PLAN.json",enc(q["plans"]));worker["plan"]=plan;worker["output"]=str(R/"actual");put("worker-request.json",enc(worker))
argv=q["python"]+["-I","-B","-c",worker["worker"]]
p=subprocess.run(argv,input=enc(worker),capture_output=True,timeout=240,env={**os.environ,"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","PYTHONDONTWRITEBYTECODE":"1"})
put("stdout",p.stdout);put("stderr",p.stderr);put("PROCESS.json",enc({"argv":q["python"]+["-I","-B","-c","<fixed-worker>"],"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(p.stdout),"stderr":pin(p.stderr)}))
need(p.returncode in (0,1),"worker terminated "+p.stderr.decode()[-2000:]);raw=bind(R/"actual/REPORT.json");r=json.loads(raw);need(r["count"]==43 and r["all_input_bytes_and_nine_fields_unchanged"],"full capture")
result={"status":r["status"],"report":{"path":str(R/"actual/REPORT.json"),**pin(raw)},"count":r["count"],"passed":r["passed"],"failed":r["failed"],"rows":[{"id":x["id"],"status":x["status"],"error":x.get("error"),"checks":x["checks"],"life":x.get("ownership",{}).get("only_descriptor_pages_remain"),"replay":x.get("wire_owner_replay",{}).get("equal"),"cleanup_errors":x.get("cleanup_errors")}for x in r["cases"]]}
put("REPORT.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True)
sys.exit(0 if result["status"]=="PASS_F64_GROUP_PROTOCOL43"else 1)
