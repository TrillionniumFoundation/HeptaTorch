import hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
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

import concurrent.futures,copy,subprocess,time,traceback
O=Path(q["output"]);need(not O.exists(),"fresh original regression");O.mkdir(parents=True)
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole output readback");return{"path":str(p),**pin(b)}
put("CONTROLLER.py",q["controller"].encode());put("REQUEST.json",enc(q))
P=json.loads(bind(q["source"]["path"],q["source"]));B=json.loads(bind(q["cold"]["path"],q["cold"]))
need(P["functions"]==4069 and P["unit_count"]==43 and P["whole61_to60_inverse"]and P["client14_unchanged"],"complete actual source61 and client14")
need(B["status"]=="PASS_COLD"and B["functions"]==4069 and B["units"]==43 and B["native_processes"]==44 and B["all14_limits_unchanged"]and not B["objects_reused"],"actual44 cold")
for root,want in((Path(P["candidate"]),P["after"]),(Path(P["client14"]),P["client_after"])):
 need(members(root)==sorted(want),"whole source/client membership")
 for name,p in want.items():bind(root/name,p)
native=B["native"];bind(native["path"],native);build=json.loads(bind(B["build"]["path"],B["build"]));need(len(build["processes"])==44 and len(build["units"])==43,"original build process count")
D=Path(native["path"]).parent
for process in build["processes"]:
 n=process["name"];need(process["started"]and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]and process["stderr_bytes"]==0,"whole compiler/link receipt")
 inp=D/("link.request.bin"if n=="link"else n+".hepta");out=Path(native["path"])if n=="link"else D/(n+".o")
 bind(inp,{"bytes":process["input_bytes"],"sha256":process["input_sha256"]});bind(out,{"bytes":process["stdout_bytes"],"sha256":process["stdout_sha256"]})
 bind(D/(n+".stderr"),{"bytes":process["stderr_bytes"],"sha256":process["stderr_sha256"]})
C=json.loads(bind(q["contract"]["path"],q["contract"]))
N={k:native[k]for k in("bytes","sha256")};tasks={};bindings={}
scalar=json.loads(bind(q["scalar_seed"]["path"],q["scalar_seed"]));old=copy.deepcopy(scalar)
scalar.update(output=str(O/"scalar64"),image=native["path"],expected=native["sha256"],client=P["client14"],source_proof=q["source"],cold_report=q["cold"])
inverse=copy.deepcopy(scalar)
fields=("output","image","expected","client","source_proof","cold_report")
for k in fields:inverse[k]=old[k]
need(inverse==old and len(scalar["plan"]["cases"])==64,"complete scalar64 inverse and fixed population")
put("bound-tests/scalar64/CONTROLLER.py",scalar["controller"].encode());put("bound-tests/scalar64/REQUEST.json",enc(scalar))
tasks["scalar64"]={"argv":[sys.executable,"-I","-B","-S",str(O/"bound-tests/scalar64/CONTROLLER.py")],"stdin":enc(scalar)}
bindings["scalar64"]={"whole_request_inverse":True,"whole_worker_controller_plan_unchanged":True,"binding_fields":fields,"seed":q["scalar_seed"]}
for name in ("training","composition"):
 spec=C["tests"][name];seed=Path(q["training_seed"])/name;ib=bind(seed/"INPUTS.json",spec["inputs"]);idx=json.loads(ib)
 need(set(idx["files"])=={"run.py","worker.py","EXPECTED.json","PLAN.json"},"complete original test index")
 raw={n:bind(seed/n,p)for n,p in idx["files"].items()};plan=json.loads(raw["PLAN.json"]);expected=json.loads(raw["EXPECTED.json"])
 oldplan=copy.deepcopy(plan);oldexpected=copy.deepcopy(expected);plan["native"]=N;expected.update(native=N,client14=P["client_after"])
 inverse=copy.deepcopy(plan);inverse["native"]=oldplan["native"];need(inverse==oldplan,"whole fixed plan inverse")
 inverse=copy.deepcopy(expected);inverse.update(native=oldexpected["native"],client14=oldexpected["client14"]);need(inverse==oldexpected,"whole expected inverse")
 updated=dict(raw);updated.update({"PLAN.json":enc(plan),"EXPECTED.json":enc(expected)})
 newidx=copy.deepcopy(idx);newidx["files"]={n:pin(b)for n,b in updated.items()}
 for n,b in updated.items():put("bound-tests/"+name+"/"+n,b)
 index=put("bound-tests/"+name+"/INPUTS.json",enc(newidx))
 tasks[name]={"argv":[sys.executable,"-I","-B","-S",str(O/"bound-tests"/name/"run.py"),"--native",native["path"],"--client14",P["client14"],"--torch-python",old["torch_python"],"--torch-source",old["torch_source"],"--output",str(O/name),"--inputs-sha256",index["sha256"]],"stdin":None}
 bindings[name]={"whole_plan_inverse":True,"whole_expected_inverse":True,"whole_run_worker_unchanged":True,"original_inputs":spec["inputs"],"new_inputs":index,"run":pin(raw["run.py"]),"worker":pin(raw["worker.py"])}
put("BINDINGS.json",enc(bindings))
def run(name):
 t=tasks[name];started=time.monotonic();p=subprocess.run(t["argv"],input=t["stdin"],capture_output=True,timeout=600)
 proc={"argv":t["argv"],"exit_code":p.returncode,"seconds":time.monotonic()-started,"stdout":put("processes/"+name+".stdout",p.stdout),"stderr":put("processes/"+name+".stderr",p.stderr),"stdout_EOF":True,"stderr_EOF":True}
 put("processes/"+name+".json",enc(proc));rp=O/name/"REPORT.json";r=json.loads(bind(rp))if rp.exists()else{}
 if name=="scalar64":
  passed=p.returncode==0 and r.get("status")=="PASS_SGD_SCALAR64_EXACT_TORCH_AND_OWNER"and r.get("passed")==r.get("total")==64 and r.get("full_owner_qualification")is True and {k:r.get("image",{}).get(k)for k in("bytes","sha256")}==N
 else:
  spec=C["tests"][name];passed=p.returncode==0 and r.get("status")==spec["status"]and r.get("cases")==r.get("passed")==spec["cases"]and r.get("native")==N and r.get("all_bound_bytes_and9_unchanged")is True and r.get("fresh_native_wire_replays")==spec["replays"]and r.get("numerical_fields")==spec["numerical_fields"]
  if name=="training":passed=passed and r.get("actual_forward_backward")is True and r.get("gradient_assignment_used")is False and r.get("native_owner_audits")==208
 return name,{"passed":bool(passed),"process":proc,"report":{"path":str(rp),**pin(bind(rp))}if rp.exists()else None,"summary":{k:r[k]for k in("status","cases","passed","total","maximum_absolute_difference","numerical_fields","native_owner_audits","fresh_native_wire_replays","full_owner_qualification","errors")if k in r}}
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:results=dict(ex.map(run,("scalar64","training","composition")))
for path,v in list(watch.items()):need(read(path)[1]==v,"all physical inputs unchanged")
result={"schema":"heptatorch.complex-sum.original-regressions.r46.v1","status":"PASS_ORIGINAL64_8_52"if all(r["passed"]for r in results.values())else"FAIL_PRESERVED","source":q["source"],"cold":q["cold"],"image":native,"results":results,"all44_cold_processes_verified":True,"all_bound_bytes_and9_unchanged":True,"full_pytorch_rewrite_complete":False}
ref=put("REPORT.json",enc(result));put("ALL_INPUTS.json",enc(watch))
print(json.dumps({"status":result["status"],"report":ref,"results":results},sort_keys=True));sys.exit(0 if result["status"].startswith("PASS")else 1)
