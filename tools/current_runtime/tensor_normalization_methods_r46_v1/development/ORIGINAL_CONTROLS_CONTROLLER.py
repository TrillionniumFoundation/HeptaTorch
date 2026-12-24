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

import math,subprocess,struct,time
O=Path(q["output"]);need(not O.exists(),"fresh tensor method controls");O.mkdir(parents=True)
native=q["native"];bind(native["path"],native)
for name,p in q["client_pins"].items():bind(Path(q["client"])/name,p)
bind(q["owner"]["path"],q["owner"]);interpreter=Path(q["torch_python"]);bind(interpreter.resolve(strict=True))
cases=[]
layouts=[([],0),([],-1),([5],0),([5],-1),([2,3],0),([2,3],1),([2,3],-1),([2,2,3],0),([2,2,3],1),([2,2,3],-1),([2,1,2,3],2),([2,1,2,3],-1),([0,3],0),([0,3],1),([2,0,3],1),([2,1,3],1)]
values=[-8.,-3.,-1.,0.,.25,1.,3.,8.];seeds=[1.,-.5,.25,2.,-1.,.125,.75,-2.]
for operation in ("softmax","log_softmax"):
 for dtype in ("float32","float64"):
  fmt="f" if dtype=="float32" else "d"
  for i,(shape,dim) in enumerate(layouts):
   n=math.prod(shape)
   for mode in ("plain","tracked","no_grad"):
    cases.append({"id":operation+"-"+dtype+"-shape"+str(i)+"-"+mode,"operation":operation,"dtype":dtype,"shape":shape,"dim":dim,"mode":mode,"explicit_dtype":i%2==1,"input_raw":struct.pack("<"+str(n)+fmt,*[values[j%len(values)] for j in range(n)]).hex(),"seed_raw":struct.pack("<"+str(n)+fmt,*[seeds[j%len(seeds)] for j in range(n)]).hex(),"expectation":"return"})
  for dim in (-3,2):
   cases.append({"id":operation+"-"+dtype+"-invalid-dim"+str(dim),"operation":operation,"dtype":dtype,"shape":[2,3],"dim":dim,"mode":"plain","explicit_dtype":False,"input_raw":struct.pack("<6"+fmt,*values[:6]).hex(),"seed_raw":struct.pack("<6"+fmt,*seeds[:6]).hex(),"expectation":"IndexError"})
need(len(cases)==200,"fixed200")
plan={"schema":"heptatorch.tensor-normalization-methods.fixed200.r46.v1","cases":cases,"owner":q["owner"],"torch_git":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","numerical_tolerances":{"torch.float32":{"atol":1e-6,"rtol":2e-5},"torch.float64":{"atol":2e-12,"rtol":2e-11}},"scope":"Contiguous CPU F32/F64 rank0..4; explicit int axis; same-dtype keyword or omitted; plain/tracked/no_grad; empty axes; two invalid dimensions per dtype/operation. Full dtype/layout/device, overload messages, named dimensions and higher derivatives are not qualified."}
pp=O/"PLAN.json";wp=O/"WORKER.py"
for p,b in ((pp,enc(plan)),(wp,q["worker"].encode())):
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 bind(p)
env=os.environ.copy();env.pop("ATEN_CPU_CAPABILITY",None);env["OMP_NUM_THREADS"]="1";env["MKL_NUM_THREADS"]="1"
processes=[]
for backend,python,flags in (("torch",str(interpreter),["-I","-B"]),("native","/usr/bin/python3",["-I","-B","-S"])):
 cmd=[python,*flags,str(wp),"--backend",backend,"--plan",str(pp),"--output",str(O/backend),"--client",q["client"],"--native",native["path"],"--expected",native["sha256"]];start=time.monotonic()
 with (O/(backend+".stdout")).open("xb") as out,(O/(backend+".stderr")).open("xb") as err:p=subprocess.run(cmd,stdout=out,stderr=err,env=env,timeout=420)
 processes.append({"argv":cmd,"exit_code":p.returncode,"seconds":time.monotonic()-start,"stdout":pin(bind(O/(backend+".stdout"))),"stderr":pin(bind(O/(backend+".stderr"))),"stdout_EOF":True,"stderr_EOF":True})
 need((O/backend/"REPORT.json").exists(),"complete backend report")
 reports=json.loads(bind(O/backend/"REPORT.json"));need([r["id"] for r in reports["cases"]]==[c["id"] for c in cases],"unchanged complete case population")
for p,v in list(watch.items()):need(read(p)[1]==v,"whole original inputs unchanged")
A=json.loads(read(O/"torch/REPORT.json")[0]);B=json.loads(read(O/"native/REPORT.json")[0])
need(A["observed"]==200 and processes[0]["exit_code"]==0,"real Torch complete200")
for c,r in zip(cases,A["cases"]):
 ob=r["observation"];need(ob["operation"]["kind"]==("return" if c["expectation"]=="return" else "raise"),"frozen Torch scenario result")
 if c["expectation"]=="IndexError":need(ob["operation"]["error"]["type"]=="IndexError","real dimension error")
 if c["mode"]=="tracked" and c["expectation"]=="return":need(ob["backward"]["kind"]=="return","real Torch backward")
report={"schema":"heptatorch.tensor-normalization-methods.baseline.r46.v1","status":"FIXED_ORACLE_AND_BASELINE_COMPLETE","cases":200,"torch_observed":A["observed"],"native_observed":B["observed"],"missing_methods":sum(r.get("observation",{}).get("operation",{}).get("error",{}).get("type")=="AttributeError" for r in B["cases"]),"owner_and_fresh_replay":sum(r.get("audit")is True and r.get("owner",{}).get("only_descriptor_pages_remain")is True and r.get("replay",{}).get("all_wire_bytes_equal")is True for r in B["cases"]),"plan":{"path":str(pp),**pin(read(pp)[0])},"worker":{"path":str(wp),**pin(read(wp)[0])},"torch":{"path":str(O/"torch/REPORT.json"),**pin(read(O/"torch/REPORT.json")[0])},"baseline":{"path":str(O/"native/REPORT.json"),**pin(read(O/"native/REPORT.json")[0])},"processes":processes,"original_inputs":watch,"candidate_source_created":False}
p=O/"REPORT.json";b=enc(report);p.write_bytes(b);need(read(p)[0]==b,"whole baseline report")
print(json.dumps({"report":{"path":str(p),**pin(b)},"cases":200,"torch_observed":report["torch_observed"],"native_observed":report["native_observed"],"missing_methods":report["missing_methods"],"owner_and_fresh_replay":report["owner_and_fresh_replay"],"plan":report["plan"],"worker":report["worker"],"torch":report["torch"],"baseline":report["baseline"]},sort_keys=True))
