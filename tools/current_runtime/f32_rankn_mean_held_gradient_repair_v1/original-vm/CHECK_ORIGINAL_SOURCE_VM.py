import collections,gzip,hashlib,importlib.util,json,os,re,resource,signal,sys,time,traceback
from pathlib import Path
Q=Path("/home/qq/HeptaTorch-work/precision-mean-backward-case04-public53-r75-v1")
RUNTIME=Path("/home/qq/HeptaTorch-work/precision-rankn-mean-backward-r72-v1/result-v5/package/source82/tools/current_runtime/source/runtime.hepta")
VMFILE=Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/controls/ORIGINAL_SOURCE_VM.py")
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)));signal.alarm(120)
start=time.monotonic();cpu=time.process_time();out=Q/"source-vm-diagnostic-v1";out.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")]
def bind(p,n,h):
 a=physical(p);b=p.read_bytes();need(not p.is_symlink()and physical(p)==a and len(b)==n and pin(b)["sha256"]==h,"whole bound input "+str(p));return b,dict(path=str(p),physical_decimal_strings=a,content=pin(b))
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def emit(n,b):
 p=out/n
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output")
 need(p.read_bytes()==b,"complete evidence readback");return dict(path=str(p),content=pin(b))
def compressed(n,value):
 b=enc(value);z=gzip.compress(b,compresslevel=6,mtime=0);need(gzip.decompress(z)==b,"exact trace gzip");p=emit(n,z);p["decoded"]=pin(b);return p
report=dict(schema="heptatorch.mean-case04.first278.exact-source-VM-diagnostic.v1",status="FAIL",native_executed=False,original_application_retried=False,host_callee_cuts=False,limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,VM_steps=20000000),files=[])
try:
 raw,rt=bind(RUNTIME,16508108,"2c2f451fcd15485dd50b4901c1df7014a202476f10076e160bc5bb7233dbca89")
 vb,vi=bind(VMFILE,7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
 ob,oi=bind(Q/"actual-v1/result/native-before-failed-step.owner.gz",3363,"2817fe2a1a4d4a1553ab5c8bfa4e721c3691f0cbaa620f2c705cdfc3c0b3a15e")
 report["inputs_before"]=[rt,vi,oi];owner=gzip.decompress(ob);need(pin(owner)=={"bytes":436880,"sha256":"98531a0d21472c9c91027e5ac69fbd82b913fbcc09e91914518321009537806e","git_blob_sha":"db5e33bd31b48d60cc041f38f8a44c393a81ad66"},"whole native captured Owner")
 text=raw.decode();found=list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",text,re.S));texts={m[1]:m[0]for m in found};need(len(texts)==len(found)==4750,"whole fixed source function population")
 callers={name:body for name,body in texts.items()if '"function":"optimizer_audit"'in body};report["optimizer_audit_callers"]=list(callers)
 report["files"].append(compressed("COMPLETE_PUBLIC53_CALLER_BODIES.json.gz",{n:dict(content=pin(b.encode()),complete_body=b)for n,b in callers.items()}))
 sp=importlib.util.spec_from_file_location("unchanged_original_HIA_VM",VMFILE);V=importlib.util.module_from_spec(sp);sp.loader.exec_module(V)
 class TraceVM(V.VM):
  def __init__(self,*a,**k):super().__init__(*a,**k);self.events=[];self.audit_refusals=[]
  def run(self,name,values):
   depth=len(self.stack);steps=self.steps
   a=[dict(buffer_bytes=len(v))if isinstance(v,(bytes,bytearray,memoryview))else str(v)for v in values]
   result=super().run(name,values)
   if re.search(r"audit|gradient|scanad3845_plain|binding|reference_counts|descriptor_valid|to_view_base",name):
    need(len(self.events)<100000,"bounded complete selected call trace")
    self.events.append(dict(function=name,depth=depth,args=a,result=str(result),start_steps=steps,end_steps=self.steps))
   if ("audit"in name and result==9):self.audit_refusals.append(dict(function=name,depth=depth,args=a,steps=self.steps,caller_stack=list(self.stack)))
   return result
 # Read all descriptor words only through the unchanged source address providers.
 census_vm=V.VM(texts,maximum_steps=2000000);census_owner=bytearray(owner);count=census_vm.run("getw",[census_owner,8]);need(count==16,"exact lawful recorded node census")
 fields={"rank":0,"count":8,"storage":16,"offset":24,"requires":32,"kind":40,"parent0":48,"parent1":56,"root":64,"edge0":72,"edge1":80,"graph":88,"public":200,"total":208,"version":216,"storage_uid":224,"nbytes":240,"live":304,"private":312,"uid":320,"active":360,"gradient":384,"gradient_uid":392,"gradrefs":400,"view":408,"dtype":576,"saved":584,"saved_uid":592,"held":600,"scratch":616,"base":640,"base_uid":648,"base_version":656,"view_flags":664}
 census=[]
 for n in range(1,count):
  p=census_vm.run("dptr",[census_owner,n]);values={k:str(census_vm.run("getw",[census_owner,(p+o)&V.MASK]))for k,o in fields.items()};census.append(dict(node=n,pointer=str(p),fields=values))
 need(bytes(census_owner)==owner,"source read-only census leaves all Owner bytes unchanged");report["descriptor_census"]=census;report["census_steps"]=census_vm.steps
 vm=TraceVM(texts,maximum_steps=20000000);working=bytearray(owner);value=vm.run("optimizer_audit",[working]);report["source_return"]=value;report["steps"]=vm.steps;report["source_status_word"]=vm.run("getw",[working,0]);report["Owner_after"]=pin(bytes(working));report["Owner_before"]=pin(owner);report["Owner_after_equals_native_after"]=bytes(working)==owner
 report["audit_refusals_in_actual_return_order"]=vm.audit_refusals
 report["files"].append(compressed("COMPLETE_SOURCE_VM_TRACE.json.gz",dict(calls=dict(vm.calls),blocks=[dict(function=n,block=b,count=c)for (n,b),c in vm.blocks.items()],returns=vm.returns,stores=vm.stores,selected_full_call_events=vm.events,audit_refusals=vm.audit_refusals,steps=vm.steps)))
 report["files"].append(compressed("ALL_EXECUTED_COMPLETE_FUNCTIONS.json.gz",{n:dict(content=pin(texts[n].encode()),complete_body=texts[n])for n in sorted(vm.calls)}))
 report["files"].append(emit("SOURCE_VM_AFTER.owner.gz",gzip.compress(bytes(working),compresslevel=1,mtime=0)))
 need(value==9 and bytes(working)==owner,"actual original audit status9 and native Owner equality independently reproduced")
 for x in report["inputs_before"]:
  b,z=bind(Path(x["path"]),x["content"]["bytes"],x["content"]["sha256"]);need(z==x,"complete original input identity unchanged")
 report["status"]="PASS_EXACT_SOURCE_AUDIT9_AND_NATIVE_OWNER_MATCH"
except BaseException as e:
 report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
 if "vm"in locals():report["partial_steps"]=vm.steps;report["partial_refusals"]=vm.audit_refusals;report["files"].append(compressed("FAILED_COMPLETE_SOURCE_VM_TRACE.json.gz",dict(calls=dict(vm.calls),blocks=[dict(function=n,block=b,count=c)for(n,b),c in vm.blocks.items()],returns=vm.returns,stores=vm.stores,selected_full_call_events=vm.events,steps=vm.steps)))
finally:
 report["CPU_seconds"]=time.process_time()-cpu;report["wall_seconds"]=time.monotonic()-start
 if report["CPU_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_ORIGINAL_RESOURCE_BOUND"
 signal.alarm(0);p=emit("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],REPORT=p,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure"),audit_refusals=report.get("audit_refusals_in_actual_return_order",report.get("partial_refusals")))),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
