import collections,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,time,traceback
from pathlib import Path
Q=Path("/home/qq/HeptaTorch-work/precision-mean-backward-case04-clear92-r76-v2")
RUNTIME=Path("/home/qq/HeptaTorch-work/source-mean-clone-retained-gradient-final-r75-v1/result-v1/package/source82/tools/current_runtime/source/runtime.hepta")
VMFILE=Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/controls/ORIGINAL_SOURCE_VM.py")
O=Q/"public92-source-vm-v1"
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)));signal.alarm(120)
start=time.monotonic();cpu=time.process_time();O.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")]
def bind(p,n,h):
 a=physical(p);b=p.read_bytes();need(not p.is_symlink()and physical(p)==a and len(b)==n and pin(b)["sha256"]==h,"whole bound input "+str(p));return b,dict(path=str(p),physical_decimal_strings=a,content=pin(b))
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def emit(n,b):
 p=O/n
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output")
 need(p.read_bytes()==b,"complete evidence readback");return dict(path=str(p),content=pin(b))
def compressed(n,value):
 b=enc(value);z=gzip.compress(b,compresslevel=6,mtime=0);need(gzip.decompress(z)==b,"exact trace gzip");p=emit(n,z);p["decoded"]=pin(b);return p
report=dict(schema="heptatorch.a834.case04.first812.public-entry-source-VM-first-refusal.v1",status="FAIL",native_executed=False,original_application_retried=False,reference_executed=False,host_callee_cuts=False,synthetic_Owner_mutations=False,entrypoint="entry",limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,VM_steps=20000000),files=[])
try:
 specifications=[
  ("runtime",RUNTIME,16566376,"a8345543ca97ba779bb4bd0491c7f556b665f2f2691d749af9f45e06b3a70217"),
  ("VM",VMFILE,7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
  ("before",Q/"actual-v1/result/native-before-failed-step.owner.gz",4201,"80125873297bae0c88ad559f3c875ac811bebfde92874722b0a92f1f886b3508"),
  ("after",Q/"actual-v1/result/native-after-failed-step.owner.gz",4201,"80125873297bae0c88ad559f3c875ac811bebfde92874722b0a92f1f886b3508"),
  ("frame811",Q/"actual-v1/result/frame-811.complete-owner.gz",4201,"80125873297bae0c88ad559f3c875ac811bebfde92874722b0a92f1f886b3508"),
  ("request",Q/"actual-v1/result/failed-step.request.body",96,"38d0b2e32a35c3f3183dfc8f609b6efeacb7360df467da02edc578969238988d"),
  ("response",Q/"actual-v1/result/failed-step.response.body",32,"118321a822f550b7f9973a109a508e58d71feb5b4ce7306245305df01895490e")]
 loaded={};report["inputs_before"]=[]
 for n,p,size,sha in specifications:loaded[n],x=bind(p,size,sha);report["inputs_before"].append(x)
 owner=gzip.decompress(loaded["before"]);native_after=gzip.decompress(loaded["after"])
 need(pin(owner)==dict(bytes=436880,sha256="86a3753b92fa092cb27057c2019ac5961bdcf241421732778c8f153685e6cbea",git_blob_sha="d917ea0bf58edcf4dcb1dc8e1907a557fa5cd26e"),"whole actual lawful Owner")
 need(gzip.decompress(loaded["frame811"])==owner,"complete frame811 and pre812 Owner equality")
 need(struct.unpack_from("<8Q",loaded["request"],32)==(92,4311744515,0,0,0,0,0,0),"exact original public92 request")
 text=loaded["runtime"].decode();found=list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",text,re.S));texts={m[1]:m[0]for m in found};need(len(texts)==len(found)==4756,"complete actual source population")
 sp=importlib.util.spec_from_file_location("unchanged_original_HIA_VM",VMFILE);V=importlib.util.module_from_spec(sp);sp.loader.exec_module(V)
 class BlockCounts(collections.Counter):
  def __init__(self,m):super().__init__();self.vm=m
  def __setitem__(self,key,value):super().__setitem__(key,value);self.vm.last_blocks[key[0]]=key[1]
 class TraceVM(V.VM):
  def __init__(self,*a,**k):super().__init__(*a,**k);self.events=[];self.first_terror=None;self.last_blocks={};self.blocks=BlockCounts(self)
  def run(self,name,values):
   depth=len(self.stack);steps=self.steps
   args=[dict(buffer_bytes=len(v))if isinstance(v,(bytes,bytearray,memoryview))else str(v)for v in values]
   if name=="terror"and values[1]!=0 and struct.unpack_from("<Q",values[0],0)[0]==0 and self.first_terror is None:
    self.first_terror=dict(function=name,code=str(values[1]),steps=self.steps,caller_stack=list(self.stack),caller_blocks=[dict(function=n,block=self.last_blocks.get(n))for n in self.stack],owner=pin(bytes(values[0])))
    report["files"].append(emit("FIRST_TERROR_BEFORE.owner.gz",gzip.compress(bytes(values[0]),compresslevel=1,mtime=0)))
   result=super().run(name,values)
   if re.search(r"entry$|entry_v1$|gradient|census|binding|graph_collect|finish_command|to_view_sync|terror|reference_counts|descriptor_valid|owned_rankn_adam_plain",name):
    need(len(self.events)<200000,"bounded complete selected-call trace")
    self.events.append(dict(function=name,depth=depth,args=args,result=str(result),start_steps=steps,end_steps=self.steps,return_block=self.last_blocks.get(name)))
   return result
 cv=V.VM(texts,maximum_steps=2000000);cs=bytearray(owner)
 count=cv.run("getw",[cs,8]);need(count==34,"actual native descriptor census")
 fields={"rank":0,"count":8,"storage":16,"offset":24,"requires":32,"kind":40,"parent0":48,"parent1":56,"root":64,"edge0":72,"edge1":80,"graph":88,"public":200,"total":208,"version":216,"storage_uid":224,"nbytes":240,"live":304,"private":312,"uid":320,"active":360,"gradient":384,"gradient_uid":392,"gradrefs":400,"view":408,"dtype":576,"saved":584,"saved_uid":592,"held":600,"scratch":616,"base":640,"base_uid":648,"base_version":656,"view_flags":664}
 def census(buf):
  out=[]
  for n in range(1,count):
   p=cv.run("dptr",[buf,n]);out.append(dict(node=n,pointer=str(p),fields={k:str(cv.run("getw",[buf,(p+o)&V.MASK]))for k,o in fields.items()}))
  return out
 report["descriptor_census_before"]=census(cs);need(bytes(cs)==owner,"full original Owner census read-only")
 vm=TraceVM(texts,maximum_steps=20000000);state=bytearray(owner);output=bytearray(1048576);scratch=bytearray(1048576)
 value=vm.run("entry",[loaded["request"],output,state,scratch])
 report.update(source_return=value,source_status_word=struct.unpack_from("<Q",state,0)[0],source_response=pin(bytes(output[:value])),native_response=pin(loaded["response"]),source_response_equals_native=bytes(output[:value])==loaded["response"],source_working_Owner=pin(bytes(state)),native_before=pin(owner),native_after=pin(native_after),native_before_after_equal=owner==native_after,source_working_Owner_equals_native_after=bytes(state)==native_after,scratch_all_zero=not any(scratch),steps=vm.steps,first_terror=vm.first_terror)
 report["descriptor_census_after"]=census(state)
 report["files"].append(compressed("COMPLETE_SOURCE_VM_TRACE.json.gz",dict(calls=dict(vm.calls),blocks=[dict(function=n,block=b,count=c)for(n,b),c in vm.blocks.items()],returns=vm.returns,stores=vm.stores,selected_full_call_events=vm.events,first_terror=vm.first_terror,steps=vm.steps)))
 report["files"].append(compressed("ALL_EXECUTED_COMPLETE_FUNCTIONS.json.gz",{n:dict(content=pin(texts[n].encode()),complete_body=texts[n])for n in sorted(vm.calls)}))
 report["files"].append(emit("SOURCE_VM_WORKING_AFTER.owner.gz",gzip.compress(bytes(state),compresslevel=1,mtime=0)));report["files"].append(emit("SOURCE_VM_RESPONSE.body",bytes(output[:value])))
 need(value==32 and bytes(output[:value])==loaded["response"]and vm.first_terror is not None and vm.first_terror["code"]=="9","complete original public response and first actual SOURCE terror9")
 need(vm.calls["gradient_object_command"]==1,"actual public gradient object command reached exactly once")
 for x in report["inputs_before"]:
  b,z=bind(Path(x["path"]),x["content"]["bytes"],x["content"]["sha256"]);need(z==x,"whole actual original identity unchanged")
 report["status"]="PASS_EXACT_PUBLIC_ENTRY_RESPONSE_AND_FIRST_TERROR9"
except BaseException as e:
 report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
 if "vm"in locals():
  report["partial_steps"]=vm.steps;report["first_terror"]=vm.first_terror
  report["files"].append(compressed("FAILED_COMPLETE_SOURCE_VM_TRACE.json.gz",dict(calls=dict(vm.calls),blocks=[dict(function=n,block=b,count=c)for(n,b),c in vm.blocks.items()],returns=vm.returns,stores=vm.stores,selected_full_call_events=vm.events,first_terror=vm.first_terror,steps=vm.steps)))
finally:
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 if report["CPU_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_ORIGINAL_RESOURCE_BOUND"
 signal.alarm(0);p=emit("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],REPORT=p,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],source_return=report.get("source_return"),source_response_equals_native=report.get("source_response_equals_native"),first_terror=report.get("first_terror"),failure=report.get("failure"))),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
