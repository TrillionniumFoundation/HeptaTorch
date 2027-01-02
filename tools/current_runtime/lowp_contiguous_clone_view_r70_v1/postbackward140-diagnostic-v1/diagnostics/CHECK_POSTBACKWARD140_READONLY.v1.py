#!/usr/bin/env python3
"""Read-only HIA predicates on the immutable lawful post-backward140 capture."""
import gzip,hashlib,importlib.util,json,lzma,os,re,resource,signal,sys,time,traceback,zlib
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1")
CAP=ROOT/"actual-lawful-postbackward140-v1"
OUT=ROOT/"actual-readonly-postbackward140-v1"
INPUTS=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/diagnostic-inputs-v1")
SOURCE=ROOT/"clone-view-repair-v1/result-v1/package/source82/tools/current_runtime/source/runtime.hepta"
LIMITS=dict(CPU_seconds=90,wall_seconds=120,outer_wall_seconds=150,address_space_bytes=2147483648,maximum_VM_steps=20000000,nice=19)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete exclusive output")
 need(p.read_bytes()==b,"full output readback")
 return dict(path=str(p),content=pin(b))
def identity(p):
 s=p.stat();return[str(s.st_dev),str(s.st_ino),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns),str(s.st_mode)]
WATCHED={}
def read(p,w=None):
 p=Path(p);v=identity(p);b=p.read_bytes();need(not p.is_symlink()and identity(p)==v,"stable complete input")
 if w:need(all(pin(b)[k]==x for k,x in w.items()),"exact input "+str(p))
 row=dict(path=str(p),content=pin(b),physical_decimal_strings=v)
 if str(p)in WATCHED:need(WATCHED[str(p)]==row,"same input observation")
 WATCHED[str(p)]=row;return b
def module(p,name):
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,p));sys.modules[name]=m;m.__spec__.loader.exec_module(m);return m
def funcs(raw):
 ms=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\(",raw,re.M))
 return{m[1].decode():raw[m.start():(ms[i+1].start()if i+1<len(ms)else len(raw))].decode()for i,m in enumerate(ms)}
def alarm(signum,frame):raise TimeoutError("original120 wall deadline")
def guard():need(time.monotonic()-START<120,"original120 wall deadline")
def gunzip(b):
 d=zlib.decompressobj(31);raw=d.decompress(b)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,"complete single gzip CRC/EOF");return raw
START=time.monotonic();CPU=time.process_time()
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120)
OUT.mkdir(exist_ok=False)
report=dict(schema="heptatorch.lowp-contiguous32.postbackward140-readonly-components.v1",status="FAIL",limits=LIMITS,observations=[],VM_steps_total=0,new_native_processes=0,Owner_mutation=False,malformed_inputs=False,full_application_or_whole_Owner_qualification=False,old_failures_unchanged=True)
rc=1
try:
 need(os.nice(0)==19,"original nice19")
 source=read(SOURCE,dict(bytes=16419917,sha256="4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533"));texts=funcs(source);need(len(texts)==4723,"fixed full runtime population")
 capture=json.loads(read(CAP/"REPORT.json",dict(bytes=113246,sha256="809378eea53cab3c8b63f8609200285e134e2dbf84cc4871aa901c58b9bd9681")))
 need(capture["status"]=="PASS_NEW140_POSTBACKWARD_EXACT_LAWFUL_PREFIX_AND_IMMUTABLE_OWNER_CAPTURE"and len(capture["cases"])==1 and not capture["final_children"],"actual unique lawful postbackward140 capture")
 captured=json.loads(read(CAP/"case-010/CASE_REPORT.json"));need(captured==capture["cases"][0],"complete exact case report")
 need(captured["case"]==10 and captured["normal_native_finish"]is True and captured["remaining_children"]==[]and len(captured["frames"])==140,"original legitimate prefix normal EOF")
 need(captured["original_refusal_preserved_complete_owner"]is True and captured["native_close"]["exit_code"]==0 and captured["native_close"]["clean_eof"]is True,"original refusal and normal close")
 vp=INPUTS/"ORIGINAL_SOURCE_VM.py";op=INPUTS/"owner_observer.py"
 read(vp,dict(bytes=7092,sha256="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"))
 read(op,dict(bytes=14175,sha256="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"))
 read(INPUTS/"owner_client.py",dict(bytes=9780,sha256="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"))
 V=module(vp,"contiguous32_original_VM");O=module(op,"contiguous32_original_observer")
 records=captured["captures"];need(len(records)==2,"whole before/after observations")
 need(all(records[0][k]==records[1][k]for k in("raw","sha256","pointer","length","live")),"original before-after full Owner equality")
 owners=[];directory=CAP/"case-010"
 for record in records:
  packed=read(directory/"owners"/record["raw"]);d=lzma.LZMADecompressor();owner=d.decompress(packed)
  need(d.eof and not d.unused_data and len(owner)==record["length"]and hashlib.sha256(owner).hexdigest()==record["sha256"],"whole immutable Owner XZ inverse")
  census=json.loads(read(directory/"owners"/record["census"]["path"],{k:record["census"][k]for k in("bytes","sha256")}))
  mem=O.Memory(owner);tables={str(kind):{str(token):list(row)for token,row in O.live_rows(mem,kind).items()}for kind in range(1,9)};nodes={}
  for index in range(1,mem.q(8)):
   words=O.indexed_node(mem,index);need(words[38]in(0,1),"original descriptor live-domain")
   if words[38]:nodes[str(index)]=list(words)
  need(tables==census["all_eight_live_tables"]and nodes==census["all_live_descriptors84"]and mem.live_counts()==census["live_counts"],"complete8 tables and all84 words match captured census")
  owners.append(owner)
 need(owners[0]==owners[1],"complete immutable Owner equality")
 owner=owners[0];mem=O.Memory(owner);node=captured["output_node"];words=O.indexed_node(mem,node)
 need(list(words)==captured["actual_output_descriptor84"]and list(O.indexed_node(mem,captured["parent_node"]))==captured["actual_parent_descriptor84"],"full exact original descriptors")
 report.update(runtime=pin(source),observed_owner=pin(owner),output_node=node,parent_node=captured["parent_node"],all_eight_live_tables=tables,all_live_descriptors84=nodes)
 FOCUS={"half_dtype_audit","halfad2774_geometry","halfclone2806_clone_structure","halfclone2806_node_valid","halfmmad2962_node_valid","u1542_rankn_adview_admit","typed_autograd217_gradient_structure","native_half_cast_fill_audit_r47_v1","native_half_contiguous_view_graph_r70_v1"}
 def val(x):
  if isinstance(x,(bytes,bytearray,memoryview)):return dict(observed_owner_bytes=len(x),reference="exact immutable lawful capture")
  if isinstance(x,tuple):return[val(v)for v in x]
  return x
 class TraceVM(V.VM):
  def __init__(self):
   super().__init__(texts,maximum_steps=20000000-report["VM_steps_total"]);self.events=[]
  def run(self,name,values):
   self.events.append(dict(event="enter",function=name,depth=len(self.stack),arguments=[val(x)for x in values]))
   try:
    result=super().run(name,values);self.events.append(dict(event="return",function=name,depth=len(self.stack),result=val(result)));return result
   except BaseException as e:self.events.append(dict(event="exception",function=name,depth=len(self.stack),error_type=type(e).__name__,message=str(e)));raise
  def op(self,op,a,attr,outputs):
   if op in("buffer.store","buffer.fill_range"):raise V.SourceTrap("read-only diagnostic reached a production write")
   result=super().op(op,a,attr,outputs)
   if self.stack[-1]in FOCUS:self.events.append(dict(event="operation",function=self.stack[-1],depth=len(self.stack),op=op,arguments=[val(x)for x in a],attributes=attr,outputs=outputs,result=val(result)))
   return result
 roots=[("native_half_cast_fill_audit_r47_v1",int(i),None)for i in sorted(nodes,key=int)]
 roots += [(name,actual_node,None)for name,actual_node in [
  ("native_half_contiguous_view_graph_r70_v1",3),
  ("normalization_cast_graph_r46_v1",3),
  ("normalization_cast_graph_r46_v1",1),
  ("normalization_cast_local_r46_v1",3),
  ("normalization_cast_local_r46_v1",2),
  ("normalization_cast_local_r46_v1",1),
  ("halfclone2806_clone_structure",3),
  ("halfclone2806_binding_valid",1),
  ("halfclone2806_binding_valid",3),
  ("halfclone2806_gradient_value_valid",8),
  ("halfad2774_geometry",1),
  ("halfad2774_geometry",8),
  ("halfad2774_leaf_valid",1),
  ("u1542_rankn_adview_admit",1),
  ("r57_rankn_half_bound_leaf_audit_v1",1),
  ("adam_rankn_lowp_owner_audit_v1",1),
  ("scanad3845_leaf_strict",1),
  ("strided60015_gradient_structure",8),
  ("rankn_i64_default_dense",8),
  ("typed_autograd217_gradient_structure",8)
 ]]
 FOCUS.update(name for name,_,_ in roots)
 invoked=set()
 for serial,(name,actual_node,want)in enumerate(roots):
  guard();vm=TraceVM();result=None;failure=None
  try:result=vm.run(name,[owner,actual_node])
  except BaseException as e:failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
  report["VM_steps_total"]+=vm.steps;invoked.update(vm.calls)
  evidence=dict(schema="heptatorch.lowp-contiguous32.original-readonly-component-full-trace.v2",function=name,arguments=[actual_node],observed_owner=pin(owner),expected=want,result=result,failure=failure,steps=vm.steps,calls=dict(vm.calls),blocks=[dict(function=f,block=b,visits=n)for(f,b),n in sorted(vm.blocks.items())],returns=vm.returns,events=vm.events,production_stores=vm.stores)
  tr=enc(evidence);packed=gzip.compress(tr,compresslevel=1,mtime=0);need(gunzip(packed)==tr,"whole trace gzip inverse")
  report["observations"].append(dict(function=name,node=actual_node,result=result,expected=want,failure=failure,steps=vm.steps,trace=put(OUT/("%02d-%s.trace.json.gz"%(serial,name)),packed),decoded=pin(tr)))
  need(failure is None and isinstance(result,int)and result in(0,1,2)and not vm.stores,"complete read-only predicate observation; zero remains refusal")
  need(owner==owners[1],"all original Owner bytes unchanged")
  print(json.dumps(dict(function=name,node=actual_node,result=result,expected=want,steps=vm.steps)),flush=True)
 body={f:texts[f]for f in sorted(invoked)};report["complete_invoked_source_bodies"]=put(OUT/"INVOKED_SOURCE_BODIES.json",enc(body))
 report["input_bindings_before"]=[WATCHED[k]for k in sorted(WATCHED)]
 for p,w in list(WATCHED.items()):read(p,w["content"])
 report["all_input_bytes_and_physical_after_equal"]=True;guard()
 report.update(status="PASS_READONLY_POSTBACKWARD140_COMPONENT_OBSERVATIONS",CPU_seconds=time.process_time()-CPU,wall_seconds=time.monotonic()-START,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 need(report["CPU_seconds"]<=90 and report["wall_seconds"]<=120 and report["VM_steps_total"]<=20000000,"original bounded VM budget");rc=0
except BaseException as e:
 report.update(status="FAIL_READONLY_SOURCE_DIAGNOSTIC",failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),CPU_seconds=time.process_time()-CPU,wall_seconds=time.monotonic()-START,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
finally:
 signal.alarm(0);put(OUT/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","CPU_seconds","wall_seconds","VM_steps_total","maxrss_KiB","failure")},sort_keys=True),flush=True)
raise SystemExit(rc)
