#!/usr/bin/env python3
"""Read-only original HIA predicates on five immutable, lawfully captured Owners."""
import gzip,hashlib,importlib.util,json,lzma,os,re,resource,signal,sys,time,traceback,zlib
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1")
PARENT=Path("/home/qq/HeptaTorch-work/polynomial-a79-backward-integration-r68-v1/result-v1/package/source82/tools/current_runtime/source/runtime.hepta")
NEW=ROOT/"source-result-v1/package/source82/tools/current_runtime/source/runtime.hepta"
OUT=ROOT/"actual-patched-readonly-owners-v1"
CASES=(32,36,48,52,56)
ROOTS=(("normalization_cast_layout_valid_r46_v1",1),("normalization_cast_dense_header_r46_v1",1),("normalization_cast_local_r46_v1",1),("normalization_cast_graph_r46_v1",2))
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
 ms=list(re.finditer(rb"^fn ([A-Za-z_0-9]+)\(",raw,re.M))
 return{m[1].decode():raw[m.start():(ms[i+1].start()if i+1<len(ms)else len(raw))].decode()for i,m in enumerate(ms)}
def alarm(signum,frame):raise TimeoutError("original120 wall deadline")
def guard():need(time.monotonic()-START<120,"original120 wall deadline")
def gunzip(b):
 d=zlib.decompressobj(31);raw=d.decompress(b)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,"complete single gzip CRC/EOF");return raw
START=time.monotonic();CPU=time.process_time()
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120)
OUT.mkdir(exist_ok=False)
report=dict(schema="heptatorch.cast14.channels-last.captured-owner-patched-readonly-VM.v1",status="FAIL",limits=LIMITS,cases=[],VM_steps_total=0,new_native_processes=0,Owner_mutation=False,malformed_inputs=False,full_application_or_whole_Owner_qualification=False,old_failures_unchanged=True)
rc=1
try:
 need(os.nice(0)==19,"original nice19")
 patch=json.loads(read(ROOT/"PATCH.v1.json",dict(bytes=16962,sha256="620b8926d36391b9b4bf482f9664665273334b712042970df5df26c638659576")))
 before=read(PARENT,dict(bytes=16382745,sha256="df39348008989a582657798391deb646e43caa846d3a1afe6f9f091b9efd864f"))
 after=read(NEW,dict(bytes=16383943,sha256="c8e33ae470b9c0848c16416653b07fe820eb89e93fdd1cb34fdff1d8bfb24dd1"))
 old,new=funcs(before),funcs(after)
 need(len(old)==len(new)==4711 and old.keys()==new.keys(),"whole function population")
 changed=[n for n in old if old[n]!=new[n]]
 need(changed==["normalization_cast_layout_valid_r46_v1"],"one exact changed complete body")
 need(before.count(old[changed[0]].encode())==1 and before.replace(old[changed[0]].encode(),new[changed[0]].encode(),1)==after,"complete runtime forward")
 need(after.replace(new[changed[0]].encode(),old[changed[0]].encode(),1)==before,"complete runtime reverse")
 need(pin(old[changed[0]].encode())["sha256"]=="5fc213f3594f7b7128ee6ffe06a510609ca4f39c7e4d44ac9e6f01770f2d61ec" and pin(new[changed[0]].encode())["sha256"]=="84cde991634622926ee4006f630295f75f3df81a3245c4e5d99d7088699322c3","fixed full body pair")
 vp=ROOT/"diagnostic-inputs-v1/ORIGINAL_SOURCE_VM.py";op=ROOT/"diagnostic-inputs-v1/owner_observer.py"
 read(vp,dict(bytes=7092,sha256="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"))
 read(op,dict(bytes=14175,sha256="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"))
 read(ROOT/"diagnostic-inputs-v1/owner_client.py",dict(bytes=9780,sha256="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"))
 V=module(vp,"cast14_fixed_VM");O=module(op,"cast14_fixed_observer")
 gate=json.loads(read(ROOT/"source-gate-v1/REPORT.json",dict(bytes=60250,sha256="a49ab9c08275f17b89acb59900af2ac9a8d8fabc1acdd0e79e6b3e6f5cc96910")))
 need(gate["status"]=="PASS_ORIGINAL_FULL113_FULL64_SOURCE_ONLY"and gate["runtime"]==pin(after)and gate["all64_imported_call_instructions"]==27758,"actual original source gate binding")
 report.update(parent_runtime=pin(before),runtime=pin(after),changed_complete_function=changed[0],unchanged_complete_functions=4710,all64_imported_calls=27758)
 class TraceVM(V.VM):
  def __init__(self):
   super().__init__(new,maximum_steps=20000000-report["VM_steps_total"]);self.events=[]
  def run(self,name,values):
   self.events.append(dict(event="enter",function=name,depth=len(self.stack),arguments=[{"observed_owner_bytes":len(x),"reference":"exact immutable lawful capture"}if isinstance(x,(bytes,bytearray,memoryview))else x for x in values]))
   result=super().run(name,values);self.events.append(dict(event="return",function=name,depth=len(self.stack),result=result));return result
  def op(self,op,a,attr,outputs):
   if op in("buffer.store","buffer.fill_range"):raise V.SourceTrap("read-only diagnostic reached a production write")
   return super().op(op,a,attr,outputs)
 for case in CASES:
  guard();directory=ROOT/("actual-lawful-prefix-v1"if case==32 else"actual-lawful-prefix-remaining4-v1")/("case-%03d"%case)
  captured=json.loads(read(directory/"CASE_REPORT.json"))
  need(captured["case"]==case and captured["normal_native_finish"]is True and captured["remaining_children"]==[],"original legitimate prefix normal EOF")
  need(captured["original_refusal_preserved_complete_owner"]is True and captured["native_close"]["exit_code"]==0 and captured["native_close"]["clean_eof"]is True,"original refusal/close evidence")
  records=captured["captures"];need(len(records)==2,"whole before/after observations")
  need(all(records[0][k]==records[1][k]for k in("raw","sha256","pointer","length","live")),"original before-after full Owner equality")
  owners=[]
  for record in records:
   compressed=read(directory/"owners"/record["raw"]);d=lzma.LZMADecompressor();owner=d.decompress(compressed)
   need(d.eof and not d.unused_data and len(owner)==record["length"]and hashlib.sha256(owner).hexdigest()==record["sha256"],"whole immutable Owner XZ inverse")
   census=json.loads(read(directory/"owners"/record["census"]["path"],{k:record["census"][k]for k in("bytes","sha256")}))
   mem=O.Memory(owner)
   tables={str(kind):{str(token):list(row)for token,row in O.live_rows(mem,kind).items()}for kind in range(1,9)}
   nodes={}
   for index in range(1,mem.q(8)):
    words=O.indexed_node(mem,index);need(words[38]in(0,1),"original descriptor live-domain")
    if words[38]:nodes[str(index)]=list(words)
   need(tables==census["all_eight_live_tables"]and nodes==census["all_live_descriptors84"]and mem.live_counts()==census["live_counts"],"complete8 tables and all84 words match captured census")
   owners.append(owner)
  need(owners[0]==owners[1],"complete immutable Owner equality")
  owner=owners[0];mem=O.Memory(owner);node=captured["output_node"];words=O.indexed_node(mem,node)
  need(list(words)==captured["actual_output_descriptor84"]and list(O.indexed_node(mem,captured["parent_node"]))==captured["actual_parent_descriptor84"],"full original descriptors")
  row=dict(case=case,original_capture_status=captured["status"],observed_owner=pin(owner),output_node=node,parent_node=captured["parent_node"],actual_output_descriptor84=list(words),actual_parent_descriptor84=captured["actual_parent_descriptor84"],observations=[])
  report["cases"].append(row);dest=OUT/("case-%03d"%case);dest.mkdir()
  for name,want in ROOTS:
   guard();oldrow=next(x for x in captured["source_observations"]if x["function"]==name)
   oldraw=gunzip(read(Path(oldrow["complete_trace"]["path"]),oldrow["complete_trace"]["content"]));need(pin(oldraw)==oldrow["decoded"],"full original read-only trace pin")
   trace=json.loads(oldraw);need(trace["result"]==oldrow["result"]==0 and trace["observed_owner"]==pin(owner)and trace["production_stores"]==[],"original failure predicate exact observed Owner")
   vm=TraceVM();result=None;failure=None
   try:result=vm.run(name,[owner,node])
   except BaseException as e:failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
   report["VM_steps_total"]+=vm.steps
   unchanged=[f for f in vm.calls if f!=changed[0]]
   need(all(new[f]==old[f]for f in unchanged),"all unchanged callee bodies")
   evidence=dict(schema="heptatorch.cast14.captured-owner.full-patched-readonly-trace.v1",case=case,function=name,arguments=[node],observed_owner=pin(owner),expected=want,result=result,failure=failure,steps=vm.steps,calls=dict(vm.calls),blocks=[dict(function=f,block=b,visits=n)for(f,b),n in sorted(vm.blocks.items())],returns=vm.returns,events=vm.events,production_stores=vm.stores,unchanged_callee_bodies=unchanged)
   tr=enc(evidence);packed=gzip.compress(tr,compresslevel=1,mtime=0);need(gunzip(packed)==tr,"whole trace gzip inverse")
   row["observations"].append(dict(function=name,old_result=0,new_result=result,expected=want,steps=vm.steps,trace=put(dest/(name+".trace.json.gz"),packed),decoded=pin(tr)))
   need(failure is None and result==want and not vm.stores,"exact scoped predicate result")
   need(owner==owners[1],"all original Owner bytes unchanged")
  row["status"]="PASS_FOUR_READONLY_PREDICATES";put(dest/"CASE_REPORT.json",enc(row))
  print(json.dumps(dict(case=case,status=row["status"],results=[x["new_result"]for x in row["observations"]]),sort_keys=True),flush=True)
 report["input_bindings_before"]=[WATCHED[k]for k in sorted(WATCHED)]
 for p,w in list(WATCHED.items()):read(p,w["content"])
 report["all_input_bytes_and_physical_after_equal"]=True;guard()
 report.update(status="PASS_FIVE_LEGAL_CAPTURED_OWNERS_TWENTY_READONLY_PREDICATES",CPU_seconds=time.process_time()-CPU,wall_seconds=time.monotonic()-START,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 need(report["CPU_seconds"]<=90 and report["wall_seconds"]<=120 and report["VM_steps_total"]<=20000000,"original bounded VM budget")
 rc=0
except BaseException as e:
 report.update(status="FAIL_READONLY_SOURCE_VALIDATION",failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),CPU_seconds=time.process_time()-CPU,wall_seconds=time.monotonic()-START,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
finally:
 signal.alarm(0);put(OUT/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","CPU_seconds","wall_seconds","VM_steps_total","maxrss_KiB","failure")},sort_keys=True),flush=True)
raise SystemExit(rc)
