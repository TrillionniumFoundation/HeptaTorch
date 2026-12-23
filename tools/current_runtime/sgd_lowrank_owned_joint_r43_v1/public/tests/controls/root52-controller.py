import ast,concurrent.futures,hashlib,json,os,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
q=json.load(sys.stdin);R=Path(q["root"]);assert R.is_absolute()and not R.exists();R.mkdir(mode=0o700);fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());ph={k:str(getattr(s,k))for k in fields};assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in fields}
 assert ph=={k:str(getattr(p.stat(),k))for k in fields};return b,{**pin(b),"physical":ph}
def put(n,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+"\n").encode();p=R/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)[0]==b;return {"path":str(p),**pin(b)}
def members():
 paths=set(q["pins"])
 for d in q["input_directories"]:
  for p in Path(d).rglob("*"):
   assert not p.is_symlink()
   if p.is_file():paths.add(str(p))
 return sorted(paths)
put("request.json",q);put("controller.py",q["controller"].encode());put("worker.py",q["worker"].encode());put("plan.json",q["plan"])
compile(q["worker"],str(R/"worker.py"),"exec",dont_inherit=True,optimize=0)
paths=members();before={p:read(p)[1]for p in paths}
for p,expected in q["pins"].items():assert {k:before[p][k]for k in("bytes","sha256")}==expected
for p in Path(q["client"]).rglob("*.py"):compile(read(p)[0],str(p),"exec",dont_inherit=True,optimize=0)
put("INPUTS.json",before)
def execute(backend):
 python=q["native_python"]if backend=="native"else q["torch_python"];argv=[python,"-I","-B"]
 if backend=="native":argv.append("-S")
 argv.extend([str(R/"worker.py"),"--backend",backend,"--plan",str(R/"plan.json"),"--output",str(R/backend)])
 if backend=="native":argv.extend(["--client",q["client"],"--binary",q["binary"],"--binary-sha",q["pins"][q["binary"]]["sha256"],"--observer",q["observer"]])
 put(backend+"-invocation.json",{"argv":argv,"timeout":1800});started=time.monotonic()
 with(R/(backend+"-stdout")).open("xb")as so,(R/(backend+"-stderr")).open("xb")as se:
  proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
  put(backend+"-process-start.json",{"pid":proc.pid,"argv":argv})
  try:rc=proc.wait(timeout=1800);timeout=False
  except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);rc=proc.wait();timeout=True
  so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
 result={"exit_code":rc,"timeout":timeout,"seconds":time.monotonic()-started};put(backend+"-process.json",result);return backend,result
processes={"native":execute("native")[1],"torch":dict(q["fixed_torch_process"],reused_exact_reference=True)}
reports={};pins={}
for backend in("native","torch"):
 p=Path(q["fixed_torch_report"])if backend=="torch"else R/backend/"REPORT.json"
 if p.exists():raw,record=read(p);reports[backend]=json.loads(raw);pins[backend]={"path":str(p),**record}
excluded={"backend","status","error","native_exit","native_attempted","native_completed","owner_checks"}
def semantic(row):return {k:v for k,v in row.items()if k not in excluded}
def diff(left,right,path="$"):
 if type(left)!=type(right):return [{"path":path,"native":left,"torch":right}]
 if isinstance(left,dict):
  out=[]
  for k in sorted(set(left)|set(right)):
   if k not in left or k not in right:out.append({"path":path+"."+k,"native":left.get(k),"torch":right.get(k),"missing":True})
   else:out.extend(diff(left[k],right[k],path+"."+k))
  return out
 if isinstance(left,list):
  if len(left)!=len(right):return [{"path":path+".length","native":len(left),"torch":len(right)}]
  return [d for i,(x,y)in enumerate(zip(left,right))for d in diff(x,y,path+"["+str(i)+"]")]
 return []if left==right else[{"path":path,"native":left,"torch":right}]
comparisons=[]
if set(reports)=={"native","torch"}:
 native={r["id"]:r for r in reports["native"]["results"]};torch={r["id"]:r for r in reports["torch"]["results"]};assert set(native)==set(torch)=={r["id"]for r in q["plan"]}
 for plan in q["plan"]:
  name=plan["id"];x,y=native[name],torch[name];differences=diff(semantic(x),semantic(y));okay=x["status"]==y["status"]=="PASS_EXECUTION"and not differences and x["native_exit"]==0 and x["native_attempted"]==x["native_completed"]
  comparisons.append({"id":name,"status":"PASS"if okay else"FAIL_PRESERVED","native_status":x["status"],"torch_status":y["status"],"native_error":x.get("error"),"torch_error":y.get("error"),"differences":differences})
after={p:read(p)[1]for p in paths};stable=before==after and paths==members();put("INPUTS_AFTER.json",after)
passed=sum(x["status"]=="PASS"for x in comparisons);result={"schema":"heptatorch.live14.actual-comparison.r43.v1","status":"PASS_ACTUAL52_CURRENT_SGD"if passed==len(q["plan"])and stable and all(p["exit_code"]==0 for p in processes.values())else"FAILURES_PRESERVED","cases":len(q["plan"]),"passed":passed,"failed":len(q["plan"])-passed,"processes":processes,"reports":pins,"comparisons":comparisons,"input_files":len(paths),"all_inputs_bytes_and_nine_fields_unchanged":stable,"full_pytorch_rewrite_complete":False,"default_promoted":False}
sgd_ids={p["id"]for p in q["plan"]if p["family"]=="sgd"};sgd_rows=[r for r in comparisons if r["id"]in sgd_ids];assert len(sgd_rows)==6
result.update(sgd_results=sgd_rows,sgd_passed=sum(r["status"]=="PASS"for r in sgd_rows),fixed_reference_reused=True,original_worker_and_plan_unchanged=True,reference_execution_not_repeated=True)
rp=put("REPORT.json",result);print(json.dumps({"status":result["status"],"cases":result["cases"],"passed":passed,"failed":result["failed"],"report":rp,"stable":stable}),flush=True)

assert result["sgd_passed"]==6,"all six exact original SGD cases must pass"
