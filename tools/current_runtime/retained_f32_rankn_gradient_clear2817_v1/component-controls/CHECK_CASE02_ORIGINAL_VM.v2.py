#!/usr/bin/env python3
"""Observe the unchanged original resolver rejection and candidate clear command on the exact lawful captured Owner; unchanged original VM."""
import gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1")
CAP=ROOT/"gradient-clear-v1/case02-first438-capture-v1/result/case-02"
SRC=ROOT/"gradient-clear-v1/complete113-v1/package/source82/tools/current_runtime/source/runtime.hepta"
VMP=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/diagnostic-inputs-v1/ORIGINAL_SOURCE_VM.py")
OUT=ROOT/"gradient-clear-v1/component-case02-v2"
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
r=dict(schema="heptatorch.retained-f32-rankn-view-clear.case02-original-VM.v1",status="FAIL",native_executed=False,Torch_executed=False,Owner_external_writes=False,original_VM_unchanged=True,limits=dict(CPU_seconds=90,worker_wall_seconds=120,outer_wall_seconds=150,AS_bytes=2147483648,maximum_VM_steps=20000000,nice=19))
vm=None;s=None;baseline=None
try:
 watched=[]
 raw,x=bind(SRC,dict(bytes=16440907,sha256="2817d43678dee729796250d7e655ed88564d9450bfcccbbe7c8b80473ce40c33"));watched.append(x)
 vraw,x=bind(VMP,dict(bytes=7092,sha256="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"));watched.append(x)
 before,x=bind(CAP/"before-grad-clear.owner.gz",dict(bytes=1791,sha256="4a9db8cd631510c2f9192d3768652368d1ad71aca1774a58a4277255c4237899"));watched.append(x)
 after,x=bind(CAP/"after-grad-clear.owner.gz",dict(bytes=1791,sha256="4a9db8cd631510c2f9192d3768652368d1ad71aca1774a58a4277255c4237899"));watched.append(x)
 owner=gzip.decompress(before);assert len(owner)==436880 and pin(owner)["sha256"]=="e4f7a3e2a00b8a4ae9f366686cd300736f14f742f53ffccf50e0d023fb2755ee"and gzip.decompress(after)==owner
 put("ORIGINAL_BEFORE.owner.gz",before);put("ORIGINAL_AFTER.owner.gz",after)
 prefix,x=bind(CAP/"ORIGINAL_EXACT_REQUEST_PREFIX.frames.bin",dict(bytes=49544,sha256="8ac52c692fdf8cb86d8c07f1a80ee358d4119a94a33b13aa0610f028f1ad6cd3"));watched.append(x)
 frames=[];offset=0
 while offset<len(prefix):
  magic,length=struct.unpack_from("<8sQ",prefix,offset);assert magic==b"HTOWNR01"and 32<=length<=1048576 and offset+16+length<=len(prefix)
  frames.append(prefix[offset+16:offset+16+length]);offset+=16+length
 assert offset==len(prefix)and len(frames)==438
 request=frames[-1];assert pin(request)["sha256"]=="3d429dfde1d18a29beb4a2ff8324e67ed6909db98903565b22229e7573fd9937"and len(request)==96
 assert struct.unpack_from("<8Q",request,32)==(92,4311744514,0,0,0,0,0,0)
 put("ORIGINAL_EXACT_CLEAR92_REQUEST.bin",request)
 pat=rb"^fn ([A-Za-z_0-9]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([A-Za-z_0-9]+\)\n.*?^end\n"
 aggregate={m[1].decode():m[0].decode()for m in re.finditer(pat,raw,re.M|re.S)};assert len(aggregate)==4727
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
 reachable=set();todo=[exports["gradient_object_command"]];edges=[]
 while todo:
  key=todo.pop()
  if key in reachable:continue
  reachable.add(key)
  for callee in re.findall(r'"function"\s*:\s*"([A-Za-z_0-9]+)"',texts[key]):
   target=resolve(key,callee);edges.append(dict(caller=key,source_callee=callee,target=target));todo.append(target)
 closure=enc(dict(root=exports["gradient_object_command"],original_functions_unmodified=True,declared_original_module_resolution=True,functions=[dict(key=k,body=texts[k],origin=origins[k])for k in sorted(reachable)],calls=edges))
 r["complete_source_closure"]=put("COMPLETE_SOURCE_CLOSURE.json.gz",gzip.compress(closure,compresslevel=6,mtime=0));r["complete_source_closure_raw"]=pin(closure)
 r["complete_source_unit_population"]=len(units);r["aggregate_functions_exact_original_exports"]=len(aggregate)
 module=importlib.util.module_from_spec(importlib.util.spec_from_file_location("original_bounded_HIA_VM",VMP));exec(compile(vraw,str(VMP),"exec"),module.__dict__)
 tracked={"gradient_object_command","rankn_previous_public_node","ranknmmad3128_gradient_public","stridedretain60025_target_valid","retained_enabled","gradient_assign","gradient_leaf_state_r53_v1","tb220_clear_grad","gradient_unbind","scanad3845_previous_gradient_unbind","gradient_binding","gradient_reference_release","ua2071_gradient_reference_release","ua2019_gradient_reference_release","node_release","graph_collect","graph_collect_since","finish_command","gradient_get_public"}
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
 # The public resolver is unchanged in the candidate; retain its real rejection
 # on the lawful original state as a separate diagnostic observation.
 baseline=Observe(texts,maximum_steps=20000000);bs=bytearray(owner)
 baseline_result=baseline.run("ranknmmad3128_gradient_public",[bs,4311744514])
 baseline_status=struct.unpack_from("<Q",bs,0)[0]
 r["unchanged_resolver_observation"]=dict(result=baseline_result,status_word=baseline_status,first_terror=baseline.terror_calls[0]if baseline.terror_calls else None,steps=baseline.steps,qualification="isolated unchanged public resolver only; no native whole-frame rollback equivalence")
 assert baseline_result==0 and baseline_status==7 and baseline.terror_calls and baseline.terror_calls[0]["scalar_arguments"][-1]==7
 put("ORIGINAL_RESOLVER_VM_AFTER.owner.gz",gzip.compress(bytes(bs),compresslevel=6,mtime=0))
 remaining=20000000-baseline.steps;assert remaining>0
 vm=Observe(texts,maximum_steps=remaining);s=bytearray(owner)
 target_pointer=vm.run("dptr",[s,2])
 before_descriptor=struct.pack("<84Q",*[vm.run("getw",[s,(target_pointer+offset)&((1<<64)-1)])for offset in range(0,672,8)]);old_gradient=struct.unpack_from("<Q",before_descriptor,384)[0]
 before_retained=vm.run("retained_enabled",[s,2]);assert before_retained==1 and old_gradient>0
 response=bytearray(96)
 result=vm.run("gradient_object_command",[request,response,s,32,32])
 r["return"]=result;r["status_word"]=struct.unpack_from("<Q",s,0)[0];r["first_terror"]=vm.terror_calls[0]if vm.terror_calls else None
 r["selected_returns"]=vm.selected_returns
 assert not vm.terror_calls and r["status_word"]==0 and result==64
 response_words=list(struct.unpack_from("<4Q",response,32));assert response_words==[92,0,1,0]
 r["original_command_payload_words"]=response_words;r["command_response_payload"]=put("ACTUAL_VM_RESPONSE_PAYLOAD.bin",bytes(response[32:64]))
 after_descriptor=struct.pack("<84Q",*[vm.run("getw",[s,(target_pointer+offset)&((1<<64)-1)])for offset in range(0,672,8)])
 r["target_binding_fields"]=dict(before={str(k):struct.unpack_from("<Q",before_descriptor,k)[0]for k in(360,384,392)},after={str(k):struct.unpack_from("<Q",after_descriptor,k)[0]for k in(360,384,392)})
 assert all(struct.unpack_from("<Q",after_descriptor,k)[0]==0 for k in(360,384,392))
 after_retained=vm.run("retained_enabled",[s,2]);assert after_retained==before_retained==1
 getter=vm.run("gradient_get_public",[s,4311744514]);assert getter==0 and struct.unpack_from("<Q",s,0)[0]==0 and not vm.terror_calls
 r["retained_enabled_before_after"]=[before_retained,after_retained];r["public_gradient_getter_after"]=getter
 put("TARGET_DESCRIPTOR_BEFORE.bin",before_descriptor);put("TARGET_DESCRIPTOR_AFTER.bin",after_descriptor)
 r["combined_original_VM_steps"]=baseline.steps+vm.steps;assert r["combined_original_VM_steps"]<=20000000
 r["qualification"]="isolated unchanged resolver refusal and candidate complete gradient_object_command plus retained/getter observations on lawful captured Owner through original VM; no public53, native, whole-frame or whole-Owner qualification"
 r["public53_executed"]=False;r["native_cohort_qualified"]=False
 r["status"]="PASS_LAWFUL_CLEAR92_ORIGINAL_VM_AND_BINDING_CLEAR"
 r["inputs_before"]=watched;r["inputs_after"]=[]
 for row in watched:
  b,x=bind(Path(row["path"]),row["content"]);r["inputs_after"].append(x)
 assert r["inputs_after"]==watched
except BaseException as e:r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
finally:
 if baseline is not None:
  baseline_trace=enc(dict(steps=baseline.steps,maximum_steps=baseline.maximum_steps,calls=dict(baseline.calls),blocks=[dict(function=f,block=b,count=c)for(f,b),c in sorted(baseline.blocks.items())],returns=baseline.returns,stores=baseline.stores,terror_calls=baseline.terror_calls,selected_returns=baseline.selected_returns))
  r["complete_original_resolver_trace"]=put("ORIGINAL_RESOLVER_COMPLETE_VM_TRACE.json.gz",gzip.compress(baseline_trace,compresslevel=6,mtime=0));r["complete_original_resolver_trace_raw"]=pin(baseline_trace)
 if vm is not None:
  trace=enc(dict(steps=vm.steps,maximum_steps=vm.maximum_steps,calls=dict(vm.calls),blocks=[dict(function=f,block=b,count=c)for(f,b),c in sorted(vm.blocks.items())],returns=vm.returns,stores=vm.stores,terror_calls=vm.terror_calls,selected_returns=vm.selected_returns))
  r["complete_trace"]=put("COMPLETE_VM_TRACE.json.gz",gzip.compress(trace,compresslevel=6,mtime=0));r["complete_trace_raw"]=pin(trace);r["steps"]=vm.steps
 if s is not None:r["actual_VM_after"]=put("ACTUAL_VM_AFTER.owner.gz",gzip.compress(bytes(s),compresslevel=6,mtime=0))
 signal.alarm(0);r["CPU_seconds"]=time.process_time()-cpu;r["wall_seconds"]=time.monotonic()-start
 if r["CPU_seconds"]>90 or r["wall_seconds"]>120:r["status"]="FAIL_ORIGINAL_RESOURCE_BOUND"
 put("REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","steps","first_terror","failure")}),flush=True)
raise SystemExit(0 if r["status"].startswith("PASS_")else 1)
