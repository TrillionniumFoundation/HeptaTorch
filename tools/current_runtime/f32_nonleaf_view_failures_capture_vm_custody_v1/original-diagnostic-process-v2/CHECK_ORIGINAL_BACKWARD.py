#!/usr/bin/env python3
"""Execute the original HIA backward command on a copy of the exact lawful captured Owner; record its first real terror call."""
import gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1")
CAP=ROOT/"case00-first133-capture-v1/result/case-00"
SRC=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1/result-v1/package/source82/tools/current_runtime/source/runtime.hepta")
VMP=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/diagnostic-inputs-v1/ORIGINAL_SOURCE_VM.py")
OUT=ROOT/"case00-first133-source-diagnostic-v2"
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
r=dict(schema="heptatorch.f32-nonleaf-seed.case00-original-HIA-first-refusal.v1",status="FAIL",native_executed=False,Torch_executed=False,Owner_external_writes=False,original_VM_unchanged=True,limits=dict(CPU_seconds=90,worker_wall_seconds=120,outer_wall_seconds=150,AS_bytes=2147483648,maximum_VM_steps=20000000,nice=19))
vm=None;s=None
try:
 watched=[]
 raw,x=bind(SRC,dict(bytes=16419917,sha256="4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533"));watched.append(x)
 vraw,x=bind(VMP,dict(bytes=7092,sha256="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"));watched.append(x)
 before,x=bind(CAP/"before-backward.owner.gz",dict(bytes=1127,sha256="d4057aa5c96c1f00ace59cd23a59aaa2bb797d81345932a7ff6467b322a29e9a"));watched.append(x)
 after,x=bind(CAP/"after-backward.owner.gz",dict(bytes=1127,sha256="d4057aa5c96c1f00ace59cd23a59aaa2bb797d81345932a7ff6467b322a29e9a"));watched.append(x)
 owner=gzip.decompress(before);assert len(owner)==436880 and pin(owner)["sha256"]=="55e5db807476ac9f0b16ccc33f24c4c8590a2eed52c6edb5a125abd08b906a0c"and gzip.decompress(after)==owner
 put("ORIGINAL_BEFORE.owner.gz",before);put("ORIGINAL_AFTER.owner.gz",after)
 ms=list(re.finditer(rb"^fn ([A-Za-z_0-9]+)\(",raw,re.M));texts={m[1].decode():raw[m.start():(ms[i+1].start()if i+1<len(ms)else len(raw))].decode()for i,m in enumerate(ms)};assert len(texts)==4723
 providers=[]
 units=sorted((SRC.parent/"units").glob("*.hepta"))
 assert units
 for up in units:
  before_stat=physical(up);ub=up.read_bytes();assert physical(up)==before_stat and not up.is_symlink()
  watched.append(dict(path=str(up),content=pin(ub),physical_decimal_strings=before_stat))
  for m in re.finditer(rb"^fn ([A-Za-z_0-9]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([A-Za-z_0-9]+\)\n.*?^end\n",ub,re.M|re.S):
   n=m[1].decode();text=m[0].decode()
   if n in texts:assert texts[n].strip()==text.strip(),n
   else:texts[n]=text;providers.append(dict(name=n,source_path=str(up),content=pin(m[0])))
 r["exact_original_unit_providers"]=providers;r["complete_source_unit_population"]=len(units)
 reachable=set();todo=["backward_command"]
 while todo:
  name=todo.pop()
  if name in reachable:continue
  reachable.add(name);assert name in texts,name
  todo.extend(re.findall(r'"function":"([A-Za-z_0-9]+)"',texts[name]))
 closure=enc(dict(root="backward_command",functions=[dict(name=n,body=texts[n],content=pin(texts[n].encode()))for n in sorted(reachable)]))
 r["complete_source_closure"]=put("COMPLETE_SOURCE_CLOSURE.json.gz",gzip.compress(closure,compresslevel=6,mtime=0));r["complete_source_closure_raw"]=pin(closure)
 module=importlib.util.module_from_spec(importlib.util.spec_from_file_location("original_bounded_HIA_VM",VMP));exec(compile(vraw,str(VMP),"exec"),module.__dict__)
 tracked={"backward_command","stridedretain60025_backward","cloneretain2611_previous_stridedretain60025_backward","r45_view_ad_target","r45_ad_leaf_valid","retainedlayout_leaf_valid","strided60015_leaf_valid","stridedretain60025_contribution","stridedretain60025_chain_contribution","r43_view_chain_contribution_epoch","strided60015_accumulate","retainedlayout_accumulate","retainedlayout_leaf_contribution"}
 class Observe(module.VM):
  def __init__(self,*a,**kw):super().__init__(*a,**kw);self.terror_calls=[];self.selected_returns=[]
  def run(self,name,values):
   event=dict(function=name,scalar_arguments=[v if isinstance(v,(int,bool))else dict(buffer_bytes=len(v))for v in values],stack=list(self.stack),steps_before=self.steps)
   if name=="terror":self.terror_calls.append(event)
   result=super().run(name,values)
   if name in tracked:self.selected_returns.append(dict(**event,result=result,steps_after=self.steps))
   return result
 vm=Observe(texts,maximum_steps=20000000);s=bytearray(owner)
 result=vm.run("backward_command",[s,4311744514,4311744516,0])
 r["return"]=result;r["status_word"]=struct.unpack_from("<Q",s,0)[0];r["first_terror"]=vm.terror_calls[0]if vm.terror_calls else None
 r["selected_returns"]=vm.selected_returns
 assert vm.terror_calls and vm.terror_calls[0]["scalar_arguments"][1]==9 and r["status_word"]==9
 r["qualification"]="original isolated backward_command on exact lawful Owner; not full wire transaction replay or candidate success"
 r["status"]="PASS_REPRODUCED_ORIGINAL_STATUS9_AND_RECORDED_FIRST_TERROR"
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
