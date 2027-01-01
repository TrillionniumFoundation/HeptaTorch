#!/usr/bin/env python3
"""New legal fixed-Torch maximum/addcdiv intermediate reference, independent of original optimizer cohorts."""
import argparse,hashlib,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
PLAN_SHA="859608fd16bc74da4273de08d850755c0e5e4d7cd819d957af966a61813e7bc2"
MANIFEST_SHA="87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only original observation")
 need(p.read_bytes()==b,"complete original readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("site","manifest","plan","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.adam-lowprecision.actual-fixed-operations24.v1",status="FAIL",Torch_executed=False,HIA_VM_executed=False,native_HIA_executed=False,ordinary_valid_Half_BFloat16_values_only=True,damaged_Owner_or_wire=False,aggregate_cgroup_qualification=False,new_HIA_qualification=False,cases=[])
 bound=[]
 def read(p,sha):
  need(p.is_absolute()and p.is_file()and not p.is_symlink(),"absolute regular input");st=physical(p);b=p.read_bytes();need(physical(p)==st and pin(b)["sha256"]==sha,"complete fixed input");bound.append(dict(path=str(p),physical=st,content=pin(b)));return b
 try:
  mr=read(a.manifest,MANIFEST_SHA);manifest=json.loads(mr);pr=read(a.plan,PLAN_SHA);plan=json.loads(pr)
  need(plan["schema"]=="heptatorch.adam-lowprecision.fixed-operation-nan-boundaries.v1"and len(plan["cases"])==24 and [x["case"]for x in plan["cases"]]==list(range(24)),"all declared operation cases")
  def check_site():
   need({str(p.relative_to(a.site))for p in a.site.rglob("*")if p.is_file()}==set(manifest),"whole installed population")
   for n,w in manifest.items():
    p=a.site/n;st=p.stat();need(not p.is_symlink()and st.st_size==w["bytes"],"whole installed role")
    with p.open("rb")as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    need(h==w["sha256"]and p.stat()==st,"whole stable installed bytes")
   return dict(files=len(manifest),bytes=sum(x["bytes"]for x in manifest.values()),manifest=pin(mr))
  report["site_before"]=check_site()
  for n in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):os.environ[n]="1"
  os.environ["ATEN_CPU_CAPABILITY"]="avx2";sys.path.insert(0,str(a.site));import torch
  report["Torch_executed"]=True
  need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed actual Torch")
  torch.set_num_threads(1);torch.set_num_interop_threads(1);need(torch._C._get_cpu_capability()=="AVX2","actual AVX2")
  report["reference"]=dict(version=torch.__version__,git=torch.version.git_version,capability=torch._C._get_cpu_capability(),threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),plan=pin(pr))
  def make(words,dtype):return torch.frombuffer(bytearray(struct.pack("<"+"H"*len(words),*words)),dtype=torch.float16 if dtype==5 else torch.bfloat16)
  def snap(t):
   b=bytes(t.untyped_storage());return dict(dtype=5 if t.dtype==torch.float16 else 6,shape=list(t.shape),strides=list(t.stride()),version=t._version,storage_offset=t.storage_offset(),storage_words=list(struct.unpack("<"+"H"*(len(b)//2),b)),logical_bits=[int(x)&65535 for x in t.view(torch.int16).tolist()])
  for case in plan["cases"]:
   left,right,denom=[make(case[k],case["dtype"])for k in("left","right","denominator")];before=[snap(x)for x in(left,right,denom)]
   if case["operation"]=="maximum":value=torch.maximum(left,right)
   else:need(case["operation"]=="addcdiv_invalid","declared operator");value=torch.addcdiv(left,right,denom,value=case["value"])
   after=[snap(x)for x in(left,right,denom)];need(after==before,"ordinary out-of-place inputs preserved")
   row=dict(case=case["case"],spec=case,status="PASS_ACTUAL_FIXED_TORCH_OPERATION_ONLY",before=before,result=snap(value),after=after)
   report["cases"].append(row);put(a.output/("case-%02d.json"%case["case"]),enc(row))
  report["site_after"]=check_site();need(report["site_after"]==report["site_before"],"whole final installed identity")
  for x in bound:need(physical(Path(x["path"]))==x["physical"]and pin(Path(x["path"]).read_bytes())==x["content"],"whole inputs stable")
  report["input_bindings_before_after_equal"]=bound;report["status"]="PASS_ACTUAL_FIXED_TORCH_ALL24_INTERMEDIATE_OPERATIONS"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(completed_cases=len(report["cases"]),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=90,alarm=120,outer=150,AS=2147483648,nice=19))
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>90 or report["wall_seconds"]>120):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","completed_cases","CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
