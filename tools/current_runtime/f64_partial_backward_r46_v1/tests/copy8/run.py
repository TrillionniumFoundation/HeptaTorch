import hashlib,json,os,stat,sys,types
from pathlib import Path
q={};STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in STAT_KEYS};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in STAT_KEYS},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in STAT_KEYS}and len(b)==st.st_size,"path stable");return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if isinstance(expected,str):need(pin(b)["sha256"]==expected,"bound digest "+str(p))
 elif expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"same physical input")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for name in ds:need(not(Path(d)/name).is_symlink(),"direct directory")
  out.extend(str((Path(d)/name).relative_to(p))for name in fs)
 return sorted(out)

import argparse,subprocess,struct
ap=argparse.ArgumentParser(description="Execute the fixed actual-Torch/native population on the pinned F64 training DAG image.")
for key in("native","client14","torch-python","torch-source","output"):ap.add_argument("--"+key,required=True)
ap.add_argument("--inputs-sha256",required=True);args=ap.parse_args()
S=Path(__file__).absolute().parent;I=json.loads(bind(S/"INPUTS.json",args.inputs_sha256))
for name,p in I["files"].items():
 need(not Path(name).is_absolute()and".."not in Path(name).parts,"relative test input");bind(S/name,p)
E=json.loads(bind(S/"EXPECTED.json"));plan=json.loads(bind(S/"PLAN.json"))
need(plan["native"]==E["native"],"complete fixed native binding")
J=Path(args.client14).absolute();need(members(J)==sorted(E["client14"]),"complete active14 membership")
q={"root":str(Path(args.output).absolute()),"native":{"path":str(Path(args.native).absolute()),**E["native"]},"client14":str(J),
"client_files":{n:{"path":str(J/n),**p}for n,p in E["client14"].items()},"expected":{"native":E["native"],"client14":E["client14"]},
"worker":bind(S/"worker.py").decode(),"plan":plan,"controller":bind(Path(__file__).absolute()).decode(),
"torch_python":args.torch_python,"torch_source":{"path":str(Path(args.torch_source).absolute()),**E["torch_source"]}}

q["native"]=q["native"]["path"]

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
for path,expected in reports["torch"]["oracle_inputs"].items():
 bind(path,expected);need(watch[path]["physical"]==expected["physical"],"complete Torch identity stable")
need(len(reports["native"]["cases"])==len(reports["torch"]["cases"])==len(q["plan"]["cases"]),"unchanged complete case population")

import math
errors=[];compared=[];checks=0;max_abs=0.0
def compare(a,b,path):
 global checks,max_abs
 if isinstance(a,dict):
  need(isinstance(b,dict)and set(a)==set(b),"complete keys "+path)
  for k in a:compare(a[k],b[k],path+"/"+str(k))
 elif isinstance(a,list):
  need(isinstance(b,list)and len(a)==len(b),"complete list "+path)
  for i,(x,y)in enumerate(zip(a,b)):compare(x,y,path+"/"+str(i))
 elif isinstance(a,(int,float))and not isinstance(a,bool):
  need(isinstance(b,(int,float))and not isinstance(b,bool)and math.isfinite(a)and math.isfinite(b),"finite numeric "+path)
  error=abs(a-b);checks+=1;max_abs=max(max_abs,error)
  need(error<=2e-13+2e-12*abs(b),"actual Torch number "+path+" "+repr(a)+" != "+repr(b))
 else:need(type(a)is type(b)and a==b,"exact metadata "+path)
reference={c["id"]:c for c in reports["torch"]["cases"]}
need(set(reference)=={c["id"]for c in q["plan"]["cases"]}and len(reference)==len(q["plan"]["cases"]),"complete fixed case ids")
for case in reports["native"]["cases"]:
 cid=case["id"];other=reference[cid]
 try:
  need(case["status"]==other["status"]=="PASS_DIAGNOSTIC_CASE","complete actual case execution")
  need(case.get("cleanup_audit")is True,"complete native cleanup audit")
  need(case.get("lifetime",{}).get("all_handles_revoked")is True,"all public handles revoked")
  tr=case.get("transport",{});need(tr.get("clean_eof")and tr.get("exit_code")==0 and tr.get("attempted_frames")==tr.get("completed_frames")and tr.get("stderr",{}).get("bytes")==0,"complete native transport")
  if "semantic"in case:compare(case["semantic"],other["semantic"],cid)
  else:
   clean=dict(case);del clean["cleanup_audit"];compare(clean,other,cid)
  compared.append(cid)
 except BaseException as e:errors.append({"case":cid,"error":str(e),"native_error":case.get("error"),"native_error_detail":case.get("error_detail"),"torch_error_detail":other.get("error_detail")})
traces=sorted((O/"native").glob("*/trace"));need(len(traces)==len(q["plan"]["cases"]),"all case traces")
def replay(directory):
 req=bind(directory/"requests.frames.bin");response=bind(directory/"responses.frames.bin")
 p=subprocess.run([q["native"]],input=req,capture_output=True,timeout=120,env={"PATH":""})
 need(p.returncode==0 and not p.stderr and p.stdout==response,"complete fresh native wire replay "+str(directory))
 return{"directory":str(directory),"exit_code":0,"request":pin(req),"response":pin(response),"stdout_EOF":True,"stderr_EOF":True}
replays=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as ex:
 for f in [ex.submit(replay,d)for d in traces]:
  try:replays.append(f.result())
  except BaseException as e:errors.append({"replay_error":str(e)})
for p,v in watch.items():need(read(p)[1]==v,"all complete inputs and9 stable")
put(O/"ALL_INPUTS.json",enc(watch));put(O/"REPLAYS.json",enc(replays))
success=not errors and len(compared)==len(q["plan"]["cases"])
summary={"schema":"heptatorch.f64-training-dag.actual-comparison.r45.v1","status":"PASS_ACTUAL_NATIVE_TORCH_POPULATION"if success else"FAIL_ACTUAL_NATIVE_TORCH_POPULATION","cases":len(q["plan"]["cases"]),"passed":len(compared),"native_executed_cases":reports["native"]["passed"],"torch_executed_cases":reports["torch"]["passed"],"compared":compared,"numerical_fields":checks,"maximum_absolute_difference":max_abs,"tolerance":{"atol":2e-13,"rtol":2e-12},"fresh_native_wire_replays":len(replays),"processes":processes,"reports":{k:{"path":str(O/k/"REPORT.json"),**pin(bind(O/k/"REPORT.json"))}for k in reports},"errors":errors,"native":E["native"],"all_bound_bytes_and9_unchanged":True,"owner_audits":sum(len(c.get("lifetime",{}).get("audits",[]))for c in reports["native"]["cases"]),"all_public_handles_revoked":all(c.get("lifetime",{}).get("all_handles_revoked")is True for c in reports["native"]["cases"]),"full_pytorch_rewrite_complete":False}
put(O/"REPORT.json",enc(summary));print(json.dumps({"status":summary["status"],"cases":summary["cases"],"passed":summary["passed"],"report":{"path":str(O/"REPORT.json"),**pin(bind(O/"REPORT.json"))},"errors":errors},sort_keys=True),flush=True)
raise SystemExit(0 if success else 1)
