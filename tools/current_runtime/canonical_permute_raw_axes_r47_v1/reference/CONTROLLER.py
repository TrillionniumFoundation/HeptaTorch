#!/usr/bin/env python3
"""Independent fixed-Torch saved view parameter semantics; outside the frozen3043 population."""
import pathlib,sys,json,hashlib,struct,math,runpy,operator,warnings,os,traceback
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=pathlib.Path(e["path"]);s=p.lstat();need(p.is_file()and not p.is_symlink()and s.st_nlink==1,"regular exact input")
 b=p.read_bytes();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete input "+str(p));return b
raw=sys.stdin.buffer.read();q=json.loads(raw);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(name,x):
 b=x if isinstance(x,bytes)else enc(x);p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"complete output")
 return {"path":str(p),**pin(b)}
put("REQUEST.raw.json",raw);put("CONTROLLER.py",q["code"].encode());read(q["controller"]);plan=json.loads(read(q["plan"]))
read(q["original680"])
for e in q["official_source_files"]:read(e)
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"explicit unchanged Python isolation")
read(q["python"]);need(pathlib.Path(sys.executable)==pathlib.Path(q["python"]["path"]),"fixed reference executable")
for e in q["original_request"]["inputs"].values():read(e)
oq=q["original_request"];need(pathlib.Path.cwd()==pathlib.Path(oq["reference_repository"]),"original reference cwd")
sys.path.insert(0,oq["site_packages"]);sys.path.insert(0,oq["expecttest_root"])
platform_probes=[]
def audit(event,args):
 if event=="subprocess.Popen"and args[0]=="uname"and list(args[1])==["uname","-p"]and args[2]is None and args[3]is None and not platform_probes:
  import shutil
  p=pathlib.Path(shutil.which("uname")).resolve();need({"path":str(p),**pin(p.read_bytes())}==oq["platform_probe"],"fixed platform probe")
  platform_probes.append({"executable":str(p),"argv":list(args[1]),"file":pin(p.read_bytes())});return
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
  raise RuntimeError("reference numerical task forbids native children and network")
sys.addaudithook(audit)
oldargv=sys.argv
try:
 sys.argv=[oq["inputs"]["oracle"]["path"],oq["native"]["path"],str(O/"oracle-refusal.json"),oq["inputs"]["oracle_lock"]["path"]]
 oracle=runpy.run_path(oq["inputs"]["oracle"]["path"],run_name="remaining_dtype_original_provenance_only")
finally:sys.argv=oldargv
need(oracle["PROVENANCE"]["status"]=="PASS"and len(oracle["CHECKS"])==11 and all(oracle["CHECKS"].values())and oracle["ROWS"]==[],"eleven unchanged original predicates")
torch=oracle["torch"]
need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed actual wheel")
need(torch.get_num_threads()==1 and torch.backends.cpu.get_cpu_capability()=="AVX2","original single-thread AVX2")
torch.set_num_interop_threads(1)
need(torch.get_num_interop_threads()==1,"explicit single interop thread")

read(q["original_cast_reference_controller"])
def value(v):
 if v is None or type(v)in(bool,int,str):return v
 if isinstance(v,(tuple,list)):return [value(x)for x in v]
 return {"type":type(v).__module__+"."+type(v).__qualname__,"repr":repr(v)}
def err(e):return {"type":type(e).__name__,"message":str(e)}
def metadata(fn):
 out={"type":type(fn).__name__,"name":fn.name(),"saved_names":sorted(n for n in dir(fn)if n.startswith("_saved_")),"saved":{}}
 for n in out["saved_names"]:
  try:out["saved"][n]={"kind":"value","value":value(getattr(fn,n))}
  except Exception as e:out["saved"][n]={"kind":"error","error":err(e)}
 return out
cases=[]
for rank in(0,1,2,5,6,64):
 shape=[1]*rank
 if rank==2:shape=[2,3]
 if rank==5:shape=[2,1,3,1,2]
 positive=list(reversed(range(rank)))
 for variant,axes in(("positive",positive),("negative",[a-rank for a in positive]),("mixed",[a-rank if i%2 else a for i,a in enumerate(positive)])):
  cases.append({"kind":"permute","rank":rank,"shape":shape,"variant":variant,"axes":axes})
for rank in(0,1,2,5,64):
 shape=[1]*rank
 if rank==2:shape=[2,3]
 pairs=[(0,0),(-1,-1)]
 if rank>1:pairs.extend([(0,rank-1),(-rank,-1),(0,-1),(-1,-rank)])
 for a,b in pairs:cases.append({"kind":"transpose","rank":rank,"shape":shape,"dim0":a,"dim1":b})
for base_offset in(0,4):
 for empty in(False,True):
  for mode,offset in(("omitted",None),("none",None),("zero",0),("nonzero",5),("large_empty",2147483648)):
   if mode=="large_empty"and not empty:continue
   cases.append({"kind":"as_strided","base_offset":base_offset,"shape":[0 if empty else 2],"strides":[1],"offset_mode":mode,"offset":offset})
put("PLAN.json",{"scope":"Separate saved-parameter research; not part of frozen3043","cases":cases})
rows=[]
for case_id,c in enumerate(cases):
 row={"case_id":case_id,"case":c}
 try:
  if c["kind"]in("permute","transpose"):
   x=torch.ones(tuple(c["shape"]),dtype=torch.float32,requires_grad=True)
   y=x.permute(tuple(c["axes"]))if c["kind"]=="permute"else x.transpose(c["dim0"],c["dim1"])
  else:
   root=torch.ones((16,),dtype=torch.float32,requires_grad=True)
   x=root.as_strided((4,),(1,),c["base_offset"])
   if c["offset_mode"]=="omitted":y=x.as_strided(tuple(c["shape"]),tuple(c["strides"]))
   else:y=x.as_strided(tuple(c["shape"]),tuple(c["strides"]),c["offset"])
  fn=y.grad_fn
  row.update(kind="value",resolved_storage_offset=y.storage_offset(),before=metadata(fn))
  try:y.backward(torch.ones_like(y));row["backward"]={"kind":"value"}
  except Exception as e:row["backward"]={"kind":"error","error":err(e)}
  row["after_backward"]=metadata(fn)
  del y
  row["after_output_reference_deleted"]=metadata(fn)
 except Exception as e:row.update(kind="error",error=err(e))
 rows.append(row)
observations=put("OBSERVATIONS.json",rows)
R={"schema":"heptatorch.saved-view-parameter-research.r47.v1","status":"COMPLETE_FIXED_TORCH_SEMANTIC_OBSERVATIONS_ONLY","calls":len(rows),"controller":q["controller"],"original_cast_reference_controller":q["original_cast_reference_controller"],"original3043_plan":q["plan"],"part_of_original3043":False,"original3043_passes_added":0,"python":q["python"],"torch":{"version":torch.__version__,"git":torch.version.git_version},"eleven_checks":oracle["CHECKS"],"provenance":oracle["PROVENANCE"],"cpu":{"capability":torch.backends.cpu.get_cpu_capability(),"num_threads":torch.get_num_threads(),"interop_threads":torch.get_num_interop_threads()},"observations":observations,"native_executed":False,"platform_probes":platform_probes,"environment":{k:os.environ.get(k)for k in q["required_environment"]}}
for e in oq["inputs"].values():read(e)
rp=put("REPORT.json",R)
print(json.dumps({"status":R["status"],"report":rp,"observations":observations,"calls":len(rows)},sort_keys=True),flush=True)
