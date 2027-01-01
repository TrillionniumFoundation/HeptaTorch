#!/usr/bin/env python3
"""Actual fixed-wheel ordinary tensor intermediates at scalar/vector lane boundaries."""
import argparse,hashlib,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
MANIFEST_SHA="87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352"
PLAN_SHA="5deadab2701d86dffc407c8212668357bbd0b359a029a621ad63a1069d120a18"
CASES_SHA="6df8c0547cedd5eaa084c1fc18fc61c8a8d2fe7ddbc4d107a43c6b811230707d"
REFERENCE_SHA="7aa3c2caf8d010e6d2a8288f8f7811cd330cf2c2e78c187d793fd8af7f1b296a"
HEADERS=("c10/util/BFloat16.h","c10/util/BFloat16-inl.h","torch/headeronly/util/BFloat16.h","ATen/cpu/vec/vec256/vec256_bfloat16.h","ATen/cpu/vec/vec256/vec256_16bit_float.h","ATen/native/cpu/Loops.h")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in("site","manifest","plan","cases","reference","output"):ap.add_argument("--"+name,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.lowprecision-sgd.actual-materialized-intermediates.v1",status="FAIL",Torch_executed=False,HIA_VM_executed=False,native_HIA_executed=False,ordinary_valid_tensors_only=True,damaged_Owner_tests=False,malformed_wire_tests=False,aggregate_cgroup_qualification=False,new_qualification=False,system_dynamic_library_closure_claimed=False,cases=[],fixed_source_files=[])
 bound=[]
 def read(p,sha):
  need(p.is_absolute()and not p.is_symlink(),"absolute regular input");st=physical(p);raw=p.read_bytes();need(physical(p)==st and pin(raw)["sha256"]==sha,"whole stable fixed input "+str(p));bound.append(dict(path=str(p),physical=st,content=pin(raw)));return raw
 try:
  mr=read(a.manifest,MANIFEST_SHA);manifest=json.loads(mr);plr=read(a.plan,PLAN_SHA);plan=json.loads(plr);cr=read(a.cases,CASES_SHA);spec=json.loads(cr);rr=read(a.reference,REFERENCE_SHA);reference=json.loads(rr)
  need(reference["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL20_SGD_FIXTURES_ONLY"and len(reference["cases"])==20,"actual fixed all20 reference")
  def check_site():
   need({str(p.relative_to(a.site))for p in a.site.rglob("*")if p.is_file()}==set(manifest),"complete installed path population")
   for name,want in manifest.items():
    p=a.site/name;st=p.stat();need(not p.is_symlink()and st.st_size==want["bytes"],"regular installed role")
    with p.open("rb")as f:sha=hashlib.file_digest(f,"sha256").hexdigest()
    need(sha==want["sha256"]and p.stat()==st,"whole stable installed bytes")
   return dict(files=len(manifest),bytes=sum(x["bytes"]for x in manifest.values()),manifest=pin(mr))
  report["site_before"]=check_site()
  for rel in ("torch/optim/sgd.py",)+tuple("torch/include/"+h for h in HEADERS):
   raw=read(a.site/rel,manifest[rel]["sha256"]);out=a.output/"fixed-source"/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(raw);need(out.read_bytes()==raw,"complete exact fixed source output");report["fixed_source_files"].append(dict(path=rel,content=pin(raw)))
  for name in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):os.environ[name]="1"
  os.environ["ATEN_CPU_CAPABILITY"]="avx2";sys.path.insert(0,str(a.site))
  import torch
  report["Torch_executed"]=True;need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed actual Torch")
  torch.set_num_threads(1);torch.set_num_interop_threads(1);need(torch._C._get_cpu_capability()=="AVX2","actual AVX2")
  report["reference"]=dict(torch=torch.__version__,git=torch.version.git_version,capability=torch._C._get_cpu_capability(),threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),python=sys.version,executable=sys.executable,plan=pin(plr),original_cases=pin(cr),original_reference=pin(rr))
  def snapshot(t):
   td=5 if t.dtype==torch.float16 else 6;n=t.untyped_storage().nbytes()//2
   return dict(dtype=td,rank=t.dim(),shape=list(t.shape),strides=list(t.stride()),count=t.numel(),version=t._version,logical_bits=t.detach().contiguous().view(torch.uint16).reshape(-1).tolist(),storage_words=t.detach().as_strided((n,),(1,),0).view(torch.uint16).tolist()if n else[],storage_nbytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset(),is_leaf=t.is_leaf,requires_grad=t.requires_grad)
  def construct(case):
   td=torch.float16 if case["dtype"]==5 else torch.bfloat16;ts={}
   for role in("parameter","gradient"):
    w=case[role]["storage_bits"];flat=torch.frombuffer(bytearray(struct.pack("<"+"H"*len(w),*w)),dtype=td).clone()if w else torch.empty((0,),dtype=td)
    ts[role]=torch.as_strided(flat,case["shape"],case[role]["strides"])
    need(snapshot(ts[role])["logical_bits"]==case[role]["logical_bits"],"complete planned legitimate tensor values")
   return ts["parameter"],ts["gradient"]
  vals=spec["configs"][plan["config_label"]];floats=[struct.unpack("<d",x.to_bytes(8,"little"))[0]for x in vals[:4]]
  options=dict(lr=floats[0],momentum=floats[1],dampening=floats[2],weight_decay=floats[3],nesterov=bool(vals[4]),maximize=bool(vals[5]),foreach=False,fused=False,differentiable=False)
  need(options["maximize"]and options["weight_decay"]!=0 and options["momentum"]!=0 and not options["nesterov"]and options["dampening"]==0,"fixed first-step ordinary decay/maximize configuration")
  planned=[]
  for case_id in plan["fixed_original_case_ids"]:
   case=spec["cases"][case_id];need(case["case"]==case_id and reference["cases"][case_id]["spec"]==case,"whole original case identity");planned.append((case,"original-"+str(case_id),case_id))
  syn=plan["synthetic"]
  for dtype in syn["dtypes"]:
   words=syn["half_words"]if dtype==5 else syn["bfloat_words"];one=15360 if dtype==5 else 16256;snan=31745 if dtype==5 else 32641;qnan=32257 if dtype==5 else 32705
   for shape in syn["shapes"]:
    n=shape[1]
    for p_layout in syn["parameter_layouts"]:
     for g_layout in (["broadcast-first-axis","row-major"]if n in syn["additional_contiguous_gradient_inner_sizes"]else["broadcast-first-axis"]):
      ps=[n,1]if p_layout=="row-major"else[1,2];gs=[0,1]if g_layout=="broadcast-first-axis"else[n,1];pw=[one]*(2*n);gw=[words[i%len(words)]for i in range(n if gs[0]==0 else 2*n)];gw[n-2]=snan;gw[n-1]=qnan
      def role(w,strides):return dict(storage_bits=w,strides=strides,logical_bits=[w[i*strides[0]+j*strides[1]]for i in range(2)for j in range(n)])
      case=dict(dtype=dtype,shape=shape,parameter=role(pw,ps),gradient=role(gw,gs));planned.append((case,"synthetic-"+str(dtype)+"-"+str(n)+"-"+p_layout+"-"+g_layout,None))
  need(len(planned)==42 and len({name for _,name,_ in planned})==42,"complete predeclared42 ordinary fixtures")
  for case,name,original_case in planned:
   item=dict(name=name,original_case=original_case,case=case,stages={});report["cases"].append(item)
   p,g=construct(case);before_p=snapshot(p);before_g=snapshot(g);item["stages"]["parameter_before"]=before_p;item["stages"]["gradient_before"]=before_g
   negative=-g;item["stages"]["negative"]=snapshot(negative)
   decay=negative.add(p,alpha=options["weight_decay"]);item["stages"]["decay"]=snapshot(decay)
   cloned=decay.detach().clone(memory_format=torch.preserve_format);item["stages"]["cloned"]=snapshot(cloned)
   need(snapshot(p)==before_p and snapshot(g)==before_g,"all original inputs unchanged by out-of-place intermediate stages")
   need(negative.untyped_storage().data_ptr()!=g.untyped_storage().data_ptr()and decay.untyped_storage().data_ptr()!=negative.untyped_storage().data_ptr()and cloned.untyped_storage().data_ptr()!=decay.untyped_storage().data_ptr(),"three distinct actual materialized output storages")
   parameter=torch.nn.Parameter(p,requires_grad=True);parameter.grad=g;optimizer=torch.optim.SGD([parameter],**options);optimizer.step();buffer=optimizer.state[parameter]["momentum_buffer"]
   item["stages"]["optimizer_parameter"]=snapshot(parameter);item["stages"]["optimizer_momentum"]=snapshot(buffer);item["stages"]["gradient_after"]=snapshot(g)
   need(snapshot(buffer)==snapshot(cloned),"actual optimizer momentum exactly equals independently materialized neg/add/clone")
   need(snapshot(g)==before_g and parameter.grad is g,"actual gradient bits/version/object preserved")
   if original_case is not None:
    old=next(row for row in reference["cases"][original_case]["observations"]if row["label"]==plan["config_label"])
    need(snapshot(parameter)==old["parameter"]and snapshot(g)==old["gradient"]and snapshot(buffer)==old["momentum"],"complete original fixed reference snapshot equality")
    item["all_original_reference_fields_equal"]=True
   item["status"]="PASS_ACTUAL_FIXED_TORCH_MATERIALIZED_INTERMEDIATES_ONLY"
   print(json.dumps(dict(name=name,status=item["status"],negative_strides=list(negative.stride()),decay_strides=list(decay.stride()))),flush=True)
  report["site_after"]=check_site();need(report["site_after"]==report["site_before"],"whole installed-site after identity")
  for row in bound:
   p=Path(row["path"]);need(physical(p)==row["physical"]and pin(p.read_bytes())==row["content"],"complete final source and fixed input readback")
  report["input_bindings_before_after_equal"]=bound;report["status"]="PASS_ACTUAL_FIXED_TORCH_ALL42_ORDINARY_MATERIALIZED_INTERMEDIATES_ONLY"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=90,wall=120,outer=150,AS=2147483648,nice=19))
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>90 or report["wall_seconds"]>120):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
 raw=enc(report);(a.output/"REPORT.json").write_bytes(raw);print(json.dumps(dict(status=report["status"],cases=len(report["cases"]),report=pin(raw),failure=report.get("failure"),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
