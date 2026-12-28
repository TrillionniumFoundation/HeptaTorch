import hashlib,json,os,re,resource,signal,stat,sys,time,types,zlib,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(90)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
D=Path("/home/qian-qi/HeptaTorch-work/r47-fp8-lowrank-source-cast-desktop-v1/original-constructor-owner-model-v6")
D.mkdir(parents=True,exist_ok=False)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,q):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular source")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable source")
 finally:os.close(fd)
 need(pin(b)=={k:q[k]for k in("bytes","sha256")},"complete input pin "+str(p));return b
def put(n,b):
 p=D/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback")
 return dict(path=str(p),**pin(b))
started=time.time_ns();Q=json.loads(sys.argv[1]);CP=put("MODEL.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode());QP=put("INPUTS.json",enc(Q))
phase="inputs";results=[];current=None;events=[];source_rows={};body_relations=[];snapshots={}
def save_memory(label,raw):
 k=hashlib.sha256(raw).hexdigest()
 if k not in snapshots:snapshots[k]=dict(bytes=len(raw),hex=raw.hex())
 return dict(label=label,bytes=len(raw),sha256=k)
try:
 vm_donor=Q["vm_original_utf8"].encode();need(pin(vm_donor)=={k:Q["vm"][k]for k in("bytes","sha256")},"same-byte original VM donor");vm_file=put("VM.original.py",vm_donor);need(vm_file["path"]==Q["vm"]["path"],"explicit donor relocation")
 lexical_donor=Q["lexical_cache_utf8"].encode();need(pin(lexical_donor)=={k:Q["lexical_cache"][k]for k in("bytes","sha256")},"exact lexical cache donor");lexical_file=put("TOKEN_CACHE.py",lexical_donor);need(lexical_file["path"]==Q["lexical_cache"]["path"],"explicit lexical cache location")
 reference_raw=read(Q["references"]["path"],Q["references"])
 ir=read(Q["source_index"]["path"],Q["source_index"]);I=json.loads(ir)
 br=read(Q["builder"]["path"],Q["builder"]);M=types.ModuleType("original_fp8_owner_builder");M.__file__=Q["builder"]["path"];exec(compile(br,M.__file__,"exec"),M.__dict__)
 rr=read(Q["runtime"]["path"],Q["runtime"]);R=M.parse_source(rr);need((R["functions"],R["blocks"],R["instructions"])==(4459,44324,211201),"fixed ef9b parent source counts")
 contexts={"runtime":R};support_exports={};support_sources={}
 for logical,row in I["source82"].items():
  if logical.endswith(("/owners.hepta","/rng03.hepta")):
   p=Path(Q["source_root"])/logical;b=read(p,row);O=M.parse_source(b,unit=True);context=p.stem;contexts[context]=O;support_sources[context]=dict(path=str(p),**pin(b))
   for n in O["exports"]:need(n not in support_exports,"unique support export");support_exports[n]=context
 original_defs=dict(R["definitions"]);defs=dict(original_defs)
 for row in Q["functions"]:
  n=row["name"];before=defs[n];need(pin(before)==row["before"],"whole original edit "+n);text=before.decode()
  for e in row["edits"]:need(text.count(e["before"])==1,"unique edit "+n);text=text.replace(e["before"],e["after"],1)
  after=text.encode();need(pin(after)==row["after"],"whole candidate "+n)
  for e in reversed(row["edits"]):need(text.count(e["after"])==1,"unique inverse "+n);text=text.replace(e["after"],e["before"],1)
  need(text.encode()==before,"complete function inverse "+n);defs[n]=after;body_relations.append(dict(name=n,before=row["before"],after=row["after"],edits=row["edits"]))
 for row in Q["new_functions"]:
  n=row["name"];need(n not in defs,"fresh helper");b=row["whole_after"].encode();need(pin(b)==row["after"],"whole new helper");defs[n]=b;body_relations.append(dict(name=n,before=None,after=row["after"]))
 contexts["runtime"]=dict(R,definitions=defs)
 def resolve(context,name):
  if name in contexts[context]["definitions"]:return context
  if name in support_exports:return support_exports[name]
  if name in defs:return "runtime"
  raise AssertionError(("missing actual callee",context,name))
 def alias(context,n):return context+"__"+n
 functions={};reverse_relations=[]
 for context,O in contexts.items():
  for name,b in O["definitions"].items():
   before=b.decode();calls=[x.decode()for x in re.findall(rb'"function":"([^"]+)"',b)];edges={n:resolve(context,n)for n in calls}
   after=re.sub(r"^fn "+re.escape(name)+r"\(","fn "+alias(context,name)+"(",before,count=1)
   after=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+alias(edges[m[1]],m[1])+'"',after)
   backward={alias(c,n):n for n,c in edges.items()};undo=re.sub(r"^fn "+re.escape(alias(context,name))+r"\(","fn "+name+"(",after,count=1);undo=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+backward[m[1]]+'"',undo)
   need(undo==before,"complete lexical alias inverse");key=alias(context,name);functions[key]=after;source_rows[key]=dict(context=context,name=name,pin=pin(b),whole_utf8=before,calls=[dict(context=edges[n],name=n)for n in calls]);reverse_relations.append(dict(context=context,name=name,before=pin(b),after=pin(after.encode())))
 vr=read(Q["vm"]["path"],Q["vm"]);V=types.ModuleType("original_exact_owner_vm");exec(compile(vr,Q["vm"]["path"],"exec"),V.__dict__)
 lr=read(Q["lexical_cache"]["path"],Q["lexical_cache"]);C=types.ModuleType("exact_owner_lexical_cache");exec(compile(lr,Q["lexical_cache"]["path"],"exec"),C.__dict__);lexical_boundary=C.boundary(vr);C.install(V,vr,"four-original-owners")
 primitive_donor=Q["primitive_projection_utf8"].encode();need(pin(primitive_donor)=={k:Q["primitive_projection"][k]for k in("bytes","sha256")},"exact namespace primitive projection donor");primitive_file=put("NAMESPACE_PRIMITIVES.py",primitive_donor);need(primitive_file["path"]==Q["primitive_projection"]["path"],"explicit primitive controller locator")
 P=types.ModuleType("exact_original_primitive_projection");exec(compile(primitive_donor,primitive_file["path"],"exec"),P.__dict__)
 primitive_boundary=P.boundary(V,vr,functions,source_rows);primitive=P.Engine(V,vr,functions,source_rows)
 shared_cache={}
 class ModelVM(V.VM):
  def __init__(self,raw):super().__init__(functions,raw);self.cache=shared_cache;self.depth=0;self.timeline=[]
  def call(self,name,args):
   self.depth+=1;depth=self.depth
   capture=name=="runtime__normalization_cast_capture_r46_v1";before=bytes(self.memory)if capture else None
   try:result=primitive.dispatch(self,name,args,super().call)
   finally:self.depth-=1
   if capture and self.physical(0)in(64214,64215,64216,64217):
    need(result==0 and bytes(self.memory[8:])==before[8:],"repeat capture changes only original error word")
    self.timeline.append(dict(event="atomic_fp8_repeat_capture",args=args,result=result,before=pin(before),after=pin(bytes(self.memory)),status=self.physical(0)))
   if depth==1:self.timeline.append(dict(function=name,args=args,result=result,steps=self.steps,error=self.physical(0)))
   return result
 def call(vm,n,*args):return vm.call("runtime__"+n,list(args))
 def node_word(vm,n,off):return call(vm,"getw",1,call(vm,"dptr",1,n)+off)
 def field_record(vm,n):
  p=call(vm,"dptr",1,n);fields={str(o):call(vm,"getw",1,p+o)for o in range(0,672,8)}
  tr=call(vm,"so_slot_lookup",1,1,fields["192"]);sr=call(vm,"so_slot_lookup",1,2,fields["216"]);version=call(vm,"so_slot_lookup",1,3,fields["224"])
  rows={label:dict(row=at,words=[call(vm,"so_uget",1,at+o)for o in range(0,64,8)])for label,at in(("tensor",tr),("storage",sr),("version",version))if at}
  return dict(node=n,descriptor=p,fields=fields,rows=rows)
 def node_bytes(vm,n):
  dtype=node_word(vm,n,576);width=call(vm,"dtype_width",dtype);count=node_word(vm,n,8);address=node_word(vm,n,16);physical=call(vm,"object_address",1,address)
  return bytes(vm.memory[physical:physical+width*count])
 def audit(vm,label):
  result=call(vm,"so_audit",1);need(result==0 and vm.physical(0)==0,"complete original Owner audit "+label)
  vm.timeline.append(dict(event="complete_original_owner_audit",label=label,result=result,owner=pin(bytes(vm.memory))))
 def ctor(vm,dtype,requires,shape,raw,label):
  before_next=vm.physical(8);shape_address=call(vm,"alloc",1,32);need(shape_address!=0 and vm.physical(0)==0,"actual shape allocation")
  for j in range(4):
   value=shape[j]if j<len(shape)else 0;need(call(vm,"putw",1,shape_address+8*j,value)==value,"write shape parameter")
  node=call(vm,"typed_descriptor",1,len(shape),shape_address,requires,1,dtype);need(node>0 and vm.physical(0)==0,"actual full typed constructor "+label)
  width=call(vm,"dtype_width",dtype);need(len(raw)==node_word(vm,node,8)*width,"literal exact raw length")
  address=node_word(vm,node,16)
  for j in range(0,len(raw),width):need(call(vm,"typed_store",1,address+j,width,int.from_bytes(raw[j:j+width],"little"))==1,"original typed writer")
  transient=field_record(vm,node);need(transient["fields"]["200"]==2 and transient["fields"]["240"]==1 and transient["fields"]["584"]==0 and transient["fields"]["592"]==0,"original constructor transient/hold contract")
  published=call(vm,"publish_tensor",1,node);need(published!=0 and vm.physical(0)==0,"actual publish")
  finished=call(vm,"finish_command",1,before_next);need(finished==1 and vm.physical(0)==0,"original constructor command cleanup")
  audit(vm,label);return node,dict(transient=transient,published=field_record(vm,node),raw_hex=node_bytes(vm,node).hex(),published_token=published)
 selected=json.loads(reference_raw);refs={x["case_id"]:x for x in selected["rows"]}
 for case_id in Q["case_ids"]:
  phase="original_init:"+str(case_id);row=refs[case_id]
  for key in("plan","reference"):need(pin(row[key]["whole_utf8"].encode())=={k:row[key][k]for k in("bytes","sha256")},"exact original member "+key)
  plan=json.loads(row["plan"]["whole_utf8"]);ref=json.loads(row["reference"]["whole_utf8"]);dtype={"float8_e4m3fn":14,"float8_e4m3fnuz":15,"float8_e5m2":16,"float8_e5m2fnuz":17}[plan["source"]]
  need(plan["base_shape"]==plan["shape"]==[6]and plan["requires_grad"]is True and plan["target"]=="float32"and plan["copy"]is True,"fixed four scope")
  slots=64;pool=1048576;seed=bytearray(2*1048576);seed[139280:139288]=slots.to_bytes(8,"little");sizer=ModelVM(seed);size=call(sizer,"object_size",slots,pool);need(139264<size<=len(seed),"actual original object size")
  mem=bytearray(size);mem[139280:139288]=slots.to_bytes(8,"little");vm=ModelVM(mem);current=vm
  initialized=call(vm,"init_state",1,slots,pool);need(vm.physical(0)==0 and vm.physical(139280)==slots,"actual initialization");initial=save_memory(str(case_id)+":initialized",bytes(vm.memory))
  phase="constructor:"+str(case_id);root,construction=ctor(vm,dtype,1,[6],bytes.fromhex(plan["raw_hex"]),"fp8 root")
  before=bytes(vm.memory);valid=call(vm,"normalization_cast_fp8_leaf_r47_v1",1,root,1);need(valid==1 and bytes(vm.memory)==before,"complete new leaf validator on actual constructor state")
  phase="forward:"+str(case_id);next_node=vm.physical(8);output=call(vm,"cast_public_to_copy_r48_v1",1,root,0,0);need(output>0 and vm.physical(0)==0,"full original public cast chain")
  output_token=call(vm,"publish_tensor",1,output);need(output_token!=0,"publish cast output");need(call(vm,"finish_command",1,next_node)==1 and vm.physical(0)==0,"cast command cleanup");audit(vm,"cast")
  need(node_bytes(vm,output).hex()==ref["forward"]["state"]["output"]["value"]["raw_hex"],"original reference forward bytes")
  need(node_word(vm,output,40)==64162 and node_word(vm,output,48)==root and node_word(vm,output,32)==1,"exact ToCopy parent and tracked fields")
  graph=call(vm,"normalization_cast_graph_r46_v1",1,output);need(graph==2 and vm.physical(0)==0,"complete original graph chain")
  phase="first_seed:"+str(case_id);seed_node,seed_record=ctor(vm,0,0,[6],bytes.fromhex(plan["backward"][0]["seed_raw_hex"]),"F32 seed")
  before_next=vm.physical(8);report_address=call(vm,"alloc",1,32);need(report_address!=0 and vm.physical(0)==0,"original report allocation")
  for off in(0,8,16,24):call(vm,"putw",1,report_address+off,0)
  phase="first_backward:"+str(case_id);result=call(vm,"normalization_cast_backward_r46_v1",1,output,seed_node,1,report_address)
  need(result==1 and vm.physical(0)==0,"full original first backward chain")
  need(call(vm,"finish_command",1,before_next)==1 and vm.physical(0)==0,"original backward cleanup")
  gradient=node_word(vm,root,384);need(gradient>0,"installed gradient");private=field_record(vm,gradient)
  need(private["fields"]["200"]==0 and private["fields"]["240"]==1 and private["fields"]["400"]>0,"legal private bound gradient retains Tensor row")
  need(call(vm,"normalization_cast_fp8_leaf_r47_v1",1,root,1)==1 and call(vm,"normalization_cast_fp8_leaf_r47_v1",1,gradient,0)==1,"full parent and private gradient validation")
  audit(vm,"first backward private gradient");expected=ref["backward"][0]["after"]["root_grad"]["value"]
  need(node_bytes(vm,gradient).hex()==expected["raw_hex"] and private["rows"]["version"]["words"][2]==expected["version"],"first gradient bytes/version equal frozen reference")
  phase="gradient_publication:"+str(case_id);grad_token=call(vm,"gradient_get_public",1,construction["published_token"]);need(grad_token!=0 and vm.physical(0)==0,"original getter publishes private gradient")
  public=field_record(vm,gradient);need(public["fields"]["200"]==1 and public["fields"]["240"]==1 and public["fields"]["400"]==private["fields"]["400"],"public gradient preserves exact binding")
  need(call(vm,"normalization_cast_fp8_leaf_r47_v1",1,root,1)==1 and call(vm,"normalization_cast_fp8_leaf_r47_v1",1,gradient,0)==1,"full published gradient validation");audit(vm,"published gradient")
  completed=save_memory(str(case_id)+":first_backward_complete",bytes(vm.memory))
  results.append(dict(case_id=case_id,plan={k:row["plan"][k]for k in("bytes","sha256")},reference={k:row["reference"][k]for k in("bytes","sha256")},initial=initial,construction=construction,output=field_record(vm,output),graph=graph,seed=seed_record,private_gradient=private,public_gradient=public,gradient_raw_hex=node_bytes(vm,gradient).hex(),first_backward=completed,events=vm.timeline,calls=vm.calls,steps=vm.steps))
 phase="proof";primitive_proof=primitive.finish();lexical_proof=C.finish();visited=sorted({n for r in results for n in r["calls"]});proof=dict(primitive_projection=dict(controller=Q["primitive_projection"],boundary=primitive_boundary,complete_proof=primitive_proof),lexical_cache=dict(controller=Q["lexical_cache"],boundary=lexical_boundary,complete_proof=lexical_proof),schema="r47.fp8-source.original-owner-constructor-model-proof.v1",source_index=Q["source_index"],runtime=Q["runtime"],builder=Q["builder"],support=support_sources,vm=Q["vm"],body_relations=body_relations,visited_functions={n:source_rows[n]for n in visited},symbol_alias_inverse=reverse_relations,results=results,whole_memory_objects=snapshots,model_scope="Original init_state, typed constructor, publish/cleanup, full Owner audit, ToCopy forward, first backward and private/public gradient getter; no native execution.",source_gate_executed=False,compiler_executed=False,native_executed=False)
 raw=enc(proof);pp=put("COMPLETE_PROOF.json.zlib",zlib.compress(raw,6));report=dict(schema="r47.fp8-source.original-owner-constructor-model-report.v1",status="PASS_ORIGINAL_OWNER_CONSTRUCTOR_AND_FIRST_BACKWARD_MODEL_ONLY",controller=CP,inputs=QP,started_ns=started,finished_ns=time.time_ns(),cases=len(results),visited_functions=len(visited),proof=dict(compressed=pp,decoded=pin(raw)),source_gate_executed=False,compiler_executed=False,native_executed=False)
 rp=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,proof=report["proof"]),sort_keys=True),flush=True)
except BaseException as e:
 if current is not None:
  save_memory("failure-current-owner",bytes(current.memory));events=current.timeline
 failure=dict(exception=type(e).__name__,message=str(e),phase=phase,controller=CP,inputs=QP,started_ns=started,finished_ns=time.time_ns(),completed=results,events=events,traceback=traceback.format_exc(),source_gate_executed=False,compiler_executed=False,native_executed=False)
 put("FAILURE.json",enc(failure))
 if snapshots:put("FAILED_OWNER_BYTES.json.zlib",zlib.compress(enc(snapshots),6))
 raise
