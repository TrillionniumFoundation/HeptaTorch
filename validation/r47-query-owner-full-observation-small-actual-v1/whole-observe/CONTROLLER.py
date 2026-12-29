"""Whole frozen Owner HIA observation on one existing captured F16 graph lease.
This is an observation, not a SOURCE/native or full-population model admission.
"""
import base64,copy,hashlib,json,lzma,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
MASK=(1<<64)-1
def need(x,m):
 if not x:raise AssertionError(m)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def pin(x):return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
def read(p,expected):
 p=Path(p);need(p.is_absolute(),"fixed absolute input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable whole input")
 finally:os.close(fd)
 need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"exact whole input pin "+str(p));return b
def put(p,b):
 with open(p,"xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p,pin(b))==b,"full output readback");return dict(path=str(p),**pin(b))
def unzip(packed,expected):
 d=zlib.decompressobj();raw=d.decompress(packed,expected["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==expected,"single exact complete zlib stream")
 return raw
def stamp():return dict(wall_ns=time.time_ns(),cpu_ns=time.process_time_ns())
q=json.loads(sys.argv[1]);resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
started=stamp();O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
R=dict(schema="r47.query-owner.whole-current-body-observation.v1",status="STARTED_OBSERVATION_ONLY",started=started,HIA_executed=False,limits=dict(cpu_seconds=60,memory_bytes=2147483648,alarm_seconds=90),native_executed=False,compiler_executed=False,SOURCE_qualification=None,full_Owner_model_qualification=None,native_performance_qualification=None)
error=None;proof=dict(phases=[],observations=[])
try:
 put(O/"CONTROLLER.py",q["controller_utf8"].encode());put(O/"REQUEST.raw.json",sys.argv[1].encode())
 packed=read(q["closure"]["compressed"]["path"],q["closure"]["compressed"]);cr=unzip(packed,q["closure"]["decoded"]);closure=json.loads(cr)
 need(closure["runtime"]==q["runtime"]and closure["full_current_runtime_functions"]==4460,"fixed complete source identity")
 old=closure["functions"];root=closure["roots"]["native_f32_graph_external_owner_r46_v1"]
 need({k:old[root][k]for k in("bytes","sha256")}==q["target_body"],"complete frozen 12943-byte Owner body")
 source=q["original_VM_utf8"].encode();need(pin(source)==q["original_VM"],"unchanged original complete VM")
 V=types.ModuleType("_original_whole_body_observer_VM");exec(compile(source,"SOURCE_MODEL.original.py","exec"),V.__dict__)
 methods={n:getattr(V.VM,n)for n in vars(V.VM)if isinstance(getattr(V.VM,n),types.FunctionType)};primitives=copy.deepcopy(V.PRIMITIVES)
 mapping={key:"observation_"+row["owner"]+"__"+row["name"]for key,row in old.items()}
 need(len(set(mapping.values()))==len(mapping),"one exact complete namespace mapping")
 functions={};relation={}
 for key,row in old.items():
  before=row["whole_utf8"];need(pin(before.encode())=={k:row[k]for k in("bytes","sha256")},"whole current physical body")
  call_map={}
  for site in row["call_sites"]:
   dest=site["owner"]+"::"+site["name"];need(dest in old,"complete physical call closure")
   need(site["name"]not in call_map or call_map[site["name"]]==mapping[dest],"one original local/import resolution")
   call_map[site["name"]]=mapping[dest]
  found=re.findall(r'"function"\s*:\s*"(\w+)"',before)
  need(len(found)==len(row["call_sites"])and set(found)==set(call_map),"all actual literal callee sites")
  def rename(m):
   name=m[1];return m[0][:m.start(1)-m.start()]+call_map[name]+m[0][m.end(1)-m.start():]
  after=re.sub(r'"function"\s*:\s*"(\w+)"',rename,before)
  head="fn "+row["name"]+"(";newhead="fn "+mapping[key]+"("
  need(after.count(head)==1,"unique whole definition header");after=after.replace(head,newhead,1)
  reverse={v:k for k,v in call_map.items()};need(len(reverse)==len(call_map),"one complete inverse callee map")
  def unrename(m):
   name=m[1];need(name in reverse,"exact mapped call, no prefix admission")
   return m[0][:m.start(1)-m.start()]+reverse[name]+m[0][m.end(1)-m.start():]
  need(after.count(newhead)==1,"unique complete namespaced definition")
  back=re.sub(r'"function"\s*:\s*"(\w+)"',unrename,after).replace(newhead,head,1)
  need(back==before,"whole per-function namespace inverse")
  need(mapping[key]not in V.PRIMITIVES and not mapping[key].startswith("r43_local_getw_")and mapping[key]!="selfmul_getw_capacity_pub4_v1","all actual HIA bodies execute, no read shortcut")
  functions[mapping[key]]=after
  relation[key]=dict(original=dict(whole_utf8=before,**pin(before.encode())),namespaced=dict(whole_utf8=after,**pin(after.encode())),callee_mapping=call_map,whole_inverse=True)
 functions=types.MappingProxyType(functions)
 for name,expected in q["existing_loop_callees"].items():
  actual=[r for r in old.values()if r["name"]==name]
  need(len(actual)==1 and {k:actual[0][k]for k in("bytes","sha256")}==expected,"existing page-cache loop helper equals full physical closure "+name)
 proof["phases"].append(dict(name="whole_namespace_and_callee_identity",**stamp()))
 opacked=read(q["owner"]["compressed"]["path"],q["owner"]["compressed"])
 d=lzma.LZMADecompressor(memlimit=67108864);owner=d.decompress(opacked,max_length=q["owner"]["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and pin(owner)==q["owner"]["decoded"],"complete original captured Owner stream")
 fixture_raw=read(q["fixture_proof"]["path"],q["fixture_proof"]);fixture=json.loads(fixture_raw)
 f=next(t for t in fixture["tasks"]if t["task"]==3);need(f["selected"]["full_raw_owner_identity"]==pin(owner),"same actual captured buffer")
 need(f["selected"]["unique_original_checkpoint_to_raw_link"]is None,"missing checkpoint index link remains open")
 census=json.loads(f["selected"]["full_census"]["whole_utf8"]);need(census["next_node"]==2889 and len(census["all_live_descriptors84"])==8,"actual historical/live descriptor counts")
 handle=q["handle"];holder=census["all_live_descriptors84"]["2877"];target=census["all_live_descriptors84"]["2874"]
 need(handle==holder[24]and holder[5]==63325 and holder[6]==2874 and target[72]==5 and target[5]==0,"actual F16 leaf graph lease")
 need(int.from_bytes(owner[:8],"little")==0,"original Owner error word zero")
 start_pool=139264+144+552*int.from_bytes(owner[139280:139288],"little")
 pages=[]
 for page in range((census["next_node"]+255)//256):
  ptr=int.from_bytes(owner[4096+8*page:4104+8*page],"little");need(ptr>>63==1,"actual relative descriptor page")
  at=start_pool+(ptr&((1<<63)-1));need(0<=at<=len(owner)-172032,"whole descriptor page extent");pages.append((at,at+172032))
 def bucket(at):
  if 4096<=at<6144:return "descriptor_page_directory"
  if 139280<=at<139288:return "live_owner_pool_slots"
  for first,last in pages:
   if first<=at<last:
    off=(at-first)%672
    if 304<=off<312:return "descriptor_active_word"
    if 40<=off<48:return "descriptor_kind_word"
    return "other_descriptor_word"
  return "other_owner_byte"
 class TraceMemory(bytearray):
  def __init__(self,b):super().__init__(b);self.read_trace=[];self.read_categories={};self.write_trace=[]
  def __getitem__(self,k):
   if type(k)is int:
    self.read_trace.append(k);cat=bucket(k);self.read_categories[cat]=self.read_categories.get(cat,0)+1
   return super().__getitem__(k)
  def __setitem__(self,k,v):
   if type(k)is int:self.write_trace.append(dict(index=k,value=v))
   else:self.write_trace.append(dict(start=k.start,stop=k.stop,step=k.step,bytes=len(v)))
   return super().__setitem__(k,v)
 class Observed(V.VM):
  def __init__(self,fn,raw):
   super().__init__(fn,raw);self.memory=TraceMemory(self.memory);self.frames=[];self.stats={}
  def call(self,name,args):
   before_cpu=time.process_time_ns();before_steps=self.steps;before_reads=self.reads;frame=[0,0,0];self.frames.append(frame)
   try:return super().call(name,args)
   finally:
    elapsed=time.process_time_ns()-before_cpu;steps=self.steps-before_steps;reads=self.reads-before_reads
    need(self.frames.pop()is frame,"exact observation stack")
    if self.frames:self.frames[-1][0]+=elapsed;self.frames[-1][1]+=steps;self.frames[-1][2]+=reads
    row=self.stats.setdefault(name,dict(calls=0,inclusive_cpu_ns=0,exclusive_cpu_ns=0,inclusive_steps=0,exclusive_steps=0,inclusive_reads=0,exclusive_reads=0))
    row["calls"]+=1;row["inclusive_cpu_ns"]+=elapsed;row["exclusive_cpu_ns"]+=elapsed-frame[0]
    row["inclusive_steps"]+=steps;row["exclusive_steps"]+=steps-frame[1];row["inclusive_reads"]+=reads;row["exclusive_reads"]+=reads-frame[2]
 def execute(cls,label):
  v=cls(functions,owner);start=stamp();answer=v.call(mapping[root],[1,handle]);finished=stamp()
  need(answer==1 and bytes(v.memory)==owner,"complete current Owner result and all captured bytes unchanged")
  row=dict(label=label,answer=answer,initial=pin(owner),final=pin(bytes(v.memory)),steps=v.steps,reads=v.reads,calls=v.calls,started=start,finished=finished,cpu_elapsed_ns=finished["cpu_ns"]-start["cpu_ns"],wall_elapsed_ns=finished["wall_ns"]-start["wall_ns"])
  return v,row
 R["HIA_executed"]=True
 print(json.dumps(dict(phase="whole-HIA-starting",functions=len(functions),next_node=2889,live_descriptors=8),sort_keys=True),flush=True)
 plain,a=execute(V.VM,"unchanged original VM, all current HIA bodies");proof["observations"].append(a)
 put(O/"BASELINE.json",enc(a));print(json.dumps(dict(phase="baseline-complete",cpu_ns=a["cpu_elapsed_ns"],steps=a["steps"],reads=a["reads"]),sort_keys=True),flush=True)
 observed,z=execute(Observed,"same original VM with observation counters");proof["observations"].append(z)
 need(a["answer"]==z["answer"]and a["final"]==z["final"]and a["steps"]==z["steps"]and a["reads"]==z["reads"]and a["calls"]==z["calls"],"complete baseline/observed state, result and all dynamic counters equal")
 need(not observed.memory.write_trace and len(observed.memory.read_trace)==observed.reads,"all physical byte reads counted, no writes")
 need({n:r["calls"]for n,r in observed.stats.items()}==observed.calls,"all function entries independently observed")
 need(all(getattr(V.VM,n)is m for n,m in methods.items())and V.PRIMITIVES==primitives,"original VM executable methods and complete primitive table untouched")
 proof.update(schema="r47.query-owner.whole-body-observation-proof.v1",closure=q["closure"],original_VM=dict(whole_utf8=source.decode(),**pin(source)),namespace_relations=relation,existing_page_cache_context=q["existing_page_cache_context"],existing_loop_callees=q["existing_loop_callees"],actual_owner=q["owner"],fixture_read_proof=q["fixture_proof"],checkpoint_to_raw_link=None,full_function_statistics=observed.stats,ordered_byte_reads=observed.memory.read_trace,byte_read_categories=observed.memory.read_categories,byte_writes=observed.memory.write_trace,methods_unchanged=True,qualification=None)
 raw=enc(proof);compressed=zlib.compress(raw,1);pd=put(O/"COMPLETE_OBSERVATION_PROOF.json.zlib",compressed)
 reverse_names={v:k for k,v in mapping.items()}
 statistics={reverse_names[n]:r for n,r in observed.stats.items()}
 top=sorted(statistics.items(),key=lambda x:(-x[1]["exclusive_cpu_ns"],x[0]))[:20]
 R.update(status="PASS_WHOLE_CURRENT_OWNER_OBSERVATION_ONLY",HIA_executed=True,existing_fixture_identity=pin(owner),original_VM=pin(source),whole_body=q["target_body"],runtime=q["runtime"],namespace_functions=len(functions),target_node=2874,holder_node=2877,handle=handle,next_node=2889,live_descriptors=8,baseline=a,observed=z,all_results_full_bytes_calls_steps_reads_equal=True,byte_read_categories=observed.memory.read_categories,top_function_exclusive_cpu=top,full_function_statistics=statistics,proof=dict(compressed=pd,decoded=pin(raw)),interpretation="Interpreter CPU and complete HIA counts only. Observer timing includes its tracing overhead; neither timing is a native benchmark. No candidate optimization is evaluated.")
except BaseException as e:
 error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc());R.update(status="FAIL_WHOLE_CURRENT_OWNER_OBSERVATION",error=error)
R.update(finished=stamp(),python=dict(executable=sys.executable,version=sys.version),max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,whole_original_populations_reexecuted=False)
rr=put(O/"REPORT.json",enc(R));signal.alarm(0);print(json.dumps(dict(status=R["status"],error=error,report=rr),sort_keys=True),flush=True);raise SystemExit(0 if error is None else 1)
