#!/usr/bin/env python3
"""Actual fixed installed Torch oracle for legal duplicate SGD public parameters."""
import argparse,ast,hashlib,importlib.util,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
PLAN=(64488,"cce711edbd83e40ad6cdee26db5f0d70bdf87b516a141770ca18ecafe2fc093e")
MANIFEST="87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352"
SCENARIO=(6371,"fcb690a3640f45f142e7d35c3c1e39f0a6191421f0cc3eee5caa3a08cf956184")
UPSTREAM={"torch/optim/optimizer.py":"4b0ecf48fa034f60e6ac1e5055846bbc907ec63c2f174b1bb81472354593075b","torch/optim/sgd.py":"a187e9eded4e5b6ac269b8000fe18688b84a8bad53be9daa670f73ab5456fd08"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only result")
 need(p.read_bytes()==b,"whole result readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in("site","manifest","plan","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)));signal.alarm(120)
 start,cpu=time.monotonic(),time.process_time();deadline=start+120;watched=[]
 report=dict(schema="heptatorch.sgd-duplicate.actual-fixed-torch26.v1",status="FAIL",Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,ordinary_valid_inputs_only=True,damaged_Owner_or_malformed_wire_tests=False,cases=[])
 def read(p,want=None):
  st=physical(p);b=p.read_bytes();need(st==physical(p),"complete stable input")
  if want:need((len(b),pin(b)["sha256"])==want,"fixed input")
  watched.append(dict(path=str(p),physical=st,content=pin(b)));return b
 def guard():
  need(time.monotonic()<deadline,"original120 wall budget")
 try:
  mr=read(a.manifest);need(pin(mr)["sha256"]==MANIFEST,"fixed complete installed site");M=json.loads(mr)
  pr=read(a.plan,PLAN);plan=json.loads(pr);need(plan["total_cases"]==26 and plan["total_stages"]==261,"complete predeclared26/261")
  sfile=Path(__file__).with_name("SCENARIO_PUBLIC_SGD26.v1.py");sr=read(sfile,SCENARIO)
  sp=importlib.util.spec_from_file_location("sgd_duplicate_scenario",sfile);D=importlib.util.module_from_spec(sp);sp.loader.exec_module(D)
  def check_site():
   need({str(p.relative_to(a.site))for p in a.site.rglob("*")if p.is_file()}==set(M),"whole installed path population")
   for name,want in M.items():
    p=a.site/name;st=physical(p);need(not p.is_symlink()and st["st_size"]==want["bytes"],"whole ordinary installed role")
    with p.open("rb")as f:sha=hashlib.file_digest(f,"sha256").hexdigest()
    need(sha==want["sha256"]and physical(p)==st,"whole installed body")
   return dict(files=len(M),bytes=sum(v["bytes"]for v in M.values()),manifest=pin(mr))
  report["site_before"]=check_site();report["upstream_installed_source_equal"]={}
  for n,sha in UPSTREAM.items():
   b=read(a.site/n);need(pin(b)["sha256"]==sha,"whole installed/upstream SGD source exactly equal");put(a.output/"fixed-source"/n,b);report["upstream_installed_source_equal"][n]=pin(b)
  for n in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):os.environ[n]="1"
  os.environ["ATEN_CPU_CAPABILITY"]="avx2";sys.path.insert(0,str(a.site))
  import torch
  need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed actual installed Torch version");torch.set_num_threads(1);torch.set_num_interop_threads(1)
  need(torch._C._get_cpu_capability()=="AVX2","fixed actual AVX2")
  report["Torch_executed"]=True;report["reference"]=dict(version=torch.__version__,git=torch.version.git_version,capability=torch._C._get_cpu_capability(),threads=torch.get_num_threads(),interop=torch.get_num_interop_threads(),python=sys.version,executable=sys.executable)
  dtype={0:torch.float32,4:torch.float64,5:torch.float16,6:torch.bfloat16};width={0:4,4:8,5:2,6:2};fmt={0:"I",4:"Q",5:"H",6:"H"}
  class Adapter:
   def __init__(self,spec):self.spec=spec
   def guard(self):guard()
   def construct(self,spec,role,second):
    code=spec["dtype"];x=spec[role];words=list(x["storage_bits"])
    if second:words=[w^(1<<(8*width[code]-1))for w in words]
    raw=struct.pack("<"+fmt[code]*len(words),*words)
    flat=torch.frombuffer(bytearray(raw),dtype=dtype[code])if raw else torch.empty((0,),dtype=dtype[code])
    t=flat.as_strided(tuple(spec["shape"]),tuple(x["strides"]),x["storage_offset"]).detach()
    if role=="parameter":t.requires_grad_(True)
    return t
   def optimizer(self,groups):return torch.optim.SGD(groups)
   def snapshot(self,t):
    guard()
    if t is None:return None
    code=next(c for c,d in dtype.items()if t.dtype==d);w=width[code];raw=bytes(t.untyped_storage());need(len(raw)%w==0,"whole Torch storage extent")
    view={0:torch.int32,4:torch.int64,5:torch.int16,6:torch.int16}[code];mask=(1<<(8*w))-1
    logical=[int(x)&mask for x in t.detach().contiguous().view(view).reshape(-1).tolist()]
    return dict(dtype=code,rank=t.dim(),shape=list(t.shape),strides=list(t.stride()),count=t.numel(),version=t._version,logical_bits=logical,storage_words=list(struct.unpack("<"+fmt[code]*(len(raw)//w),raw)),storage_nbytes=len(raw),storage_offset=t.storage_offset(),is_leaf=t.is_leaf,requires_grad=t.requires_grad)
   def action_begin(self,call,optimizer,current,reverse):pass
   def action_end(self,call):pass
   def observe(self,value):pass
   def audit(self,label):pass
  for spec in plan["cases"]:
   guard();row=dict(case=spec["case"],spec=spec,status="FAIL");report["cases"].append(row)
   try:D.run(spec,Adapter(spec),row);row["status"]="PASS_ACTUAL_FIXED_TORCH_PUBLIC_SGD_LIFECYCLE"
   except BaseException as e:row["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   put(a.output/("case-%02d.json"%spec["case"]),enc(row));print(json.dumps(dict(case=spec["case"],status=row["status"],phase=row.get("phase"),stages=len(row.get("stages",[])),failure=row.get("failure"))),flush=True)
  report["site_after"]=check_site();need(report["site_after"]==report["site_before"],"whole installed population and hashes unchanged")
  for x in watched:need(physical(Path(x["path"]))==x["physical"]and pin(Path(x["path"]).read_bytes())==x["content"],"complete watched inputs unchanged")
  report["complete_inputs_before_after_equal"]=watched;report["completed_cases"]=len(report["cases"]);report["passed_cases"]=sum(x["status"].startswith("PASS_")for x in report["cases"]);report["completed_stages"]=sum(len(x.get("stages",[]))for x in report["cases"])
  need(report["completed_cases"]==report["passed_cases"]==26 and report["completed_stages"]==261,"whole26/261 actual Torch");report["status"]="PASS_ACTUAL_FIXED_TORCH_SGD26_ALL261"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=90,wall_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19),aggregate_cgroup_qualification=False)
 if report["CPU_seconds"]>90 or report["wall_seconds"]>120:report["status_before_resource_check"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","completed_cases","passed_cases","completed_stages","CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"]=="PASS_ACTUAL_FIXED_TORCH_SGD26_ALL261"else 1
if __name__=="__main__":raise SystemExit(main())

