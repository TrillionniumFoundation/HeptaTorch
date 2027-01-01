#!/usr/bin/env python3
"""Actual fixed-wheel SGD observations for the exact predeclared lowp public fixtures."""
import argparse,hashlib,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("site","manifest","cases","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 mr=a.manifest.read_bytes();need(pin(mr)["sha256"]=="87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352","fixed complete installed manifest");manifest=json.loads(mr)
 cr=a.cases.read_bytes();need(pin(cr)["sha256"]=="336cafe7de2197d1eeaf5c922a9c65c116da813a868f65ad2513304b4e80f28e","fixed complete12 overlap cases");cases=json.loads(cr)
 def check_site():
  need({str(p.relative_to(a.site))for p in a.site.rglob("*")if p.is_file()}==set(manifest),"complete installed path population")
  for name,want in manifest.items():
   p=a.site/name;st=p.stat();need(not p.is_symlink()and st.st_size==want["bytes"],"regular installed role")
   with p.open("rb")as f:sha=hashlib.file_digest(f,"sha256").hexdigest()
   need(sha==want["sha256"]and p.stat()==st,"whole stable installed bytes")
  return dict(files=len(manifest),bytes=sum(x["bytes"]for x in manifest.values()),manifest=pin(mr))
 report=dict(schema="heptatorch.lowprecision-SGD.actual-Torch-overlap12.v1",status="FAIL",Torch_executed=False,source_VM_executed=False,native_HIA_executed=False,new_qualification=False,cases=[])
 try:
  report["site_before"]=check_site()
  for name in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):os.environ[name]="1"
  os.environ["ATEN_CPU_CAPABILITY"]="avx2";sys.path.insert(0,str(a.site))
  import torch
  report["Torch_executed"]=True;need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed actual Torch")
  torch.set_num_threads(1);torch.set_num_interop_threads(1);need(torch._C._get_cpu_capability()=="AVX2","actual AVX2")
  need(pin((a.site/"torch/optim/sgd.py").read_bytes())["git_blob_sha"]=="14309b8f188925ade35e108ac316b1ef84aa931a","actual optimizer complete source matches target and wheel source")
  report["reference"]=dict(torch=torch.__version__,git=torch.version.git_version,capability=torch._C._get_cpu_capability(),threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),python=sys.version,executable=sys.executable,case_file=pin(cr))
  def words(t):return t.detach().contiguous().view(torch.uint16).reshape(-1).tolist()
  def snapshot(t):
   if t is None:return None
   n=t.untyped_storage().nbytes()//2
   raw=t.detach().as_strided((n,),(1,),0).view(torch.uint16).tolist()if n else[]
   return dict(dtype=5 if t.dtype==torch.float16 else 6,rank=t.dim(),shape=list(t.shape),strides=list(t.stride()),count=t.numel(),version=t._version,logical_bits=words(t),storage_words=raw,storage_nbytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset(),is_leaf=t.is_leaf,requires_grad=t.requires_grad)
  def construct(case):
   td=torch.float16 if case["dtype"]==5 else torch.bfloat16;ts={}
   for role in("parameter","gradient"):
    w=case[role]["storage_bits"];flat=torch.frombuffer(bytearray(struct.pack("<"+"H"*len(w),*w)),dtype=td).clone()if w else torch.empty((0,),dtype=td)
    ts[role]=torch.as_strided(flat,case["shape"],case[role]["strides"])
   p=torch.nn.Parameter(ts["parameter"],requires_grad=True);g=ts["gradient"]
   need(words(p)==case["parameter"]["logical_bits"]and words(g)==case["gradient"]["logical_bits"],"whole raw fixture values")
   need(list(p.stride())==case["parameter"]["strides"]and list(g.stride())==case["gradient"]["strides"]and p._version==g._version==0,"exact fixture layout and initial versions")
   return p,g
  def options(label):
   v=cases["configs"][label];d=[struct.unpack("<d",x.to_bytes(8,"little"))[0]for x in v[:4]]
   return dict(lr=d[0],momentum=d[1],dampening=d[2],weight_decay=d[3],nesterov=bool(v[4]),maximize=bool(v[5]),foreach=False,fused=False,differentiable=False)
  for case in cases["cases"]:
   item=dict(case=case["case"],spec=case,observations=[]);report["cases"].append(item)
   p,g=construct(case);p.grad=g;opt=torch.optim.SGD([p],**options("overlap"));buf=None
   if case["momentum"]is not None:
    td=torch.float16 if case["dtype"]==5 else torch.bfloat16;w=case["momentum"]["storage_bits"]
    flat=torch.frombuffer(bytearray(struct.pack("<"+"H"*len(w),*w)),dtype=td).clone()
    buf=torch.as_strided(flat,case["shape"],case["momentum"]["strides"])
    need(words(buf)==case["momentum"]["logical_bits"]and buf._version==0,"exact existing momentum fixture")
    opt.state[p]={"momentum_buffer":buf}
   item["initial"]=dict(parameter=snapshot(p),gradient=snapshot(g),momentum=snapshot(buf))
   original_buffer=buf
   for label in("first-error","second-error"):
    before=dict(parameter=snapshot(p),gradient=snapshot(g),momentum=snapshot(opt.state.get(p,{}).get("momentum_buffer")));error=None
    try:opt.step()
    except Exception as e:error=dict(type=type(e).__name__,message=str(e))
    buf=opt.state.get(p,{}).get("momentum_buffer")
    item["observations"].append(dict(label=label,before=before,parameter=snapshot(p),gradient=snapshot(g),momentum=snapshot(buf),exception=error,existing_buffer_identity_retained=(buf is original_buffer),gradient_identity_retained=p.grad is g,state_present=p in opt.state,optimizer_state_keys=sorted(opt.state.get(p,{}))))
    need(error is not None and error["type"]=="RuntimeError"and"more than one element"in error["message"],"actual precise internal-overlap exception")
    need(buf is original_buffer and p.grad is g,"existing object identities or absent new buffer preserved")
   need(len(item["observations"])==2,"both successive actual errors and complete state snapshots")
  need(len(report["cases"])==12,"complete12");report["site_after"]=check_site();need(report["site_after"]==report["site_before"]and a.cases.read_bytes()==cr,"whole final fixed inputs")
  report["status"]="PASS_ACTUAL_FIXED_TORCH_ALL12_LOWP_OVERLAP_STATES_ONLY"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=90,wall=120,AS=2147483648,nice=19));raw=enc(report);(a.output/"REPORT.json").write_bytes(raw)
 print(json.dumps(dict(status=report["status"],cases=len(report["cases"]),report=pin(raw),failure=report.get("failure"),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())

