#!/usr/bin/env python3
"""Run the candidate HIA command with the unchanged original module-scoped VM and exact lawful captured Owner."""
import gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1")
CAP=ROOT/"case00-first133-capture-v1/result/case-00"
SRC=ROOT/"lowrank-accumulator-v1/complete113-v1/package/source82/tools/current_runtime/source/runtime.hepta"
VMP=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/diagnostic-inputs-v1/ORIGINAL_SOURCE_VM.py")
OUT=ROOT/"lowrank-accumulator-v1/component-case00-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return[str(s.st_dev),str(s.st_ino),str(s.st_mode),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
def bind(p,expected):
 a=physical(p);b=p.read_bytes();assert physical(p)==a and not p.is_symlink()and all(pin(b)[k]==v for k,v in expected.items())
 return b,dict(path=str(p),content=pin(b),physical_decimal_strings=a)
def put(name,b):
 p=OUT/name
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),content=pin(b))
def alarm(*args):raise TimeoutError("original120wall")
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time();OUT.mkdir(exist_ok=False)
r=dict(schema="heptatorch.f32-rankn-view-lowrank-accumulator.case00-original-VM.v1",status="FAIL",native_executed=False,Torch_executed=False,Owner_external_writes=False,original_VM_unchanged=True,limits=dict(CPU_seconds=90,worker_wall_seconds=120,outer_wall_seconds=150,AS_bytes=2147483648,maximum_VM_steps=20000000,nice=19))
vm=None;s=None
try:
 watched=[]
 raw,x=bind(SRC,dict(bytes=16433051,sha256="9405176fc48843ef2d06a3f4b34c2f1e850c59c59f3a5cc70410b64eae24035e"));watched.append(x)
 vraw,x=bind(VMP,dict(bytes=7092,sha256="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"));watched.append(x)
 before,x=bind(CAP/"before-backward.owner.gz",dict(bytes=1127,sha256="d4057aa5c96c1f00ace59cd23a59aaa2bb797d81345932a7ff6467b322a29e9a"));watched.append(x)
 after,x=bind(CAP/"after-backward.owner.gz",dict(bytes=1127,sha256="d4057aa5c96c1f00ace59cd23a59aaa2bb797d81345932a7ff6467b322a29e9a"));watched.append(x)
 owner=gzip.decompress(before);assert len(owner)==436880 and pin(owner)["sha256"]=="55e5db807476ac9f0b16ccc33f24c4c8590a2eed52c6edb5a125abd08b906a0c"and gzip.decompress(after)==owner
 put("ORIGINAL_BEFORE.owner.gz",before);put("ORIGINAL_AFTER.owner.gz",after)
 pat=rb"^fn ([A-Za-z_0-9]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([A-Za-z_0-9]+\)\n.*?^end\n"
 aggregate={m[1].decode():m[0].decode()for m in re.finditer(pat,raw,re.M|re.S)};assert len(aggregate)==4726
 texts={};local={};externals={};exports={};origins={}
 units=sorted((SRC.parent/"units").glob("*.hepta"));assert len(units)==64
 for up in units:
  before_stat=physical(up);ub=up.read_bytes();assert physical(up)==before_stat and not up.is_symlink()
  watched.append(dict(path=str(up),content=pin(ub),physical_decimal_strings=before_stat))
  unit=up.stem;local[unit]={}
  for m in re.finditer(pat,ub,re.M|re.S):
   name=m[1].decode();key=unit+"::"+name;assert key not in texts
   local[unit][name]=key;texts[key]=m[0].decode();origins[key]=dict(unit=unit,source_path=str(up),body=pin(m[0]))
  externals[unit]=set(m[1].decode()for m in re.finditer(rb"^fn ([A-Za-z_0-9]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) external\(\)$",ub,re.M))
  em=re.findall(rb"^exports\(([^\n]*)\)$",ub,re.M);assert len(em)==1,unit
  for value in em[0].decode().split(","):
   assert value in local[unit]and value not in exports,(unit,value)
   exports[value]=local[unit][value]
 for name,body in aggregate.items():
  assert name in exports and texts[exports[name]].strip()==body.strip(),("aggregate/export exact body",name)
 def resolve(caller,name):
  if "::"in name:
   assert name in texts;return name
  unit=caller.split("::",1)[0]
  if name in local[unit]:return local[unit][name]
  assert name in externals[unit]and name in exports,("declared external",caller,name)
  return exports[name]
 reachable=set();todo=[exports["backward_command"]];edges=[]
 while todo:
  key=todo.pop()
  if key in reachable:continue
  reachable.add(key)
  for callee in re.findall(r'"function"\s*:\s*"([A-Za-z_0-9]+)"',texts[key]):
   target=resolve(key,callee);edges.append(dict(caller=key,source_callee=callee,target=target));todo.append(target)
 closure=enc(dict(root=exports["backward_command"],original_functions_unmodified=True,declared_original_module_resolution=True,functions=[dict(key=k,body=texts[k],origin=origins[k])for k in sorted(reachable)],calls=edges))
 r["complete_source_closure"]=put("COMPLETE_SOURCE_CLOSURE.json.gz",gzip.compress(closure,compresslevel=6,mtime=0));r["complete_source_closure_raw"]=pin(closure)
 r["complete_source_unit_population"]=len(units);r["aggregate_functions_exact_original_exports"]=len(aggregate)
 module=importlib.util.module_from_spec(importlib.util.spec_from_file_location("original_bounded_HIA_VM",VMP));exec(compile(vraw,str(VMP),"exec"),module.__dict__)
 tracked={"backward_command","stridedretain60025_backward","cloneretain2611_previous_stridedretain60025_backward","r45_view_ad_target","r45_ad_leaf_valid","retainedlayout_leaf_valid","strided60015_leaf_valid","stridedretain60025_contribution","stridedretain60025_chain_contribution","r43_view_chain_contribution_epoch","strided60015_accumulate","retainedlayout_accumulate","retainedlayout_leaf_contribution","seed64_f32_view_backward_v1","seed64_f32_view_checked_v1","sum32_rankn_view_backward_v3","sum32_rankn_view_scatter_backward_v3","sum32_rankn_view_accumulate_v3","sum32_rankn_lowrank_accumulate_v3"}
 class Observe(module.VM):
  def __init__(self,*a,**kw):super().__init__(*a,**kw);self.terror_calls=[];self.selected_returns=[]
  def run(self,name,values):
   name=resolve(self.stack[-1],name)if self.stack else exports.get(name,name)
   base_name=name.split("::",1)[-1]
   event=dict(function=name,scalar_arguments=[v if isinstance(v,(int,bool))else dict(buffer_bytes=len(v))for v in values],stack=list(self.stack),steps_before=self.steps)
   if base_name=="terror":self.terror_calls.append(event)
   result=super().run(name,values)
   if base_name in tracked:self.selected_returns.append(dict(**event,result=result,steps_after=self.steps))
   return result
 vm=Observe(texts,maximum_steps=20000000);s=bytearray(owner)
 result=vm.run("backward_command",[s,4311744514,4311744516,0])
 r["return"]=result;r["status_word"]=struct.unpack_from("<Q",s,0)[0];r["first_terror"]=vm.terror_calls[0]if vm.terror_calls else None
 r["selected_returns"]=vm.selected_returns
 assert not vm.terror_calls and r["status_word"]==0 and result==1
 r["qualification"]="candidate isolated backward_command on the original lawful Owner through the unchanged original VM; no full wire, native, or whole Owner qualification"
 r["status"]="PASS_LAWFUL_CASE00_CANDIDATE_COMMAND_AND_ORIGINAL_VM"
 r["inputs_before"]=watched;r["inputs_after"]=[]
 for row in watched:
  b,x=bind(Path(row["path"]),row["content"]);r["inputs_after"].append(x)
 assert r["inputs_after"]==watched
except BaseException as e:r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
finally:
 if vm is not None:
  trace=enc(dict(steps=vm.steps,maximum_steps=vm.maximum_steps,calls=dict(vm.calls),blocks=[dict(function=f,block=b,count=c)for(f,b),c in sorted(vm.blocks.items())],returns=vm.returns,stores=vm.stores,terror_calls=vm.terror_calls,selected_returns=vm.selected_returns))
  r["complete_trace"]=put("COMPLETE_VM_TRACE.json.gz",gzip.compress(trace,compresslevel=6,mtime=0));r["complete_trace_raw"]=pin(trace);r["steps"]=vm.steps
 if s is not None:r["actual_VM_after"]=put("ACTUAL_VM_AFTER.owner.gz",gzip.compress(bytes(s),compresslevel=6,mtime=0))
 signal.alarm(0);r["CPU_seconds"]=time.process_time()-cpu;r["wall_seconds"]=time.monotonic()-start
 if r["CPU_seconds"]>90 or r["wall_seconds"]>120:r["status"]="FAIL_ORIGINAL_RESOURCE_BOUND"
 put("REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","steps","first_terror","failure")}),flush=True)
raise SystemExit(0 if r["status"].startswith("PASS_")else 1)
