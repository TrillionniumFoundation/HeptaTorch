"""Bounded follow-up on full Owner states produced by the original-constructor model.
No historical Owner is invented; each seed state is bound to a complete model
snapshot. Full HIA validators and repeated backward execute in the pinned VM.
"""
import hashlib,json
HELPER="runtime__normalization_cast_fp8_leaf_r47_v1"
CAPTURE="runtime__normalization_cast_capture_r46_v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(vm_module,functions,first_proof,reference_rows,transaction_module,owners_raw,runtime_definitions,primitive_engine,instruction_plan):
 need(first_proof["schema"]=="r47.fp8-source.original-owner-constructor-model-proof.v1","complete constructor proof")
 need(len(first_proof["results"])==4 and not first_proof["native_executed"],"four independent model states only")
 refs={r["case_id"]:r for r in reference_rows};objects=first_proof["whole_memory_objects"]
 cache={};visited=set();call_maps=[];outputs=[];negative=[];mutations=[];captures=[]
 def snapshot(row):
  descriptor=row["first_backward"];item=objects[descriptor["sha256"]];raw=bytes.fromhex(item["hex"])
  need(pin(raw)=={k:descriptor[k]for k in("bytes","sha256")}and item["bytes"]==len(raw),"full model Owner snapshot")
  return raw
 class VM(vm_module.VM):
  def __init__(self,raw,fs=None):
   super().__init__(functions if fs is None else fs,raw);self.cache=cache if fs is None else{};call_maps.append(self.calls)
  def call(self,name,args):
   capture=name==CAPTURE;before=bytes(self.memory)if capture else None
   result=primitive_engine.dispatch(self,name,args,lambda n,a:instruction_plan.call(self,n,a))
   if capture and self.physical(0)in(64214,64215,64216,64217):
    need(result==0 and bytes(self.memory[8:])==before[8:],"full repeat capture only modifies existing error word")
    captures.append(dict(function=name,args=args,returned=result,status=self.physical(0),before=pin(before),after=pin(bytes(self.memory)),all_non_error_bytes_unchanged=True))
   return result
 def call(v,n,*a):return v.call("runtime__"+n,list(a))
 def field(v,node,offset):return call(v,"getw",1,call(v,"dptr",1,node)+offset)
 def put(v,at,value):return call(v,"putw",1,at,value)
 def mutate_word(raw,node,offset,value):
  v=VM(raw);p=call(v,"dptr",1,node);physical=call(v,"object_address",1,p+offset);b=bytearray(raw)
  need(0<=physical<=len(b)-8,"complete descriptor mutation range");b[physical:physical+8]=value.to_bytes(8,"little")
  return bytes(b)
 def resource_word(raw,row,offset,value):
  at=139264+row+offset;b=bytearray(raw);need(0<=at<=len(b)-8,"complete Owner table mutation range")
  b[at:at+8]=value.to_bytes(8,"little");return bytes(b)
 def check_leaf(raw,node,req,expected,label,case_id,fs=None):
  v=VM(raw,fs);before=bytes(v.memory);answer=v.call(HELPER,[1,node,req])
  need(answer==expected,"strict complete helper result "+label)
  need(bytes(v.memory)==before,"full validator preserves all Owner bytes "+label)
  result=dict(case_id=case_id,label=label,node=node,requires=req,expected=expected,actual=answer,owner=pin(raw),calls=v.calls,steps=v.steps,full_memory_unchanged=True)
  return result
 for row in first_proof["results"]:
  case_id=row["case_id"];raw=snapshot(row);root=row["construction"]["published"]["node"];gradient=row["public_gradient"]["node"];output=row["output"]["node"]
  r=refs[case_id];plan=json.loads(r["plan"]["whole_utf8"]);reference=json.loads(r["reference"]["whole_utf8"])
  need(r["reference"]["sha256"]==row["reference"]["sha256"],"same complete fixed reference")
  v=VM(raw);dtype=field(v,root,576);need(dtype in(14,15,16,17),"four exact FP8 physical dtypes")
  need(call(v,"so_audit",1)==0 and v.physical(0)==0,"original complete positive Owner audit")
  positive=[check_leaf(raw,root,1,1,"published tracked root",case_id),check_leaf(raw,gradient,0,1,"published bound gradient",case_id)]
  end=v.physical(8);clock=v.physical(120);incoming=field(v,root,208)
  cases=[
   ("rank outside inline domain",root,0,5),
   ("dtype below FP8",root,576,13),
   ("dtype above FP8",root,576,18),
   ("tracked requirement mismatch",root,32,0),
   ("nonleaf kind",root,40,44),
   ("named-view flags",root,664,1),
   ("zero birth",root,320,0),
   ("future birth",root,320,clock+1),
   ("invalid public scalar",root,200,3),
   ("invalid public generation",root,200,(2<<32)|2),
   ("queue exceeds incoming",root,312,incoming+1),
   ("tracked root masquerades bound gradient",root,400,1),
   ("saved word 344",root,344,1),
   ("saved word 352",root,352,1),
   ("forbidden hold 584",root,584,1),
   ("forbidden hold 592",root,592,1),
   ("bound flag not one",root,360,2),
   ("self gradient binding",root,384,root),
   ("out-of-range gradient binding",root,384,end),
   ("stale gradient birth",root,392,field(v,gradient,320)+1),
   ("unretained bound gradient",gradient,400,0),
   ("bound gradient dtype mismatch",gradient,576,14 if dtype!=14 else 15),
   ("bound gradient shape mismatch",gradient,96,field(v,gradient,96)+1),
   ("bound gradient has requires-grad",gradient,32,1),
   ("bound gradient is not plain",gradient,664,1)]
  for label,node,off,value in cases:
   changed=mutate_word(raw,node,off,value);negative.append(check_leaf(changed,root,1,0,label,case_id))
  for node,req,label in((0,1,"zero node"),(end,1,"node at exclusive end"),(root,2,"requires outside boolean")):
   negative.append(check_leaf(raw,node,req,0,label,case_id))
  # Deep resource checks use the exact descriptor/table identities already recorded.
  if case_id==1386:
   deep=[
    ("zero Tensor token",mutate_word(raw,root,192,0)),
    ("zero Storage token",mutate_word(raw,root,216,0)),
    ("zero Version token",mutate_word(raw,root,224,0)),
    ("private live bit cleared",mutate_word(raw,root,304,0)),
    ("retainer total without a child",mutate_word(raw,root,600,field(v,root,600)+1))]
   sr=row["construction"]["published"]["rows"]["storage"]["row"];vr=row["construction"]["published"]["rows"]["version"]["row"]
   for off,value,label in((40,0,"storage base missing"),(48,0,"storage Owner missing"),(56,1,"storage retired state")):
    deep.append((label,resource_word(raw,sr,off,value)))
   deep.append(("Version reference count zero",resource_word(raw,vr,24,0)))
   for label,changed in deep:
    negative.append(check_leaf(changed,root,1,0,label,case_id))
    prior=bytearray(changed);prior[0:8]=(9).to_bytes(8,"little")
    negative.append(check_leaf(bytes(prior),root,1,0,label+" with preexisting error",case_id))
  repeated=[]
  stable=raw
  for ordinal in(1,2):
   item=plan["backward"][ordinal]
   need(item["seed_dtype"]=="float32"and item["seed_shape"]==[6]and item["retain_graph"]is False,"exact original repeat seed and retain flag")
   seedbytes=bytes.fromhex(item["seed_raw_hex"]);build=VM(stable);old_next=build.physical(8)
   shape_at=call(build,"alloc",1,32);need(shape_at!=0 and build.physical(0)==0,"original repeat shape allocation")
   for j in range(4):put(build,shape_at+8*j,6 if j==0 else 0)
   seed_node=call(build,"typed_descriptor",1,1,shape_at,0,1,0);need(seed_node!=0 and build.physical(0)==0,"original repeat F32 seed constructor")
   address=field(build,seed_node,16)
   for j in range(0,len(seedbytes),4):need(call(build,"typed_store",1,address+j,4,int.from_bytes(seedbytes[j:j+4],"little"))==1,"original repeat literal writer")
   seed_token=call(build,"publish_tensor",1,seed_node);need(seed_token!=0 and build.physical(0)==0,"original repeat seed publication")
   need(call(build,"finish_command",1,old_next)==1 and call(build,"so_audit",1)==0 and build.physical(0)==0,"complete repeat seed Owner audit")
   stable=bytes(build.memory);original_owner=bytes(stable);trial=VM(stable)
   answer=call(trial,"normalization_cast_command_execute_r46_v1",1,2,32,output,seed_node,0)
   status=trial.physical(0);need(answer==0 and status==64200+dtype,"full original command executor returns distinct FP8 failure")
   need(captures and captures[-1]["args"][1]==root and captures[-1]["status"]==status,"error reached actual root capture")
   need(bytes(original_owner)==stable,"modeled original Owner untouched while executing separate trial")
   # The exact Owner post-entry control is proved independently below. It discards
   # this trial for every scalar-reply classifier outcome and returns original.
   committed=original_owner;check=VM(committed)
   need(check.physical(0)==0 and call(check,"so_audit",1)==0 and call(check,"normalization_cast_graph_r46_v1",1,output)==2,"unchanged complete graph after exact rollback")
   need(check_leaf(committed,root,1,1,"root after failed repeat rollback",case_id)["actual"]==1,"unchanged root binding")
   gradient_at=field(check,gradient,16);gradient_count=field(check,gradient,8);gradient_raw=bytes(check.memory[check.address(gradient_at):check.address(gradient_at)+gradient_count])
   expected=reference["backward"][ordinal]["after"]["root_grad"]["value"]
   need(gradient_raw.hex()==expected["raw_hex"],"original repeat gradient bytes preserved")
   version_token=field(check,gradient,224);version_row=call(check,"so_version_live",1,version_token)
   need(version_row!=0 and call(check,"so_uget",1,version_row+16)==expected["version"],"original repeat gradient Version counter preserved")
   err=reference["backward"][ordinal]["result"]["error"]
   typename={14:"Float8_e4m3fn",15:"Float8_e4m3fnuz",16:"Float8_e5m2",17:"Float8_e5m2fnuz"}[dtype]
   need(err["type"]=="NotImplementedError"and err["message"]=='"add_stub" not implemented for \''+typename+"'","exact original second/third error contract")
   repeated.append(dict(ordinal=ordinal+1,seed_node=seed_node,seed_public_token=seed_token,retained=False,result=answer,status=status,original_reference_error=err,before=pin(stable),trial=pin(bytes(trial.memory)),after_rollback=pin(committed),whole_original_owner_unchanged=True,complete_executor_calls=trial.calls,steps=trial.steps))
   stable=committed
  outputs.append(dict(case_id=case_id,source_snapshot=row["first_backward"],positive=positive,repeated=repeated,seed_fixture_scope="Original exact F32 seed constructor/literal/publish/cleanup for each modeled request. Earlier model seed handles remain live; this is not a historical wire/Owner reconstruction."))
  if case_id==1386:
   helper=functions[HELPER];base_gradient_type=field(v,gradient,576)
   mutation_cases=[
    ("skip complete local Owner validation",
     'fc_valid:u64 = call(fc_s,fc_n) {"function":"runtime__normalization_cast_local_r46_v1"}',
     'fc_valid:u64 = const() {"value":1}',
     mutate_word(raw,root,216,0)),
    ("skip exact live retainer census",
     'ft_holds:u64 = call(ft_s,ft_n) {"function":"runtime__native_complex_named_retains_valid_r47_v1"}',
     'ft_holds:u64 = const() {"value":1}',
     mutate_word(raw,output,640,root)),
    ("skip both independent bound gradient dtype and shape checks",
     'fh_shape:u64 = call(fh_s,fh_n,fh_gradient) {"function":"runtime__gradient_shape_matches"}',
     'fh_shape:u64 = const() {"value":1}',
     mutate_word(raw,gradient,576,15 if base_gradient_type==14 else 14)),
    ("lose original error word on rejection",
     'fr_restored:u64 = call(fr_s,fr_zero,fr_saved_error) {"function":"runtime__putw"}',
     'fr_restored:u64 = const() {"value":0}',
     mutate_word(raw,root,304,0))]
   for label,old,new,invalid in mutation_cases:
    need(helper.count(old)==1,"unique complete-body mutation "+label)
    changed=helper.replace(old,new,1);fs=dict(functions);fs[HELPER]=changed;additional=[];detected=False;failure=None
    if label=="skip both independent bound gradient dtype and shape checks":
     other="runtime__normalization_cast_guard_binding_count_r46_v1";prior=fs[other]
     old_check='cad_shape:u64 = call(vs,vi,vg) {"function":"runtime__gradient_shape_matches"}'
     new_check='cad_shape:u64 = const() {"value":1}'
     need(prior.count(old_check)==1,"unique second complete binding guard")
     revised=prior.replace(old_check,new_check,1);need(revised.count(new_check)==1 and revised.replace(new_check,old_check,1)==prior,"whole second-guard inverse")
     fs[other]=revised;additional.append(dict(function=other,before_span=old_check,after_span=new_check,whole_before=prior,whole_after=revised,before=pin(prior.encode()),after=pin(revised.encode())))
    try:check_leaf(invalid,root,1,0,label,case_id,fs)
    except (AssertionError,ValueError,KeyError,IndexError)as e:detected=True;failure=dict(type=type(e).__name__,message=str(e))
    need(detected,"actual helper mutation detected "+label)
    mutations.append(dict(name=label,function=HELPER,before_span=old,after_span=new,whole_before=pin(helper.encode()),whole_after=pin(changed.encode()),additional_exact_mutations=additional,owner=pin(invalid),detected=detected,failure=failure))
  print(json.dumps(dict(phase="complete_original_case",case_id=case_id,negative_controls=len(negative),mutations=len(mutations)),sort_keys=True),flush=True)
 transaction=transaction_module.verify(vm_module,functions,owners_raw,runtime_definitions)
 need(len(transaction["rollback_rows"])==32 and len(transaction["mutations"])==6,"all exact Owner rollback branches and mutations")
 # The original VM only initializes calls once and monotonically increments it.
 # Union each retained complete map once; no Owner state/result/branch is cached.
 for call_map in call_maps:visited.update(call_map)
 bodies={}
 for name in sorted(visited):
  need(name.startswith(("runtime__","owners__","rng03__")),"complete aliased model function")
  bodies[name]=dict(pin=pin(functions[name].encode()),whole_utf8=functions[name])
 return dict(schema="r47.fp8-repeat-owner-negative-model.v1",status="PASS_FULL_HELPERS_AND_BOUNDED_REPEAT_OWNER_MODEL_ONLY",source_index=first_proof["source_index"],source_constructor_proof=pin((json.dumps(first_proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()),cases=outputs,negative_controls=negative,helper_mutations=mutations,capture_atomicity=captures,existing_owner_rollback=transaction,complete_visited_function_bodies=bodies,call_aggregation=dict(strategy="same exact per-VM call maps; terminal union",per_vm_calls=call_maps,whole_original_call_counts_preserved=True),counts=dict(original_cases=len(outputs),original_repeat_steps=sum(len(x["repeated"])for x in outputs),negative_controls=len(negative),helper_mutations=len(mutations),rollback_states=len(transaction["rollback_rows"]),rollback_mutations=len(transaction["mutations"])),full_historical_owner_reconstructed=False,full_owners_step_impl_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False)
