"""High-rank complex source model over exact complete HIA bodies.
The published finite half model factories are projected explicitly, with all
resource cutpoints enumerated. This is not native or actual-Owner qualification.
"""
import ast,copy,hashlib,itertools,json,math,struct,types
MASK=(1<<64)-1
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
INNER_PIN=dict(bytes=26329,sha256="e9cdc346542522a4ba09e3cd4d5a0976cedc0db2737c756360cd3b52e783604f")
OUTER_PIN=dict(bytes=33624,sha256="bfd46262ca774b3294aecc20153cb2d03b6e4cc5360b00c5642b744f87d1c1df")
VM_PIN=dict(bytes=15125,sha256="0429a8987d7aee1c3d97bb74dad0a46fc2df0138abfab3dba062fdab04783dcb")
def factory(runtime_raw,spec_raw,inner_model_raw,outer_model_raw,read_vm_raw):
 need(pin(inner_model_raw)==INNER_PIN and pin(outer_model_raw)==OUTER_PIN and pin(read_vm_raw)==VM_PIN,"complete published model donors")
 S=json.loads(spec_raw);need(pin(runtime_raw)==S["parent_runtime"],"complete frozen parent runtime")
 for group in("functions","clients"):
  for name,row in S[group].items():
   text=row["before"]["text"];need(pin(text.encode())=={k:row["before"][k]for k in("bytes","sha256")},"whole original "+name)
   for edit in row["exact_edits"]:
    need(text.count(edit["before"])==1,"unique forward "+name);text=text.replace(edit["before"],edit["after"],1)
   need(text==row["after"]["text"]and pin(text.encode())=={k:row["after"][k]for k in("bytes","sha256")},"complete after "+name)
   for edit in reversed(row["exact_edits"]):
    need(text.count(edit["after"])==1,"unique inverse "+name);text=text.replace(edit["after"],edit["before"],1)
   need(text==row["before"]["text"],"complete inverse "+name)
 old_outer=outer_model_raw.decode();marker=" rows=[];case_rows=[]\n"
 need(old_outer.count(marker)==1,"unique published outer factory boundary")
 prefix,tail=old_outer.split(marker)
 replacement=" return dict(VM=VM,Raw=Raw,functions=new,old=old,inner_module=F,base_factory=context,resource_contracts=resource_contracts,executed=executed)\n"
 projected=prefix+replacement
 need(projected[:-len(replacement)]+marker+tail==old_outer,"complete factory inverse")
 O=types.ModuleType("_frozen_outer_complex_factory");exec(compile(projected,"OUTER_FACTORY.py","exec"),O.__dict__)
 inner=dict(functions=S["functions"],new_functions={})
 ctx=O.verify(runtime_raw,enc(inner),enc(dict(functions={})),inner_model_raw,read_vm_raw,enc({}),enc({}),enc({}))
 Base=ctx["VM"];Raw=ctx["Raw"];new=ctx["functions"];old=ctx["old"];executed=set()
 class VM(Base):
  def __init__(self,*args,**kwargs):
   super().__init__(*args,**kwargs);globals()["LAST_VM"]=self
  def valid_node(self,n):
   return super().valid_node(n)and self.fld(n,216)not in self.dead_storage
  def leaf(self,n):
   return int(self.valid_node(n)and self.fld(n,32)==1 and self.fld(n,40)==0 and
              (self.nodes[n]["dtype"]in(0,4,5,6)or self.nodes[n]["dtype"]in(7,8)and 5<=len(self.nodes[n]["shape"])<=64))
  def call(self,name,args):
   executed.add(name)
   if name in("u1524_rankn_fill_address","typed_store","rankn_copy_same_buffer_bytes"):
    if not hasattr(self,"ordered_data_calls"):self.ordered_data_calls=[]
    self.ordered_data_calls.append(dict(name=name,args=list(args)))
   if name=="rankn_copy_same_buffer_bytes":
    need(pin(self.functions[name].encode())==dict(bytes=998,sha256="6a559d6beab13e70a750f03e01f7fb0f457dabe35dfe3b63ce85394144ab09aa"),"whole original byte-copy primitive")
    need(len(args)==4 and args[0]==0,"exact synthetic copy ABI");_,source,destination,length=args
    source=self.address(source);destination=self.address(destination)
    need(type(length)is int and 0<=length<=len(self.memory)and source+length<=len(self.memory)and destination+length<=len(self.memory),"complete source and destination copy ranges")
    for i in range(length):self.record_write(destination+i,bytes((self.memory[source+i],)))
    return 1
   if name=="scanad3845_input":
    n=args[1]
    return int(self.valid_node(n)and self.fld(n,32)in(0,1)and self.fld(n,40)==0 and
               (self.nodes[n]["dtype"]in(0,4,5,6)or self.nodes[n]["dtype"]in(7,8)and 5<=len(self.nodes[n]["shape"])<=64))
   return super().call(name,args)
 ctx.update(VM=VM,module=O,executed_current=executed,projection=dict(original=OUTER_PIN,derived=pin(projected.encode()),whole_after_utf8=projected,removed_suffix=pin((marker+tail).encode()),whole_inverse=True),
  adapted_resource_contracts={name:dict(whole_utf8=new[name],**pin(new[name].encode()),semantics=meaning)for name,meaning in{
   "rankn_copy_same_buffer_bytes":"Complete pinned forward byte loop, both addresses projected with the synthetic object-address map and both full spans checked; overlapping copies preserve the original byte-at-a-time order.",
   "rankn_descriptor_valid":"Synthetic valid-node resource contract also rejects a declared dead Storage handle, including empty tensors; the complete actual Owner model executes original geometry/Storage validators separately.",
   "r45_ad_leaf_valid":"Synthetic live tracked kind0 parent, original dtype0/4/5/6 or high-rank5..64 C64/C128; complete structural validation is a separate model.",
   "scanad3845_leaf":"Same synthetic tracked leaf resource contract.",
   "scanad3845_input":"Synthetic live kind0 input with requires0/1; original types or high-rank5..64 C64/C128.",
   "stridedretain60025_readonly_view_valid":"Published synthetic named-view contract now follows the high-complex leaf resource contract.",
   "stridedretain60025_view_valid":"Published synthetic named-view contract now follows the high-complex leaf resource contract."}.items()})
 return ctx
def verify(runtime_raw,spec_raw,inner_model_raw,outer_model_raw,read_vm_raw,records_raw):
 ctx=factory(runtime_raw,spec_raw,inner_model_raw,outer_model_raw,read_vm_raw)
 VM=ctx["VM"];Raw=ctx["Raw"];O=ctx["module"];S=json.loads(spec_raw);record=json.loads(records_raw)
 need(record["schema"]=="r47.highcomplex196.original3043.selected-whole-records.v1"and len(record["rows"])==196,"exact original196 selected-record schema")
 need(pin(records_raw)==S["original_records"],"complete original records identity")
 rows=[];case_rows=[];counts=dict(cases=0,backwards=0,success=0,expected_error=0)
 globals()["PARTIAL_RESULTS"]=dict(schema="r47.highcomplex196.partial-numerical-model-controls.v1",results=rows,original196=case_rows,counts=counts,complete=False,original196_qualification=None)
 def check(group,label,actual,expected,detail=None):
  row=dict(group=group,label=label,actual=actual,expected=expected,detail=detail);rows.append(row)
  globals()["PROGRESS"]=dict(controls=len(rows),last=row)
  need(actual==expected,"high-complex source model "+group+"/"+label+": "+repr(actual)+" != "+repr(expected))
 for rr in record["rows"]:
  for role in("plan","reference","observed","differences"):
   need(pin(rr[role]["whole_utf8"].encode())=={k:rr[role][k]for k in("bytes","sha256")},"whole selected "+role)
  case=json.loads(rr["plan"]["whole_utf8"]);e=json.loads(rr["reference"]["whole_utf8"]);oldobs=json.loads(rr["observed"]["whole_utf8"]);diff=json.loads(rr["differences"]["whole_utf8"])
  need(diff["case"]==case and diff["expected"]==e and diff["actual"]==oldobs and case["id"]==rr["case_id"],"original four-way record identity")
  cid=case["id"];v=VM();globals()["LAST_VM"]=v;source=O.DT[case["source"]];target=O.DT[case["target"]]
  need(source in(7,8)and len(case["base_shape"])in(5,6),"fixed complex source population")
  root=v.make(1,source,case["base_shape"]);v.load_raw(root,bytes.fromhex(case["raw_hex"]))
  check("constructor_requires",str(cid),v.call("leaf_requires_grad",[0,40001,int(case["requires_grad"])]),40001)
  inp=root;permutation=case["permutation"]
  if permutation!=list(range(len(permutation))):
   z=v.nodes[root];inp=v.make(2,source,[z["shape"][i]for i in permutation],[z["strides"][i]for i in permutation],data=z["data"],parent=root,req=int(case["requires_grad"]),kind=44)
   for off,value in{72:1,160:v.fld(root,320),176:113,184:77,216:v.fld(root,216),224:v.fld(root,224),408:1,600:0,640:root,648:v.fld(root,320),656:0,664:1}.items():v.setfield(inp,off,value)
   v.setfield(root,600,1);hp=950000;hs=970000;v.holds[77]=(hp,128,hs)
   for off,value in{0:3544424464039105608,8:1,16:len(permutation),24:v.node_pointer(inp),32:v.fld(inp,320),40:113,48:len(permutation),56:0}.items():v.word(hp+off,value)
   v.memory[hp+64:hp+128]=bytes(permutation)+bytes(64-len(permutation))
  need(v.nodes[inp]["shape"]==case["shape"],"case shape and permutation")
  check("input_metadata",str(cid),v.metadata(inp),e["before"]["input"]["value"])
  v.word(4080,int(case["no_grad"]))
  if not case["copy"]and source==target:out=inp
  else:
   mode={"preserve_format":0,"contiguous_format":1,"channels_last_3d":3}[case["memory_format"]]
   out=v.call("rankn_to_copy_tensor",[0,inp,inp,mode,target])
  need(out!=0,"forward allocation case"+str(cid)+" error="+str(v.error))
  check("forward_metadata",str(cid),v.metadata(out),e["forward"]["state"]["output"]["value"])
  v.word(4080,0);mutation=case["mutation"]
  if mutation:
   v.word(4080,1)
   n=inp if mutation["where"]=="input"else out;dt=v.nodes[n]["dtype"]
   if dt in(7,8):
    component=0 if dt==7 else 4;word=O.scalar(mutation["value"],component)
    result=v.call("complex_fill_v1",[0,n,word,0])
   else:
    word=O.fp8_encode(mutation["value"],dt)if dt in(14,15,16,17)else O.scalar(mutation["value"],5 if dt==13 else dt)
    result=v.call("f32_grad_fill_previous_tensor_v1",[0,n,word,1])
   v.word(4080,0)
   check("mutation",str(cid),result,1)
   check("mutation_metadata",str(cid),v.metadata(n),e["backward"][0]["before"][mutation["where"]]["value"])
   check("mutation_graph",str(cid),v.call("normalization_cast_graph_r46_v1",[0,out]),2)
  observations=[]
  for j,seed in enumerate(case["backward"]):
   expected=e["backward"][j];v.steps=0;v.error=0;v.word(0,0);v.memory[v.report:v.report+32]=bytes(32)
   g=v.fresh(O.DT[seed["seed_dtype"]],seed["seed_shape"]);v.load_raw(g,bytes.fromhex(seed["seed_raw_hex"]))
   check("seed_before",str(cid)+"/"+str(j),v.metadata(g),expected["seed"]["value"])
   if v.fld(out,32):
    check("backward_selected",str(cid)+"/"+str(j),v.call("normalization_cast_selected_r46_v1",[0,out]),1)
    result=v.call("normalization_cast_backward_r46_v1",[0,out,g,int(seed["retain_graph"]),v.report])
   else:result=v.call("backward_command",[0,40000+out,40000+g,int(seed["retain_graph"])])
   want=int(expected["result"]["kind"]=="value")
   counts["backwards"]+=1;counts["success"]+=want;counts["expected_error"]+=not want
   check("backward_result",str(cid)+"/"+str(j),result,want,dict(error=v.error,last_returns=v.semantic_returns[-24:]))
   if not want:check("backward_error",str(cid)+"/"+str(j),v.error,2 if seed["seed_kind"]!="normal"else 12)
   check("seed_unchanged",str(cid)+"/"+str(j),v.metadata(g),expected["seed_after"]["value"])
   grad=v.fld(root,384);metadata=v.metadata(grad)
   check("gradient",str(cid)+"/"+str(j),metadata,expected["after"]["root_grad"]["value"])
   observations.append(dict(index=j,result=result,error=v.error,root_grad=metadata,seed_after=v.metadata(g)))
  counts["cases"]+=1
  case_rows.append(dict(id=cid,case_pin={k:rr["plan"][k]for k in("bytes","sha256")},reference_pin={k:rr["reference"][k]for k in("bytes","sha256")},forward=v.metadata(out),backward=observations,executed_functions=sorted(set(v.executed))))
 check("population","196/588/496/92",counts,dict(cases=196,backwards=588,success=496,expected_error=92))
 # All prior pure type gates are identical, and only the exact new domain enters.
 for rank,dt,kind in itertools.product((0,1,4,5,6,64,65,MASK),range(19),(0,43,44,64162,17)):
  a=VM(ctx["old"]);b=VM()
  av=Raw.call(a,"native_half_owned_graph_type_admit_r47_v1",[rank,dt,kind]);bv=Raw.call(b,"native_half_owned_graph_type_admit_r47_v1",[rank,dt,kind])
  extra=5<=rank<=64 and dt in(7,8)and kind in(0,44)
  check("type_domain",str((rank,dt,kind)),bv,bool(av or extra))
 # Full high-rank complex fill validates the full address range and version capacity before writes.
 for dt,rank,kind,shape_kind,failure in itertools.product((7,8),(5,6,64),(0,43),("dense","empty"),("valid","short_storage","dead_storage","bad_stride","version_last","version_overflow","audit_error","dirty_state","low_rank","grad_enabled")):
  if shape_kind=="empty"and failure in("short_storage","bad_stride"):continue
  v=VM();shape=[1]*(rank-2)+([2,3]if shape_kind=="dense"else[0,3]);v.make(1,7,shape,req=1)
  n=1
  if kind:n=v.make(2,dt,shape,parent=1,req=1,kind=kind)
  elif dt!=7:
   v=VM();v.make(1,dt,shape,req=1)
  lane=4 if dt==7 else 8;part=O.scalar(1.0,0 if dt==7 else 4);payload=(part.to_bytes(lane,"little")+part.to_bytes(lane,"little"))*math.prod(shape)
  v.load_raw(n,payload);v.word(4080,1);sid=v.fld(n,216);data=v.nodes[n]["data"]
  if failure=="short_storage":v.word(v.resources[sid]+24,5*O.WIDTH[dt])
  if failure=="dead_storage":v.dead_storage.add(sid)
  if failure=="bad_stride":
   v.nodes[n]["strides"][-2]=100;v.word(v.nodes[n]["stride_pointer"]+(rank-2)*8,100)
   geo=v.holds[v.fld(n,104)][0];v.word(geo+64+rank*8+(rank-2)*8,100)
  if failure=="version_last":v.versions[n]=MASK-1
  if failure=="version_overflow":v.versions[n]=MASK
  if failure=="grad_enabled":v.word(4080,0)
  if failure=="audit_error":v.audit=9
  if failure=="dirty_state":v.word(0,9)
  if failure=="low_rank":v.setfield(n,0,4)
  before=bytes(v.memory[data:data+256]);version=v.versions[n]
  result=v.call("complex_fill_v1",[0,n,O.scalar(2.0,0 if dt==7 else 4),0])
  label=str((dt,rank,kind,shape_kind,failure));accepted=failure in("valid","version_last");check("fill_preflight",label,result,int(accepted))
  if accepted:check("fill_single_version",label,v.versions[n],version+1)
  else:
   check("fill_no_data_writes",label,bytes(v.memory[data:data+256])==before,True)
   check("fill_no_version_writes",label,v.versions[n],version)
 # Exercise the whole new address preflight before any complex data write.
 # These are explicit synthetic alias controls; the separate Owner model proves allocation identities.
 for dt,rank,relation in itertools.product((7,8),(5,6,64),("disjoint","exact","partial_forward","partial_reverse","late_invalid_address")):
  v=VM();shape=[1]*(rank-2)+[2,3];width=O.WIDTH[dt];lane=width//2
  left=v.make(1,dt,shape);left_data=v.nodes[left]["data"]
  data=None if relation in("disjoint","late_invalid_address")else left_data+(width if relation=="partial_forward"else -width if relation=="partial_reverse"else 0)
  right=v.make(2,dt,shape,data=data)
  for n in(left,right):
   payload=b"".join(O.scalar(float(i+1),0 if dt==7 else 4).to_bytes(lane,"little")+O.scalar(float(-i)-0.5,0 if dt==7 else 4).to_bytes(lane,"little")for i in range(6))
   v.load_raw(n,payload)
  if relation=="late_invalid_address":v.word(v.resources[v.fld(right,216)]+24,5*width)
  snapshot=bytes(v.memory);laddrs=[v.logical_address(left,i)for i in range(6)];raddrs=[v.logical_address(right,i)for i in range(6)]
  expected=bytearray(snapshot)
  if relation in("disjoint","exact"):
   fmt="<f"if dt==7 else"<d"
   for la,ra in zip(laddrs,raddrs):
    for off in(0,lane):
     a=struct.unpack(fmt,snapshot[la+off:la+off+lane])[0];b=struct.unpack(fmt,snapshot[ra+off:ra+off+lane])[0]
     expected[la+off:la+off+lane]=struct.pack(fmt,a+b)
  v.ordered_data_calls=[];v.writes=[]
  got=v.call("strided60015_add_gradient",[0,left,right,left,1])
  label=str((dt,rank,relation));valid=relation in("disjoint","exact")
  check("complex_add_address_preflight",label,got,int(valid))
  if valid:
   check("complex_add_all_bytes",label,bytes(v.memory)==bytes(expected),True)
   first=next(i for i,e in enumerate(v.ordered_data_calls)if e["name"]=="typed_store")
   check("complex_add_all_addresses_before_store",label,sum(e["name"]=="u1524_rankn_fill_address"for e in v.ordered_data_calls[:first])>=12,True)
  else:
   changed=[i for i,(a,b)in enumerate(zip(snapshot,v.memory))if a!=b]
   check("complex_add_reject_no_data_write",label,all(i<8 for i in changed),True,dict(changed_bytes=changed))
   check("complex_add_reject_error",label,v.error,9)
   check("complex_add_reject_no_store",label,not any(e["name"]=="typed_store"for e in v.ordered_data_calls),True)
 # The actual unchanged client wire constructor is executed for every selected case.
 client_results=[]
 import enum,sys
 DType=enum.IntEnum("DType",{n:c for n,c in O.DT.items()});DType.itemsize=property(lambda x:O.WIDTH[int(x)])
 for role,row in S["clients"].items():
  ast.parse(row["after"]["text"]);pkg="_hc196_"+role.split("/")[0];p=types.ModuleType(pkg);p.__path__=[];sys.modules[pkg]=p
  m=types.ModuleType(pkg+"._native");m.MAX_BODY_BYTES=1<<20;m.Payload=lambda b:("payload",b.hex());m.ProtocolError=RuntimeError;m.reference=lambda n:("reference",n);sys.modules[m.__name__]=m
  rk=types.ModuleType(pkg+"._rankn");rk.__package__=pkg;exec(compile(row["after"]["text"],role,"exec"),rk.__dict__)
  for rr in record["rows"]:
   case=json.loads(rr["plan"]["whole_utf8"]);sh=tuple(case["base_shape"]);dt=DType(O.DT[case["source"]]);data=bytes.fromhex(case["raw_hex"])
   cmds=rk.literal_commands(data,sh,dt,case["requires_grad"],lambda *a:("inline",))
   config=rk.geometry(sh,rk.contiguous_strides(sh),dt,0,math.prod(sh))
   expected=[(147,1,1,("payload",config.hex()),len(config),("payload",data.hex()),len(data),0)]
   if case["requires_grad"]:expected.append((90,("reference",1),1))
   check("client_literal",role+"/"+str(case["id"]),cmds,expected)
  client_results.append(dict(path=role,before={k:row["before"][k]for k in("bytes","sha256")},after={k:row["after"][k]for k in("bytes","sha256")},all196_literal_commands=True))
 executed=ctx["executed_current"]|ctx["executed"]
 return dict(schema="r47.highcomplex196.complete-numerical-source-model.v1",status="PASS_HIGHCOMPLEX196_FINITE_NUMERICAL_SOURCE_MODEL",counts=counts,controls=len(rows),results=rows,original196=case_rows,clients=client_results,
  source_functions={n:dict(whole_utf8=ctx["functions"][n],**pin(ctx["functions"][n].encode()))for n in sorted(executed)},
  resource_contracts=ctx["resource_contracts"],adapted_resource_contracts=ctx["adapted_resource_contracts"],factory_projection=ctx["projection"],
  input_pins=dict(runtime=pin(runtime_raw),specification=pin(spec_raw),inner_model=pin(inner_model_raw),outer_model=pin(outer_model_raw),read_vm=pin(read_vm_raw),original_records=pin(records_raw)),
  synthetic_resources=True,actual_owner_model=False,compiler_executed=False,native_executed=False,Torch_executed=False,original196_qualification=None,
  scope="Complete HIA finite value, layout, version, preflight and control paths plus two original client literal constructors over explicit synthetic resources. Original reference bytes are read without rerunning Torch; full actual Owner and native qualification are separate.")
