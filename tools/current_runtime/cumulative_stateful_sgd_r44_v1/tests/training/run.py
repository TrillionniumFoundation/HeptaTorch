import argparse,hashlib,io,json,os,stat,struct,subprocess,sys,types
from pathlib import Path
q={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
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

import concurrent.futures,math
ap=argparse.ArgumentParser(description="Run the frozen eight-case actual-training diagnostic, preserving every failure.")
for k in("native","client14","torch-python","torch-source","output"):ap.add_argument("--"+k,type=Path,required=True)
ap.add_argument("--inputs-sha256",required=True);args=ap.parse_args()
S=Path(__file__).absolute().parent
I=json.loads(bind(S/"INPUTS.json",args.inputs_sha256))
need(I["schema"]=="heptatorch.stateful-sgd.training-inputs.r44.v1","training input schema")
for name,p in I["files"].items():
 need(not Path(name).is_absolute()and".."not in Path(name).parts,"relative test input");bind(S/name,p)
E=json.loads(bind(S/"EXPECTED_NATIVE_CLIENT.json"));P=json.loads(bind(S/"PLAN.json"))
need(P["native"]==E["native"]and members(args.client14.absolute())==sorted(E["client14"]),"exact native and active14")
q={"root":str(args.output.absolute()),"native":{"path":str(args.native.absolute()),**E["native"]},"client14":str(args.client14.absolute()),
 "client_files":{n:{"path":str(args.client14.absolute()/n),**p}for n,p in E["client14"].items()},
 "torch_python":str(args.torch_python.absolute()),"torch_source":{"path":str(args.torch_source.absolute()),**E["torch_sgd_source"]},
 "worker":bind(S/"worker.py").decode(),"plan":P,"controller":bind(Path(__file__).absolute()).decode()}
O=Path(q["root"]);need(not O.exists(),"fresh training qualification")
bind(q["native"]["path"],q["native"])
for p in q["client_files"].values():bind(p["path"],p)
bind(q["torch_source"]["path"],q["torch_source"])
interpreter_resolved=Path(q["torch_python"]).resolve(strict=True);bind(interpreter_resolved)
O.mkdir(parents=True,mode=0o700)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole durable qualification output");return{"path":str(p),**pin(b)}
worker=put("worker.py",q["worker"].encode());plan=put("PLAN.json",enc(q["plan"]))
put("CONTROLLER.py",q["controller"].encode());put("REQUEST.json",enc(q))
compile(q["worker"],worker["path"],"exec")
bind(worker["path"],worker);bind(plan["path"],plan)
def execute(backend):
 argv=([sys.executable,"-I","-B","-S"]if backend=="native"else[q["torch_python"],"-I","-B"])+[worker["path"],"--backend",backend,"--plan",plan["path"],"--output",str(O/backend)]
 if backend=="native":argv+=["--native",q["native"]["path"],"--client14",q["client14"]]
 p=subprocess.run(argv,capture_output=True,timeout=480,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"})
 record={"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":put(backend+".stdout",p.stdout),"stderr":put(backend+".stderr",p.stderr)}
 put(backend+".PROCESS.json",enc(record));return backend,record
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:processes=dict(pool.map(execute,["native","torch"]))
results={};errors=[]
for backend,record in processes.items():
 path=O/backend/"REPORT.json"
 if path.exists():results[backend]=json.loads(bind(path))
 if record["exit_code"]!=0:errors.append({"backend":backend,"exit_code":record["exit_code"],"worker_errors":results.get(backend,{}).get("errors",[]),"stderr":record["stderr"]})
native_cases={c["id"]:c for c in results.get("native",{}).get("cases",[])}
torch_cases={c["id"]:c for c in results.get("torch",{}).get("cases",[])}
checks=0;max_abs=0.0;compared=[]
def compare(a,b,path,tol,exact=False):
 global checks,max_abs
 if isinstance(a,dict):
  need(isinstance(b,dict)and set(a)==set(b),"complete keys "+path)
  for k in a:compare(a[k],b[k],path+"/"+str(k),tol,exact)
 elif isinstance(a,list):
  need(isinstance(b,list)and len(a)==len(b),"complete list "+path)
  for i,(x,y)in enumerate(zip(a,b)):compare(x,y,path+"/"+str(i),tol,exact)
 elif isinstance(a,(int,float))and not isinstance(a,bool):
  need(isinstance(b,(int,float))and not isinstance(b,bool)and math.isfinite(a)and math.isfinite(b),"finite numbers "+path)
  checks+=1;max_abs=max(max_abs,abs(a-b))
  if exact:need(type(a)is type(b)and(struct.pack("<d",a)==struct.pack("<d",b)if isinstance(a,float)else a==b),"exact resumed value "+path)
  else:need(abs(a-b)<=tol["atol"]+tol["rtol"]*abs(b),"actual Torch numeric "+path+" "+repr(a)+" != "+repr(b))
 else:need(type(a)is type(b)and a==b,"exact metadata "+path)
for case in q["plan"]["cases"]:
 cid=case["id"]
 if cid not in native_cases or cid not in torch_cases:continue
 try:
  nc=native_cases[cid];tc=torch_cases[cid];tol=q["plan"]["tolerance"][case["dtype"]]
  for phase in("full","resumed"):compare(nc[phase]["steps"],tc[phase]["steps"],cid+"/"+phase,tol)
  for backend,current in(("native",nc),("torch",tc)):
   compare(current["resumed"]["steps"],current["full"]["steps"][q["plan"]["checkpoint_after"]:],cid+"/"+backend+"/checkpoint-restart",tol,True)
  compared.append(cid)
 except BaseException as exc:errors.append({"case":cid,"comparison_error":str(exc)})
replays=[]
def replay(pair):
 directory,req,expected=pair
 p=subprocess.run([q["native"]["path"]],input=req,capture_output=True,timeout=120,env={"PATH":""})
 need(p.returncode==0 and not p.stderr and p.stdout==expected,"complete fresh-process native wire replay "+str(directory))
 return{"directory":str(directory),"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"request":pin(req),"response":pin(expected)}
replay_inputs=[]
for directory in sorted((O/"native").glob("*/ */trace")):raise AssertionError("unexpected trace glob")
for directory in sorted((O/"native").glob("*/*/trace")):
 rp=directory/"requests.frames.bin";sp=directory/"responses.frames.bin"
 if rp.exists()and sp.exists():replay_inputs.append((directory,bind(rp),bind(sp)))
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
 futures=[pool.submit(replay,v)for v in replay_inputs]
 for f in futures:
  try:replays.append(f.result())
  except BaseException as exc:errors.append({"replay_error":str(exc)})
for p,v in watch.items():need(read(p)[1]==v,"all full bound inputs/native/reference/frames and9 stable")
put("INPUTS.json",enc(watch));put("REPLAYS.json",enc(replays))
success=not errors and len(compared)==len(q["plan"]["cases"])and len(replays)==2*len(compared)
result={"schema":"heptatorch.stateful-sgd.actual-training.r44.v1","status":"PASS_ACTUAL_TRAINING8_AND_CHECKPOINT_RESTART"if success else"FAIL_ACTUAL_TRAINING_QUALIFICATION","cases":len(q["plan"]["cases"]),"passed":len(compared),"compared":compared,"steps_per_case":q["plan"]["steps"],"resumed_steps_per_case":q["plan"]["steps"]-q["plan"]["checkpoint_after"],"numerical_fields":checks,"maximum_absolute_difference":max_abs,"native":q["plan"]["native"],"actual_forward_backward":True,"gradient_assignment_used":False,"fresh_native_wire_replays":len(replays),"native_owner_audits":sum(c[p]["native_owner_audits"]for c in native_cases.values()for p in("full","resumed")),"tolerances_fixed_before_execution":q["plan"]["tolerance"],"processes":processes,"worker_reports":{k:{"path":str(O/k/"REPORT.json"),**pin(bind(O/k/"REPORT.json"))}for k in results},"errors":errors,"all_bound_bytes_and9_unchanged":True,"full_pytorch_rewrite_complete":False}
ref=put("REPORT.json",enc(result));print(json.dumps({"status":result["status"],"report":ref,"cases":8,"passed":len(compared),"wire_replays":len(replays),"errors":[{k:v for k,v in e.items()if k!="worker_errors"}for e in errors]},sort_keys=True),flush=True)
raise SystemExit(0 if success else 1)
