"""Whole current Owner comparison using the already-published address-inline reader.
All original query component populations and exact current110 identities are retained.
Interpreter diagnostic only: the earlier native regression remains explicit.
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
def module(n,b,file):
 m=types.ModuleType(n);m.__file__=file;sys.modules[n]=m;exec(compile(b,file,"exec"),m.__dict__);return m
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
qraw=read(sys.argv[1],dict(bytes=int(sys.argv[3]),sha256=sys.argv[2]));q=json.loads(qraw)
started=stamp();O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
R=dict(schema="r47.query-owner.whole-address-inline-comparison.v1",status="STARTED_OBSERVATION_ONLY",started=started,HIA_executed=False,limits=dict(cpu_seconds=60,memory_bytes=2147483648,alarm_seconds=90),native_executed=False,compiler_executed=False,SOURCE_qualification=None,full_Owner_model_qualification=None,native_performance_qualification=None)
error=None;proof=dict(phases=[],observations=[])
try:
 put(O/"CONTROLLER.py",q["controller_utf8"].encode());put(O/"REQUEST.raw.json",qraw)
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
 control={}
 for name,e in q["original_controls"].items():
  raw=e["whole_utf8"].encode();need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"complete original control "+name);control[name]=raw
 S0=json.loads(control["SPEC.original.json"]);S=json.loads(control["SPEC.current.json"]);U=json.loads(control["UNROLL_SPEC.original.json"]);A=json.loads(control["ADDRESS_SPEC.original.json"]);Ds=json.loads(control["DIRECTORY_SPEC.original.json"]);LS=json.loads(control["DIRECT_LOOP_SPEC.original.json"])
 spec_inverse=json.loads(control["SPEC_PARENT_INVERSE.json"]);original_spec=control["SPEC.original.json"];projected_spec=control["SPEC.current.json"]
 need(original_spec==spec_inverse["whole_before_utf8"].encode()and projected_spec==spec_inverse["whole_after_utf8"].encode(),"both complete explicit parent projection endpoints")
 se=spec_inverse["edit"];need(original_spec.count(se["before_utf8"].encode())==1 and original_spec.replace(se["before_utf8"].encode(),se["after_utf8"].encode(),1)==projected_spec,"exact one parent descriptor projection")
 need(projected_spec.count(se["after_utf8"].encode())==1 and projected_spec.replace(se["after_utf8"].encode(),se["before_utf8"].encode(),1)==original_spec,"exact parent descriptor inverse")
 restored=copy.deepcopy(S);restored["parent_runtime"]=S0["parent_runtime"];need(restored==S0 and S["parent_unit"]==S0["parent_unit"],"only current parent runtime identity changes in model specification")
 for label,name in(("unroll","UNROLL_SPEC.original.json"),("address","ADDRESS_SPEC.original.json"),("directory","DIRECTORY_SPEC.original.json"),("loop","DIRECT_LOOP_SPEC.original.json")):need(pin(control[name])==S["original_components"][label],"complete original component "+label)
 Inline=module("_whole_address_transform",control["ADDRESS_TRANSFORM.original.py"],"ADDRESS_TRANSFORM.original.py")
 X=module("_whole_address_rebase",control["REBASE.py"],"REBASE.py");proof["structural"]=X.verify(S,U,A,Ds,Inline)
 before=control["DIRECTORY_MODEL.original.py"];after=control["DIRECTORY_INLINE_MODEL.py"];inv=json.loads(control["DIRECTORY_MODEL_INVERSE.json"])
 need(before==inv["whole_before_utf8"].encode()and after==inv["whole_after_utf8"].encode()and pin(before)==inv["before"]and pin(after)==inv["after"],"whole original directory model endpoints")
 current=before
 for e in inv["edits"]:
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(current.count(a)==1,"whole directory unique forward");current=current.replace(a,b,1)
 need(current==after,"directory whole forward")
 for e in reversed(inv["edits"]):
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(current.count(b)==1,"whole directory unique inverse");current=current.replace(b,a,1)
 need(current==before,"directory whole inverse")
 proof["directory_control_inverse"]=inv;proof["parent_spec_inverse"]=spec_inverse
 ir=read(q["current_index"]["path"],q["current_index"]);index=json.loads(ir);parents={};parent_pins={}
 for role,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(index[role])==count,"complete original logical file population "+role)
  for relative,d in index[role].items():
   b=read(d["path"],d);parents[role+"/"+relative]=b;parent_pins[role+"/"+relative]=dict(path=d["path"],**pin(b))
 need(len(parents)==110 and len(index["limits"])==14,"all110 current inputs and all14 original limits")
 runtime=parents["source82/tools/current_runtime/source/runtime.hepta"];unit=parents["source82/tools/current_runtime/source/units/scan3920v1_27.hepta"];br=parents["source82/tools/current_runtime/build.py"]
 need(pin(runtime)==q["runtime"]==S["parent_runtime"]and pin(unit)==S["parent_unit"]and pin(br)=={k:q["builder"][k]for k in("bytes","sha256")},"complete current parent and original parser")
 nr,nu,source_relation=X.apply(runtime,unit,S,U,A,Ds,Inline)
 B=module("_whole_address_original_builder",br,q["builder"]["path"]);need(B.LIMITS==index["limits"],"all14 original limits unchanged")
 p=B.parse_source(unit,unit=True);a=B.parse_source(nu,unit=True);rp=B.parse_source(runtime);ra=B.parse_source(nr)
 need(p["signatures"]==a["signatures"]and p["imports"]==a["imports"]and p["exports"]==a["exports"],"all complete unit ABI and import/export definitions unchanged")
 need(set(p["definitions"])==set(a["definitions"])and [n for n in p["definitions"]if p["definitions"][n]!=a["definitions"][n]]==[S["function"]],"one existing whole physical reader changes")
 need(set(rp["definitions"])==set(ra["definitions"])and len(ra["definitions"])==4460 and [n for n in rp["definitions"]if rp["definitions"][n]!=ra["definitions"][n]]==[S["function"]],"all4459 other current whole runtime bodies unchanged")
 need(p["instructions"]==8106 and a["instructions"]==8182<=B.LIMITS["instructions"]and p["blocks"]==1626 and a["blocks"]==1628 and len(a["signatures"])==256 and len(nu)<=B.LIMITS["source_bytes"],"exact current unit capacity without changing original limits")
 need(ra["instructions"]==rp["instructions"]+76 and ra["blocks"]==rp["blocks"]+2 and ra["functions"]==rp["functions"],"complete current runtime structural delta")
 need(a["definitions"][S["function"]]==S["after"]["whole_utf8"].encode()and a["definitions"][S["query_function"]]==S["unchanged_query"]["whole_utf8"].encode(),"exact existing reader and entire unchanged query")
 reader_key="scan3920v1_27::"+S["function"];need(old[reader_key]["whole_utf8"]==S["before"]["whole_utf8"],"exact physical reader in complete443 closure")
 for name,e in {"getw":A["canonical"],**A["dependencies"]}.items():need(rp["definitions"][name]==ra["definitions"][name]==e["whole_utf8"].encode(),"unchanged complete canonical/address dependency "+name)
 original_methods={n:getattr(B,n)for n in vars(B)if isinstance(getattr(B,n),types.FunctionType)}
 source_relation.update(index=dict(path=q["current_index"]["path"],**pin(ir)),all110_parent_pins=parent_pins,original_limits=index["limits"],unit_before=dict(instructions=p["instructions"],blocks=p["blocks"],signatures=len(p["signatures"])),unit_after=dict(instructions=a["instructions"],blocks=a["blocks"],signatures=len(a["signatures"])),runtime_before=dict(instructions=rp["instructions"],blocks=rp["blocks"],functions=rp["functions"]),runtime_after=dict(instructions=ra["instructions"],blocks=ra["blocks"],functions=ra["functions"]),remaining_unit_instruction_slots=10,virtual_source_only=True,physical_current110_unchanged=True)
 proof["current_source_relation"]=source_relation
 proof["phases"].append(dict(name="current110_and_exact_virtual_body_relation",**stamp()))
 print(json.dumps(dict(phase="current110-bound",unit_instructions=8182,remaining_unit_slots=10),sort_keys=True),flush=True)
 R["HIA_executed"]=True
 vm=control["SOURCE_MODEL.original.py"]
 UM=module("_r47_address_combined_unroll_model",control["UNROLL_MODEL.original.py"],"UNROLL_MODEL.original.py")
 AM=module("_r47_address_combined_inline_model",control["ADDRESS_MODEL.original.py"],"ADDRESS_MODEL.original.py")
 DM=module("_r47_address_combined_original_directory",before,"DIRECTORY_MODEL.original.py")
 IM=module("_r47_address_combined_inline_directory",after,"DIRECTORY_INLINE_MODEL.py")
 proof["original_unroll"]=UM.verify(U,vm);proof["original_address"]=AM.verify(A,vm)
 proof["directory_unroll"]=DM.verify(Ds,U,vm);proof["directory_address"]=IM.verify(Ds,A,vm)
 for name,negative in(("original_unroll",5),("original_address",10)):
  p=proof[name];need(len(p["controls"])==202 and len(p["mutation_controls"])==negative and p["status"]=="PASS_202_FULL_HIA_READ_CONTROLS","original complete reader population "+name)
 for name in("directory_unroll","directory_address"):
  p=proof[name];need(p["cases"]==338 and len(p["negative_controls"])==6 and p["status"]=="PASS_COMPLETE_DIRECTORY_HIA_COMPONENT_ONLY","whole directory population "+name)
 joined=[]
 reader_fields=("function","memory_limit","failure_phase","live_slots_decimal","pointer_decimal","outcome","whole_state","byte_read_addresses","reads","before_steps","before_calls")
 for a,b in zip(proof["original_unroll"]["controls"],proof["original_address"]["controls"],strict=True):
  need(all(a[k]==b[k]for k in reader_fields),"same original execution and complete observable reader result")
  need(b["after_calls"]=={S["function"]:1}and a["after_steps"]>=b["after_steps"],"exact removed address calls")
  joined.append(dict(identity={k:a[k]for k in("live_slots_decimal","pointer_decimal","memory_limit")},whole_memory=a["whole_state"],outcome=a["outcome"],ordered_reads=a["byte_read_addresses"],unroll_steps=a["after_steps"],inline_steps=b["after_steps"],unroll_calls=a["after_calls"],inline_calls=b["after_calls"],same_complete_original_endpoint=True))
 proof["reader_transitive_relation"]=dict(cases=joined,all202_exact=True,both_original_models_executed=True)
 joined_directory=[]
 fields=("index_decimal","directory_word_decimal","memory_limit","directory_address_decimal","outcome","whole_state","read_addresses","reads","before_steps","before_calls")
 for a,b in zip(proof["directory_unroll"]["controls"],proof["directory_address"]["controls"],strict=True):
  need(all(a[k]==b[k]for k in fields),"same complete directory baseline and observables")
  need(a["after_steps"]-b["after_steps"]==1 and b["removed_blocks"]==a["removed_blocks"]+1,"exact extra plain address block removed")
  ac=dict(a["after_calls"]);need(ac.pop("object_address")==1 and ac==b["after_calls"],"exact extra plain address call removed")
  joined_directory.append(dict(identity={k:a[k]for k in("index_decimal","directory_word_decimal","memory_limit")},outcome=a["outcome"],whole_memory=a["whole_state"],ordered_reads=a["read_addresses"],unroll_steps=a["after_steps"],inline_steps=b["after_steps"],one_address_call_and_block_removed=True))
 proof["directory_transitive_relation"]=dict(cases=joined_directory,all338_exact=True,both_complete_models_executed=True)
 LM=module("_whole_address_original_loop_verifier",control["LOOP_VERIFY.original.py"],"LOOP_VERIFY.original.py")
 need(pin(control["DIRECT_LOOP_SPEC.original.json"])==Ds["direct_loop_specification"],"complete original loop specification identity")
 proof["original_loop"]=LM.verify(LS);need(len(proof["original_loop"]["concrete_controls"])==2304 and len(proof["original_loop"]["negative_controls"])==6,"all original loop controls and negative population")
 need(all(read(d["path"],d)==parents[k]for k,d in parent_pins.items()),"all110 complete physical parent inputs unchanged after original models")
 need(all(getattr(B,n)is f for n,f in original_methods.items()),"original parser executable functions unchanged")
 proof["phases"].append(dict(name="all_original_query_component_populations_complete",**stamp()))
 print(json.dumps(dict(phase="original-components-complete",loop=2304,loop_mutants=6,reader_cases=[202,202],reader_mutants=[5,10],directory_cases=[338,338],directory_mutants=[6,6]),sort_keys=True),flush=True)
 candidate_functions=dict(functions);candidate_body=S["after"]["whole_utf8"];candidate_mapped=candidate_body.replace("fn "+S["function"]+"(","fn "+mapping[reader_key]+"(",1)
 need(candidate_body.count("fn "+S["function"]+"(")==1 and candidate_mapped.count("fn "+mapping[reader_key]+"(")==1 and candidate_mapped.replace("fn "+mapping[reader_key]+"(","fn "+S["function"]+"(",1)==candidate_body,"whole candidate namespace inverse")
 need(" = call("not in candidate_body and pin(candidate_body.encode())=={k:S["after"][k]for k in("bytes","sha256")},"exact original5322-byte address-inline body")
 candidate_functions[mapping[reader_key]]=candidate_mapped
 need(set(candidate_functions)==set(functions)and [n for n in functions if functions[n]!=candidate_functions[n]]==[mapping[reader_key]],"one complete namespaced reader changes")
 candidate_functions=types.MappingProxyType(candidate_functions)
 proof["candidate_reader"]=dict(original=S["before"],candidate=S["after"],mapped=dict(whole_utf8=candidate_mapped,**pin(candidate_mapped.encode())),full_namespace_inverse=True,only_one_function_changes=True)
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
 class TraceVM(V.VM):
  def __init__(self,fn,raw):
   super().__init__(fn,raw);self.memory=TraceMemory(self.memory);self.reader_depth=0;self.reader_arguments=[];self.entry_trace=[]
  def call(self,name,args):
   inside=bool(self.reader_depth);self.entry_trace.append(dict(name=name,args=list(args),under_reader=inside))
   is_reader=name==mapping[reader_key]
   if is_reader:
    need(len(args)==2 and args[0]==1 and type(args[1])is int,"whole exact reader invocation")
    self.reader_arguments.append(args[1]);self.reader_depth+=1
   try:return super().call(name,args)
   finally:
    if is_reader:self.reader_depth-=1
 def execute(fn,label):
  v=TraceVM(fn,owner);start=stamp();answer=v.call(mapping[root],[1,handle]);finished=stamp()
  need(answer==1 and bytes(v.memory)==owner,"complete current Owner result and all captured bytes unchanged")
  row=dict(label=label,answer=answer,initial=pin(owner),final=pin(bytes(v.memory)),steps=v.steps,reads=v.reads,calls=v.calls,started=start,finished=finished,cpu_elapsed_ns=finished["cpu_ns"]-start["cpu_ns"],wall_elapsed_ns=finished["wall_ns"]-start["wall_ns"])
  return v,row
 print(json.dumps(dict(phase="whole-current-owner-pair-starting",functions=len(functions),next_node=2889,live_descriptors=8),sort_keys=True),flush=True)
 plain,a=execute(functions,"complete current Owner, unchanged unrolled reader");proof["observations"].append(a)
 put(O/"BASELINE.json",enc(a));print(json.dumps(dict(phase="baseline-complete",cpu_ns=a["cpu_elapsed_ns"],steps=a["steps"],reads=a["reads"]),sort_keys=True),flush=True)
 candidate,z=execute(candidate_functions,"same complete Owner, exact already-published address-inline reader");proof["observations"].append(z)
 need(a["answer"]==z["answer"]==1 and a["initial"]==a["final"]==z["initial"]==z["final"]==pin(owner),"both complete returns and all2271888 original bytes unchanged")
 need(plain.reader_arguments==candidate.reader_arguments,"all exact full reader arguments in original order")
 need(plain.memory.read_trace==candidate.memory.read_trace and a["reads"]==z["reads"]==len(plain.memory.read_trace),"all exact physical byte reads including original order")
 need(not plain.memory.write_trace and not candidate.memory.write_trace and plain.memory.read_categories==candidate.memory.read_categories,"all complete actual reads and zero writes")
 reader_calls=len(plain.reader_arguments);pooled_calls=sum(x>=(1<<63)for x in plain.reader_arguments)
 removed={mapping["scan3920v1_00::object_address"]:reader_calls,mapping["scan3920v1_00::so_uget"]:pooled_calls,mapping["scan3920v1_00::so_data_base"]:pooled_calls}
 expected=dict(a["calls"])
 for n,count in removed.items():
  need(n in expected and expected[n]>=count,"all and only full original helper calls removed")
  expected[n]-=count
  if expected[n]==0:del expected[n]
 need(z["calls"]==expected and a["steps"]-z["steps"]==reader_calls+19*pooled_calls,"complete call table and exact whole-path block delta")
 allowed=set(removed)
 need(all(not e["under_reader"]or e["name"]in allowed for e in plain.entry_trace),"original complete inline subcall domain")
 kept=[e for e in plain.entry_trace if not e["under_reader"]]
 need(candidate.entry_trace==kept,"every remaining whole-function entry and argument in original order")
 need(all(getattr(V.VM,n)is m for n,m in methods.items())and V.PRIMITIVES==primitives,"unchanged original VM executable methods and complete primitive table")
 proof.update(schema="r47.query-owner.whole-address-inline-comparison-proof.v1",closure=q["closure"],original_VM=dict(whole_utf8=source.decode(),**pin(source)),namespace_relations=relation,actual_owner=q["owner"],fixture_read_proof=q["fixture_proof"],checkpoint_to_raw_link=None,baseline_entry_trace=plain.entry_trace,candidate_entry_trace=candidate.entry_trace,reader_arguments_decimal=[str(x)for x in plain.reader_arguments],ordered_byte_reads=plain.memory.read_trace,byte_read_categories=plain.memory.read_categories,byte_writes=[],complete_call_delta=removed,exact_removed_blocks=reader_calls+19*pooled_calls,methods_unchanged=True,historical_native_regression=q["historical_native_regression"],qualification=None)
 raw=enc(proof);compressed=zlib.compress(raw,1);pd=put(O/"COMPLETE_COMPARISON_PROOF.json.zlib",compressed)
 R.update(status="PASS_WHOLE_OWNER_ADDRESS_INLINE_INTERPRETER_COMPARISON_ONLY",HIA_executed=True,existing_fixture_identity=pin(owner),original_VM=pin(source),whole_body=q["target_body"],runtime=q["runtime"],namespace_functions=len(functions),target_node=2874,holder_node=2877,handle=handle,next_node=2889,live_descriptors=8,baseline=a,candidate=z,all_results_full_bytes_read_order_equal=True,all_other_calls_and_arguments_order_equal=True,reader_calls=reader_calls,pooled_reader_calls=pooled_calls,exact_removed_blocks=reader_calls+19*pooled_calls,full_call_delta=removed,byte_read_categories=plain.memory.read_categories,unit_capacity=source_relation["unit_after"],remaining_unit_instruction_slots=10,original_component_populations=dict(loop=2304,loop_mutants=6,reader_cases=[202,202],reader_mutants=[5,10],directory_cases=[338,338],directory_mutants=[6,6]),proof=dict(compressed=pd,decoded=pin(raw)),historical_native_regression=q["historical_native_regression"],interpretation="This is complete-HIA interpreter diagnosis on one actual captured Owner buffer. The earlier original128 native slowdown is retained. No new native benchmark, SOURCE gate or full original numerical population is executed.")

except BaseException as e:
 error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc());R.update(status="FAIL_WHOLE_OWNER_ADDRESS_INLINE_COMPARISON",error=error)
R.update(finished=stamp(),python=dict(executable=sys.executable,version=sys.version),max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,whole_original_populations_reexecuted=False)
rr=put(O/"REPORT.json",enc(R));signal.alarm(0);print(json.dumps(dict(status=R["status"],error=error,report=rr),sort_keys=True),flush=True);raise SystemExit(0 if error is None else 1)
