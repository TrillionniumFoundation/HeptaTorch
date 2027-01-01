#!/usr/bin/env python3
"""Execute predeclared ordinary Adam/AdamW tensor lifecycles with the fixed Torch site."""
import argparse,hashlib,json,math,os,resource,signal,struct,sys,time,traceback,warnings
from pathlib import Path
PLAN_SHA="202f4dd39a69edf8885cc8753f831407864ef71f3289718b4ba7046a7b5ed8c9"
MANIFEST_SHA="87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352"
SOURCES=("torch/optim/adam.py","torch/optim/adamw.py","torch/optim/optimizer.py","torch-2.15.0+cpu.dist-info/licenses/LICENSE")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("site","manifest","plan","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.adam-duplicates.actual-fixed-torch8.v1",status="FAIL",Torch_executed=False,HIA_VM_executed=False,native_HIA_executed=False,ordinary_valid_F32_F64_tensors_only=True,damaged_Owner_tests=False,malformed_wire_tests=False,aggregate_cgroup_qualification=False,new_qualification=False,client_activation=False,system_dynamic_library_closure_claimed=False,cases=[],source_files=[])
 bound=[]
 def read(p,sha):
  need(p.is_absolute()and p.is_file()and not p.is_symlink(),"absolute regular fixed input");st=physical(p);b=p.read_bytes();need(physical(p)==st and pin(b)["sha256"]==sha,"whole fixed input "+str(p));bound.append(dict(path=str(p),physical=st,content=pin(b)));return b
 try:
  mr=read(a.manifest,MANIFEST_SHA);manifest=json.loads(mr);pr=read(a.plan,PLAN_SHA);plan=json.loads(pr)
  need(len(plan["cases"])==8 and [x["case"]for x in plan["cases"]]==list(range(8))and plan["F64_cases"]==4 and plan["F32_controls"]==4 and all(x["occurrences"]in(2,3)for x in plan["cases"]),"complete predeclared8 duplicates")
  def check_site():
   need({str(p.relative_to(a.site))for p in a.site.rglob("*")if p.is_file()}==set(manifest),"complete installed path population")
   for name,want in manifest.items():
    p=a.site/name;st=p.stat();need(not p.is_symlink()and st.st_size==want["bytes"],"regular installed role")
    with p.open("rb")as f:sha=hashlib.file_digest(f,"sha256").hexdigest()
    need(sha==want["sha256"]and p.stat()==st,"whole stable installed bytes")
   return dict(files=len(manifest),bytes=sum(x["bytes"]for x in manifest.values()),manifest=pin(mr))
  report["site_before"]=check_site()
  for name in SOURCES:
   b=read(a.site/name,manifest[name]["sha256"]);o=a.output/"fixed-source"/name;o.parent.mkdir(parents=True,exist_ok=True);o.write_bytes(b);need(o.read_bytes()==b,"complete source copy");report["source_files"].append(dict(path=name,content=pin(b)))
  for name in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):os.environ[name]="1"
  os.environ["ATEN_CPU_CAPABILITY"]="avx2";sys.path.insert(0,str(a.site))
  import torch
  report["Torch_executed"]=True
  need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed actual Torch version")
  torch.set_num_threads(1);torch.set_num_interop_threads(1)
  need(torch._C._get_cpu_capability()=="AVX2","actual AVX2")
  report["reference"]=dict(torch=torch.__version__,git=torch.version.git_version,capability=torch._C._get_cpu_capability(),threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),python=sys.version,executable=sys.executable,plan=pin(pr))
  def snapshot(t):
   if t is None:return None
   need(t.dtype in(torch.float32,torch.float64)and t.device.type=="cpu","ordinary CPU F32/F64 snapshot")
   code,width,word,view=(0,4,"I",torch.int32)if t.dtype==torch.float32 else(4,8,"Q",torch.int64)
   b=bytes(t.untyped_storage());need(len(b)%width==0,"complete typed storage")
   words=list(struct.unpack("<"+word*(len(b)//width),b))if b else[]
   logical=[int(x)&((1<<(width*8))-1)for x in t.detach().contiguous().view(view).reshape(-1).tolist()]
   return dict(dtype=code,rank=t.dim(),shape=list(t.shape),strides=list(t.stride()),count=t.numel(),version=t._version,logical_bits=logical,storage_words=words,storage_nbytes=len(b),storage_offset=t.storage_offset(),is_leaf=t.is_leaf,requires_grad=t.requires_grad)
  def construct(case,role,second=False):
   code=case["dtype"];need(code in(0,4),"only predeclared real floating inputs")
   dtype,width,word=(torch.float32,4,"I")if code==0 else(torch.float64,8,"Q");sign=1<<(width*8-1)
   spec=case[role];words=[w^sign for w in spec["storage_bits"]]if second else spec["storage_bits"]
   flat=torch.frombuffer(bytearray(struct.pack("<"+word*len(words),*words)),dtype=dtype)if words else torch.empty((0,),dtype=dtype)
   value=flat.as_strided(case["shape"],spec["strides"],spec["storage_offset"]).detach()
   if role=="parameter":value.requires_grad_(True)
   want=[w^sign for w in spec["logical_bits"]]if second else spec["logical_bits"]
   need(snapshot(value)["logical_bits"]==want,"all predeclared input logical bits")
   return value
  def group_dict(opt):
   need(len(opt.param_groups)==1,"single ordinary group")
   return {k:v for k,v in opt.param_groups[0].items()if k!="params"}
  for case in plan["cases"]:
   item=dict(case=case["case"],label=case["label"],spec=case,status="FAIL",stages=[],checkpoint=None);report["cases"].append(item)
   try:
    p=construct(case,"parameter");g=construct(case,"gradient");p.grad=g
    cls=torch.optim.Adam if case["optimizer"]=="Adam"else torch.optim.AdamW
    cfg=dict(case["config"]);cfg["betas"]=tuple(cfg["betas"])
    constructor_warnings=[]
    def make_optimizer():
     with warnings.catch_warnings(record=True)as caught:
      warnings.simplefilter("always")
      value=cls([p]*case["occurrences"],**cfg)
     constructor_warnings.extend(dict(category=x.category.__name__,message=str(x.message))for x in caught)
     return value
    opt=make_optimizer();old_states=None
    def observe(label,optimizer=opt):
     state=optimizer.state.get(p,{})
     names=sorted(state)
     values={name:snapshot(state[name])for name in names}
     need(all(isinstance(state[name],torch.Tensor)for name in names),"all state values actual tensor")
     now=p.grad
     row=dict(label=label,parameter=snapshot(p),gradient=snapshot(now),original_gradient=snapshot(g),state=values,state_keys=names,optimizer_state_count=len(optimizer.state),group_options=group_dict(optimizer),parameter_group_count=len(optimizer.param_groups),parameter_occurrences=len(optimizer.param_groups[0]["params"]),all_group_parameters_are_parameter=all(x is p for x in optimizer.param_groups[0]["params"]),parameter_is_group_parameter=optimizer.param_groups[0]["params"][0]is p,gradient_is_original=now is g,gradient_is_none=now is None,step_result=None,state_objects_alias_matrix={left:{right:state[left]is state[right]for right in names}for left in names},state_storage_alias_matrix={left:{right:state[left].untyped_storage()._cdata==state[right].untyped_storage()._cdata for right in names}for left in names})
     if old_states is not None:row["loaded_state_is_previous_state"]={name:state[name]is old_states[name]for name in names}
     item["stages"].append(row)
    observe("initial")
    need(opt.step()is None,"ordinary step result");observe("step1")
    need(opt.step()is None,"ordinary second step result");observe("step2")
    opt.zero_grad(set_to_none=False);observe("zero_false")
    opt.zero_grad(set_to_none=True);observe("zero_true")
    before=[snapshot(p),{k:snapshot(v)for k,v in opt.state[p].items()}]
    need(opt.step()is None,"no-gradient step result");observe("no_gradient_step")
    need(before==[snapshot(p),{k:snapshot(v)for k,v in opt.state[p].items()}],"no-gradient parameter/state exactly unchanged")
    p.grad=construct(case,"gradient",second=True);observe("new_gradient")
    saved=opt.state_dict();old_states=dict(opt.state[p])
    need(set(saved)=={"state","param_groups"}and set(saved["state"])=={case["occurrences"]-1},"complete repeated-param checkpoint keys")
    item["checkpoint"]=dict(state={str(k):{n:snapshot(t)for n,t in v.items()}for k,v in saved["state"].items()},param_groups=saved["param_groups"],saved_tensors_alias_live={n:saved["state"][case["occurrences"]-1][n]is t for n,t in old_states.items()})
    restored=make_optimizer();restored.load_state_dict(saved);observe("loaded_checkpoint",restored)
    need(restored.step()is None,"restored ordinary step result");observe("step3_after_load",restored)
    item["previous_optimizer_state_after_restored_step"]={k:snapshot(v)for k,v in opt.state[p].items()}
    need([row["label"]for row in item["stages"]]==plan["stage_order"],"complete nine-stage ordinary lifecycle")
    need(len(item["stages"][0]["state"])==0 and set(item["stages"][1]["state"])==({"step","exp_avg","exp_avg_sq","max_exp_avg_sq"}if cfg["amsgrad"]else{"step","exp_avg","exp_avg_sq"}),"lazy state and complete state population")
    item["constructor_warnings"]=constructor_warnings
    need(len(constructor_warnings)==2 and all(x["category"]=="UserWarning"and "duplicate parameters"in x["message"]for x in constructor_warnings),"both real duplicate warnings")
    item["status"]="PASS_ACTUAL_FIXED_TORCH_DUPLICATE_ADAM_LIFECYCLE_ONLY"
   except BaseException as e:item["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   raw=enc(item);name="case-%02d.json"%case["case"];(a.output/name).write_bytes(raw);need((a.output/name).read_bytes()==raw,"complete per-case record")
   print(json.dumps(dict(case=case["case"],status=item["status"],stages=len(item["stages"]),record=pin(raw),failure=item.get("failure"))),flush=True)
  report["site_after"]=check_site();need(report["site_after"]==report["site_before"],"whole installed-site final identity")
  for row in bound:
   p=Path(row["path"]);need(physical(p)==row["physical"]and pin(p.read_bytes())==row["content"],"complete source/input before-after")
  report["input_bindings_before_after_equal"]=bound
  need(all(x["status"].startswith("PASS_")for x in report["cases"]),"all8 repeated-parameter lifecycles")
  report["status"]="PASS_ACTUAL_FIXED_TORCH_ALL8_ADAM_DUPLICATE_LIFECYCLES_ONLY"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(completed_cases=len(report["cases"]),passed_cases=sum(x["status"].startswith("PASS_")for x in report["cases"]),completed_stages=sum(len(x["stages"])for x in report["cases"]),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=90,wall=120,outer=150,AS=2147483648,nice=19))
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>90 or report["wall_seconds"]>120):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
 raw=enc(report);(a.output/"REPORT.json").write_bytes(raw);print(json.dumps(dict(status=report["status"],cases=len(report["cases"]),report=pin(raw),failure=report.get("failure"),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
