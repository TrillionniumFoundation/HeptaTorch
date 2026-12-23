import argparse,hashlib,io,json,os,stat,struct,subprocess,sys,types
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

import concurrent.futures,traceback
O=Path(q["root"]);need(not O.exists(),"fresh diagnostic");C=Path(q["client14"]);E=q["expected"]
bind(q["native"],E["native"])
for rel,p in E["client14"].items():bind(C/rel,p)
bind(q["torch_source"]["path"],q["torch_source"])
py=Path(q["torch_python"]);bind(py.resolve())
O.mkdir(parents=True)
def put(path,b):
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(path)[0]==b,"durable write")
put(O/"WORKER.py",q["worker"].encode());put(O/"PLAN.json",enc(q["plan"]));put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q))
bind(O/"WORKER.py");bind(O/"PLAN.json")
def run(backend):
 argv=([str(py),"-I","-B"]if backend=="torch"else["/usr/bin/python3","-I","-B","-S"])+[str(O/"WORKER.py"),"--backend",backend,"--plan",str(O/"PLAN.json"),"--output",str(O/backend)]
 if backend=="native":argv+=["--native",q["native"],"--client14",q["client14"]]
 p=subprocess.run(argv,capture_output=True,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"},timeout=240)
 put(O/(backend+".stdout"),p.stdout);put(O/(backend+".stderr"),p.stderr)
 return{"backend":backend,"exit_code":p.returncode,"argv":argv,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True}
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:processes=list(ex.map(run,("native","torch")))
need(all(p["exit_code"]==0 for p in processes),"complete actual diagnostics")
reports={backend:json.loads(bind(O/backend/"REPORT.json"))for backend in("native","torch")}
need(len(reports["native"]["cases"])==len(reports["torch"]["cases"])==len(q["plan"]["cases"]),"unchanged complete case population")
for p,v in watch.items():need(read(p)[1]==v,"whole bound bytes and nine fields stable")
put(O/"ALL_INPUTS.json",enc(watch))
summary={"status":"ACTUAL_F64_COMPOSITION_DIAGNOSTIC_RECORDED","native_passed":reports["native"]["passed"],"torch_passed":reports["torch"]["passed"],"cases":len(q["plan"]["cases"]),"failures":[{"id":r["id"],"stage":r.get("stage"),"error":r.get("error",{}).get("message")}for r in reports["native"]["cases"]if r["status"].startswith("FAIL")],"processes":processes,"reports":{k:{"path":str(O/k/"REPORT.json"),**pin(bind(O/k/"REPORT.json"))}for k in reports}}
put(O/"REPORT.json",enc(summary));print(json.dumps(summary,sort_keys=True),flush=True)
