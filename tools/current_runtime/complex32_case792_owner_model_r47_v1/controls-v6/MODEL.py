"""Original case792 C32 Owner/three-backward HIA model.
Synthetic initial state is created by original init_state, never labeled a
historical Owner snapshot. All arithmetic and validators execute complete HIA.
Only the two previously pinned canonical word readers retain their explicit
read semantics. Every other function executes through the original VM.
"""
import hashlib,json,re,traceback
STATE={"phase":"unstarted","vm":None,"objects":{},"records":[],"call_maps":[]}
MASK=(1<<64)-1
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def owner_read(v,offset):
 need(type(offset)is int and 0<=offset<=MASK,"exact unsigned Owner offset")
 value=0
 for i in range(8):
  at=(139264+offset+i)&MASK
  need(0<=at<len(v.memory),"actual buffer byte range")
  value|=v.memory[at]<<(8*i);v.reads+=1
 return value
def owner_read_boundary(V,body):
 class Traced(bytearray):
  def __init__(self,b):super().__init__(b);self.trace=[]
  def __getitem__(self,k):
   if type(k)is int:self.trace.append(k)
   return super().__getitem__(k)
 raw=bytearray((j*37+11)&255 for j in range(180000));raw[8:16]=(1).to_bytes(8,"little");raw[139280:139288]=(64).to_bytes(8,"little")
 offsets=sorted(set([0,1,7,8,127,128,1024,40728,40729,40735,40736]+[((target-139264)&MASK)for target in(0,1,7,8,127,139263,139264,179992,179993,179999,180000,MASK-7,MASK)]))
 def run(offset,ordinary):
  v=V.VM({"runtime__so_uget":body},raw);v.memory=Traced(raw);answer=None;error=None
  try:answer=v.call("runtime__so_uget",[1,offset])if ordinary else owner_read(v,offset)
  except AssertionError as e:error=dict(type=type(e).__name__,message=str(e))
  need(bytes(v.memory)==bytes(raw),"complete original Owner reader is readonly")
  return dict(result=answer,error=error,ordered_reads=v.memory.trace,reads=v.reads)
 rows=[]
 for offset in offsets:
  original=run(offset,True);projected=run(offset,False);need(original==projected,"whole canonical so_uget wrap/order/trap equality "+str(offset))
  rows.append(dict(offset_decimal=str(offset),original=original,projected=projected))
 # Fixed semantic mutations are evaluated on the same complete original cases.
 mutants=[]
 for label,base,wrap,reverse in(("omit wrapping",139264,False,False),("wrong fixed Owner base",139263,True,False),("reverse byte significance",139264,True,True)):
  differences=0
  for row in rows:
   offset=int(row["offset_decimal"]);value=0;trace=[];error=None
   try:
    for i in range(8):
     at=base+offset+i
     if wrap:at&=MASK
     need(0<=at<len(raw),"actual buffer byte range");trace.append(at);value|=raw[at]<<(8*((7-i)if reverse else i))
   except AssertionError as e:error=dict(type=type(e).__name__,message=str(e));value=None
   if dict(result=value,error=error,ordered_reads=trace,reads=len(trace))!=row["original"]:differences+=1
  need(differences>0,"Owner primitive mutation detected "+label);mutants.append(dict(name=label,differences=differences,detected=True))
 return dict(whole_ordinary_body=pin(body.encode()),cases=rows,mutants=mutants,all_original_integer_hia_body_executed=True,all_ordered_byte_reads_and_trap_prefixes_equal=True,scope="Only the already pinned canonical so_uget; unsigned wrapping is executed exactly, including current getw32 offset forwarders.")
def snap(v,label):
 raw=bytes(v.memory);p=pin(raw);STATE["objects"].setdefault(p["sha256"],dict(bytes=p["bytes"],hex=raw.hex()))
 row=dict(label=label,**p,steps=v.steps,reads=v.reads,error_word=v.physical(0),next_node=v.physical(8))
 STATE["records"].append(row);return row
def failure():
 v=STATE["vm"]
 if v is not None:
  try:snap(v,"complete state at failure")
  except BaseException as e:STATE["snapshot_error"]=repr(e)
 return dict(phase=STATE["phase"],snapshots=STATE["records"],whole_memory_objects=STATE["objects"],
  per_vm_calls=STATE["call_maps"],current_calls=None if v is None else v.calls,
  current_hia_stack=None if v is None else v.stack,deepest_hia_stack=None if v is None else v.deepest)
def verify(V,functions,relations,case_raw):
 case=json.loads(case_raw);plan=case["case"];expected=case["expected"]
 need(plan["id"]==792 and plan["source"]=="complex32"and plan["target"]=="float32"and plan["shape"]==[6]and plan["base_shape"]==[6]and plan["rank"]==1 and plan["layout"]=="dense"and plan["copy"]is True and plan["requires_grad"]is True and plan["memory_format"]=="preserve_format"and plan["as_strided"]is None and len(plan["backward"])==3,"complete original case792 identity")
 need([x["retain_graph"]for x in plan["backward"]]==[True,False,False],"original three retain flags")
 source_records={r["alias"]:r for r in relations};parse_cache={};primitive_calls={};vms=[]
 primitive_specs={"runtime__getw":V.PRIMITIVES["getw"],"runtime__so_uget":V.PRIMITIVES["so_uget"]}
 for name,p in primitive_specs.items():
  need(name in functions and source_records[name]["before"]==p,"exact whole canonical primitive "+name)
  original=source_records[name]["whole_before_utf8"];need(pin(original.encode())==p,"complete primitive body "+name)
 class ModelVM(V.VM):
  def __init__(self,raw,fs=None):
   super().__init__(functions if fs is None else fs,raw);self.cache=parse_cache if fs is None else{};self.request_body=b"";self.output=bytearray(256);self.stack=[];self.deepest=[]
   vms.append(self);STATE["call_maps"].append(self.calls);STATE["vm"]=self
  def call(self,name,args):
   self.stack.append(dict(function=name,args=list(args)))
   if len(self.stack)>len(self.deepest):self.deepest=list(self.stack)
   try:
    if name in primitive_specs and len(args)==2 and args[0]==1:
     need(self.functions[name]==functions[name],"complete pinned primitive body unchanged")
     self.calls[name]=self.calls.get(name,0)+1;primitive_calls[name]=primitive_calls.get(name,0)+1
     if name=="runtime__so_uget":return owner_read(self,args[1])
     return self.get(args[1])
    return super().call(name,args)
   except BaseException:
    if not hasattr(self,"failed_stack"):self.failed_stack=list(self.stack)
    raise
   finally:self.stack.pop()
 def call(v,n,*a):
  STATE["vm"]=v
  return v.call("runtime__"+n,list(a))
 def field(v,n,o):return call(v,"getw",1,call(v,"dptr",1,n)+o)
 def put(v,at,value):return call(v,"putw",1,at,value)
 def audit(v,label):
  value=call(v,"so_audit",1);need(value==0 and v.physical(0)==0,"full Owner audit "+label)
  return dict(label=label,result=value,error=v.physical(0))
 def complete_census(v):
  tables={}
  for kind in range(1,9):
   rows=[]
   for index in range(1,slots+1):
    at=128+((kind-1)*slots+index-1)*64
    words=[call(v,"so_uget",1,at+i*8)for i in range(8)]
    if words[1]==1:rows.append(dict(index=index,handle=(words[0]<<32)|(kind<<24)|index,words=words))
   tables[str(kind)]=rows
  live={}
  for n in range(1,v.physical(8)):
   ptr=call(v,"dptr",1,n);words=[call(v,"getw",1,ptr+i*8)for i in range(84)]
   if words[38]==1:live[str(n)]=words
  pages=[]
  for page in range(256):
   pointer=call(v,"getw",1,4096+8*page);handle=call(v,"getw",1,6144+8*page)
   need(bool(pointer)==bool(handle),"complete descriptor directory pointer/Buffer pairing")
   if pointer:pages.append(dict(index=page,pointer=pointer,buffer_handle=handle))
  return dict(tables=tables,live_descriptors84=live,directory_pages=pages)
 def exact_released(census,baseline):
  need(not census["live_descriptors84"],"all original tensor and gradient descriptors released")
  need(census["directory_pages"]==baseline["directory_pages"],"exact original cached page pointer/Buffer inventory")
  need(census["tables"]==baseline["tables"],"all eight live tables equal original HIA page-only baseline")
 def metadata(v,node):
  rank=field(v,node,0);count=field(v,node,8);dtype=field(v,node,576);width=call(v,"dtype_width",dtype)
  need(rank<=4 and count<=6 and 0<width<=8,"bounded exact original tensor shape/width")
  sp=call(v,"rankn_shape_base",1,node);tp=call(v,"rankn_stride_base",1,node)
  shape=[call(v,"getw",1,sp+8*j)for j in range(rank)]
  strides=[call(v,"getw",1,tp+8*j)for j in range(rank)]
  data=field(v,node,16);raw=b"".join(call(v,"typed_load",1,data+j*width,width).to_bytes(width,"little")for j in range(count))
  version_token=field(v,node,224);version_row=call(v,"so_version_live",1,version_token)
  need(version_row!=0,"actual live Version row")
  version=call(v,"so_uget",1,version_row+16)
  value=dict(dtype={13:"torch.complex32",0:"torch.float32"}[dtype],is_leaf=field(v,node,40)==0,requires_grad=field(v,node,32)==1,shape=shape,strides=strides,storage_offset=field(v,node,232)//width,version=version,raw_hex=raw.hex())
  need(v.physical(0)==0,"metadata complete HIA reads preserve clear error")
  return dict(value=value,node=node,kind=field(v,node,40),tensor_token=field(v,node,192),storage_token=field(v,node,216),version_token=version_token,version_row=version_row,width=width)
 def check_expected(v,node,ref,label):
  need(ref["kind"]=="value"and type(ref["value"])is dict,"complete original reference metadata "+label)
  got=metadata(v,node);need(got["value"]==ref["value"],"whole original reference metadata/raw/version "+label)
  return dict(label=label,actual=got,expected=ref["value"],all_fields_equal=True)
 def construct(v,dtype,requires,hexdata,label):
  # The complete original literal reader uses state scratch shape offset 2048.
  need(source_records["runtime__scalar_previous_typed_from_wire"]["before"]=={"bytes":11938,"sha256":"6ab5194b9d1a258e3009d4a142b91f27f79bb189e9ac5566b38c4dbd38033d73"},"whole current original literal reader pin")
  old_next=v.physical(8);sp=2048;need(v.physical(0)==0,label+" original fixed shape scratch")

  for j in range(4):
   value=6 if j==0 else 0;written=put(v,sp+8*j,value)
   need(written==value and call(v,"getw",1,sp+8*j)==value and v.physical(0)==0,label+" original putw value-return and exact shape readback")
  node=call(v,"typed_descriptor",1,1,sp,requires,1,dtype);need(node!=0 and v.physical(0)==0,label+" exact typed descriptor")
  data=field(v,node,16);raw=bytes.fromhex(hexdata);need(len(raw)==24,"exact six four-byte literal words")
  for at in range(0,len(raw),4):need(call(v,"typed_store",1,data+at,4,int.from_bytes(raw[at:at+4],"little"))==1,label+" exact typed literal")
  token=call(v,"publish_tensor",1,node);need(token!=0 and v.physical(0)==0,label+" public token")
  need(call(v,"finish_command",1,old_next)==1,label+" complete request cleanup")
  audit(v,label);return dict(node=node,token=token,old_next=old_next,shape_pointer=sp,data_pointer=data)
 def strict(v,node,req,answer,label):
  before=bytes(v.memory);got=call(v,"normalization_cast_complex32_leaf_r47_v1",1,node,req)
  need(got==answer,label+" exact strict helper result expected "+str(answer)+" got "+str(got))
  need(bytes(v.memory)==before,label+" validator preserves all Owner bytes")
  return dict(label=label,node=node,requires=req,expected=answer,actual=got,owner=pin(before),all_bytes_unchanged=True)
 STATE["phase"]="canonical Owner read wrapping boundary"
 owner_boundary=owner_read_boundary(V,functions["runtime__so_uget"])
 STATE["phase"]="real init_state"
 slots=64;pool=1048576;raw=bytearray(139264+552*slots+144+pool);raw[139280:139288]=slots.to_bytes(8,"little")
 v=ModelVM(raw);need(call(v,"so_state_size",slots,pool)==len(raw)-139264,"original complete Owner size")
 need(call(v,"init_state",1,slots,pool)==1 and v.physical(0)==0,"original real init_state")
 initial=audit(v,"original initial state");initial_snapshot=snap(v,"original HIA initialized state")
 # Independent original-HIA baseline establishes the sole cache-owned page.
 baseline_vm=ModelVM(raw)
 need(call(baseline_vm,"init_state",1,slots,pool)==1 and baseline_vm.physical(0)==0,"original page-baseline init")
 need(call(baseline_vm,"descriptor_page",1,1)==1 and baseline_vm.physical(0)==0,"original complete descriptor_page allocation")
 audit(baseline_vm,"original page-only baseline")
 page_baseline=complete_census(baseline_vm)
 need(not page_baseline["live_descriptors84"] and len(page_baseline["directory_pages"])==1,"page baseline has no tensor descriptor")
 need({k:len(x)for k,x in page_baseline["tables"].items()}=={"1":0,"2":1,"3":0,"4":0,"5":0,"6":1,"7":0,"8":0},"only original descriptor-page Storage/Buffer remain")
 page_storage=page_baseline["tables"]["2"][0];page_buffer=page_baseline["tables"]["6"][0]
 need(page_storage["words"][3:7]==[172032,172032,1,1] and page_buffer["words"][2]==page_storage["handle"] and page_buffer["words"][3:]==[1,0,0,0,0],"exact original complete page Owner rows")
 page_baseline_snapshot=snap(baseline_vm,"original HIA page-only baseline")
 STATE["vm"]=v
 STATE["phase"]="tracked C32 literal construction"
 root=construct(v,13,1,plan["raw_hex"],"tracked C32 root")
 positives=[strict(v,root["node"],1,1,"complete newly published tracked C32 root")]
 before_root=check_expected(v,root["node"],expected["forward"]["state"]["input"],"forward input")
 STATE["phase"]="public cast to F32"
 old_next=v.physical(8);out=call(v,"cast_public_to_copy_r48_v1",1,root["node"],0,0)
 need(out!=0 and v.physical(0)==0,"complete public C32 to F32 cast")
 out_token=call(v,"publish_tensor",1,out);need(out_token!=0 and v.physical(0)==0,"cast output public token")
 need(call(v,"finish_command",1,old_next)==1,"complete cast cleanup")
 audit(v,"complete cast");need(call(v,"normalization_cast_graph_r46_v1",1,out)==2,"full recorded cast graph")
 forward=dict(root=root,output_node=out,output_public_token=out_token,input=before_root,output=check_expected(v,out,expected["forward"]["state"]["output"],"forward output"))
 snap(v,"complete original forward");backward=[]
 for ordinal,item in enumerate(plan["backward"]):
  STATE["phase"]="original backward "+str(ordinal+1)+" seed"
  need(item["seed_dtype"]=="float32"and item["seed_shape"]==[6]and item["seed_kind"]=="normal","unchanged full original seed")
  seed=construct(v,0,0,item["seed_raw_hex"],"original seed "+str(ordinal+1));before=snap(v,"before backward "+str(ordinal+1))
  STATE["phase"]="complete original backward executor "+str(ordinal+1)
  v.output=bytearray(256)
  answer=call(v,"normalization_cast_command_execute_r46_v1",1,3,32,out,seed["node"],int(item["retain_graph"]))
  response=[int.from_bytes(v.output[32+8*j:40+8*j],"little")for j in range(4)]
  need(answer==0 and v.physical(0)==0 and response[0]==0,"complete original backward success "+str(ordinal+1))
  need(response[1]>0 and response[2]>0,"original backward response visits/leaf counts")
  audit(v,"after full backward "+str(ordinal+1));STATE["phase"]="public gradient "+str(ordinal+1)
  gradient_token=call(v,"gradient_get_public",1,root["token"])
  need(gradient_token!=0 and v.physical(0)==0,"actual public gradient getter "+str(ordinal+1))
  gradient=call(v,"rankn_previous_public_node",1,gradient_token)
  need(gradient!=0 and v.physical(0)==0,"actual public gradient token resolves")
  positives.append(strict(v,root["node"],1,1,"tracked root after backward "+str(ordinal+1)))
  positives.append(strict(v,gradient,0,1,"public bound gradient after backward "+str(ordinal+1)))
  got=check_expected(v,gradient,expected["backward"][ordinal]["after"]["root_grad"],"root gradient "+str(ordinal+1))
  need(expected["backward"][ordinal]["result"]["kind"]=="value"and expected["backward"][ordinal]["result"]["value"]is None,"original backward success contract")
  after=snap(v,"after original backward "+str(ordinal+1))
  backward.append(dict(ordinal=ordinal+1,seed=seed,retain_graph=item["retain_graph"],returned=answer,output_words=response,gradient_public_token=gradient_token,gradient=got,before=before,after=after,reference_warnings=expected["backward"][ordinal]["result"]["warnings"],warning_capture_executed=False))
  STATE["phase"]="release step handles "+str(ordinal+1)
  need(call(v,"drop_tensor",1,gradient_token)==1 and v.physical(0)==0,"actual gradient public-handle release")
  need(call(v,"drop_tensor",1,seed["token"])==1 and v.physical(0)==0,"actual seed public-handle release")
  audit(v,"after original step handle cleanup "+str(ordinal+1))
  print(json.dumps(dict(phase="C32_original_case792_backward",ordinal=ordinal+1,root=root["node"],gradient=gradient,version=got["actual"]["value"]["version"],steps=v.steps),sort_keys=True),flush=True)
 STATE["phase"]="strict complete Owner negative controls"
 stable=bytes(v.memory);last_gradient=gradient;end=v.physical(8);clock=v.physical(120)
 p=call(v,"dptr",1,root["node"]);gp=call(v,"dptr",1,last_gradient)
 need(bytes(v.memory)==stable,"read-only negative fixture lookup")
 controls=[
  ("root requires mismatch",p+32,0),("root kind mismatch",p+40,44),("root flags mismatch",p+664,1),
  ("root birth zero",p+320,0),("root birth future",p+320,clock+1),("root dtype mismatch",p+576,7),
  ("root rank outside inline",p,5),("root Tensor missing",p+192,0),("root Storage missing",p+216,0),
  ("root Version missing",p+224,0),("invalid gradient flag",p+360,2),("self gradient",p+384,root["node"]),
  ("out of range gradient",p+384,end),("stale gradient generation",p+392,field(v,last_gradient,320)+1),
  ("bound gradient requires-grad",gp+32,1),("bound gradient dtype",gp+576,7),
  ("bound gradient shape",gp+96,7),("bound gradient unretained",gp+400,0)]
 negative=[]
 for label,at,value in controls:
  trial=ModelVM(stable);trial.word(at,value);negative.append(strict(trial,root["node"],1,0,label))
 prior=ModelVM(stable);prior.word(0,9);positives.append(strict(prior,root["node"],1,1,"valid leaf preserves preexisting error nine"))
 need(bytes(v.memory)==stable,"negative cases never modify positive original model state")
 STATE["phase"]="complete original release cleanup";STATE["vm"]=v
 need(call(v,"drop_tensor",1,out_token)==1 and v.physical(0)==0,"original output release")
 need(call(v,"drop_tensor",1,root["token"])==1 and v.physical(0)==0,"original root release")
 audit(v,"after all public original handles released")
 final=snap(v,"all original public handles released")
 STATE["phase"]="complete eight table and descriptor census"
 final_census=complete_census(v);tables=final_census["tables"];live=final_census["live_descriptors84"]
 exact_released(final_census,page_baseline)
 census_mutants=[]
 for label in("extra Buffer","extra Storage","missing page","wrong page Storage","live tensor descriptor"):
  trial=json.loads(json.dumps(final_census))
  if label=="extra Buffer":trial["tables"]["6"].append(dict(index=64,handle=99,words=[1,1,99,1,0,0,0,0]))
  elif label=="extra Storage":trial["tables"]["2"].append(dict(index=64,handle=99,words=[1,1,0,32,32,1,1,0]))
  elif label=="missing page":trial["directory_pages"]=[]
  elif label=="wrong page Storage":trial["tables"]["6"][0]["words"][2]+=1
  else:trial["live_descriptors84"]["1"]=[0]*84
  rejected=False
  try:exact_released(trial,page_baseline)
  except AssertionError:rejected=True
  need(rejected,"exact release census rejects "+label);census_mutants.append(dict(name=label,rejected=True))
 visited=set()
 for vm in vms:visited.update(vm.calls)
 bodies={n:dict(pin=pin(functions[n].encode()),whole_utf8=functions[n],source=source_records[n])for n in sorted(visited)}
 need(len(negative)==18 and len(backward)==3,"complete bounded original C32 model population")
 return dict(schema="r47.complex32.original-case792-owner-model.v1",status="PASS_ORIGINAL_CASE792_C32_THREE_BACKWARDS_AND_OWNER_MODEL_ONLY",
  source_reference=pin(case_raw),original_case_id=792,initial=initial,initial_snapshot=initial_snapshot,
  synthetic_initial_state=dict(slots=slots,pool_bytes=pool,bootstrap_slot_word_only=True,original_init_state_executed=True,not_historical_owner=True),
  forward=forward,backward=backward,strict_positive_controls=positives,strict_negative_controls=negative,
  final=final,final_all_eight_live_tables=tables,final_all_live_descriptors84=live,
  original_page_only_baseline=page_baseline,original_page_baseline_snapshot=page_baseline_snapshot,final_complete_release_census=final_census,release_census_mutants=census_mutants,
  whole_memory_objects=STATE["objects"],snapshots=STATE["records"],
  complete_visited_bodies=bodies,per_vm_calls=STATE["call_maps"],primitive_calls=primitive_calls,
  owner_primitive_boundary=owner_boundary,
  primitive_scope=dict(exact_full_body_bindings=primitive_specs,no_r43_prefix_shortcut=True,no_float_arithmetic_shortcut=True,all_other_calls_ordinary_hia=True),
  counts=dict(original_cases=1,original_backward_steps=3,negative_owner_controls=len(negative),positive_owner_controls=len(positives),visited_functions=len(bodies)),
  warning_capture_executed=False,client_guards_executed=False,whole_owners_protocol_step_executed=False,
  source_gate_executed=False,compiler_executed=False,native_executed=False)
