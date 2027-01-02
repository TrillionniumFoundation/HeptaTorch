"""Join the unchanged paired layout proof to the actually executed MACHINE HIA header record.
This pure data reader never invokes the HIA model, compiler, linker or application.
"""
import hashlib,json,struct

_HEADER_FIXED={
 "header_model":{"bytes":24974,"sha256":"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"},
 "header_parent_source":{"bytes":307129,"sha256":"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},
 "header_candidate_source":{"bytes":309879,"sha256":"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},
 "header_source_derivation":{"bytes":7824,"sha256":"d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"}}
_HEADER_AUTHORITY="Whole fixed old actual image and independent complete two-image relocation/layout relation; not a new HIA emitter-model execution."

def _hj_need(x,message):
 if not x:raise ValueError(message)
def _hj_pin(b):
 _hj_need(type(b)is bytes,"whole immutable header input bytes")
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def _hj_short(p):return {k:p[k]for k in("bytes","sha256")}
def _hj_same(a,b,message):
 _hj_need(json.dumps(a,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False),message)
def _hj_int(v,low,high,message):_hj_need(type(v)is int and low<=v<=high,message)
def _hj_hex(s,n,message):
 _hj_need(type(s)is str and len(s)==2*n,message)
 b=bytes.fromhex(s);_hj_need(b.hex()==s and len(b)==n,message);return b

def verify_complete_header_evidence(paired,model,links,old_image,new_image,original_inputs):
 """Check both original evidence roles without rewriting either execution claim."""
 _hj_need(set(original_inputs)==set(_HEADER_FIXED),"all four whole HIA-header authority inputs")
 input_pins={}
 for name,want in _HEADER_FIXED.items():
  actual=_hj_pin(original_inputs[name]);_hj_same(_hj_short(actual),want,"fixed full header authority "+name);input_pins[name]=actual
 _hj_need(type(old_image)is bytes and type(new_image)is bytes and 4096<=len(old_image)<=16777216 and 4096<=len(new_image)<=16777216,"whole original two images under original16MiB")
 _hj_need(set(links)=={"old","new"},"both whole linked-image roles")
 before,after=old_image[:4096],new_image[:4096]
 _hj_need(paired["schema"]=="heptatorch.mov32.full-header-code-layout-relation.v1","original paired header schema")
 _hj_need(paired["all64_stack_same"]is True and paired["entire_other_header_bytes_equal"]is True,"original paired stack and complete other-header predicates")
 _hj_need(paired["header_HIA_model_rerun"]is False and paired["authority"]==_HEADER_AUTHORITY,"truthful unchanged paired non-execution authority")
 _hj_same(paired["before"],_hj_pin(before),"complete old header identity")
 _hj_same(paired["after"],_hj_pin(after),"complete new header identity")
 _hj_need(_hj_hex(paired["whole_before_hex"],4096,"whole old header hex")==before and _hj_hex(paired["whole_after_hex"],4096,"whole new header hex")==after,"both full raw header bodies")

 for side,image in(("old",old_image),("new",new_image)):
  row=links[side];_hj_same(row["image"],_hj_pin(image),"whole linked "+side+" image")
  _hj_same(row["header"],_hj_pin(image[:4096]),"whole linked "+side+" header")
  _hj_need(type(row["units"])is list and len(row["units"])==64 and type(row["startup_calls"])is list and len(row["startup_calls"])==2,"complete64 placement and both startup calls")
 _hj_same(links["old"]["stack"],links["new"]["stack"],"entire all64 stack evidence unchanged")
 stack=links["new"]["stack"];maximum=stack["maximum_path_bytes"];required=stack["required_stack_bytes"]
 _hj_int(maximum,0,8384512,"original exact stack path cap");_hj_int(required,4096,8388608,"original exact stack cap")
 _hj_need(required==maximum+4096 and stack["reserved_helper_and_startup_bytes"]==4096,"original stack reserve")
 rounded=(required+4095)&~4095;_hj_need(rounded<=8388608,"original page-rounded stack cap")

 _hj_need(model["schema"]=="r54.logical-not.complete-current-image-startup-stack.v1","actual MACHINE header schema")
 _hj_need(model["whole_actual_HIA_header_executed"]is True and model["all_original_error_guard_cleanup_bytes_checked"]is True and model["complete64_machine_replay_required"]is True,"actual complete HIA model belongs to MACHINE stage")
 _hj_need(model["application_executed"]is False and model["actual_callee_identity_claimed"]is False and model["old_image_equality_required"]is False and model["old_object_equality_required"]is False and model["resource_test_qualification"]is None,"original conservative header scope")
 _hj_same(model["current_native"],_hj_short(_hj_pin(new_image)),"actual modeled whole image equals paired new image")
 _hj_same(model["complete_header"],_hj_short(_hj_pin(after)),"actual modeled full header equals paired new header")
 _hj_need(_hj_hex(model["complete_header_hex"],4096,"whole actual HIA-emitted header")==after,"complete actual HIA header bytes")
 _hj_same(_hj_short(model["complete_original_model"]),_HEADER_FIXED["header_model"],"whole actual HIA model source")
 _hj_need(set(model["complete_actual_linker_sources"])==set(_HEADER_FIXED)-{"header_model"},"entire actual linker source authority")
 for name in set(_HEADER_FIXED)-{"header_model"}:_hj_same(_hj_short(model["complete_actual_linker_sources"][name]),_HEADER_FIXED[name],"whole actual linker authority "+name)
 _hj_same(model["source_relation"],{"bytes":668113,"sha256":"df9e4102201bdeb80916b9d014865b763a62681860fdc88168bbcb219c415b72"},"whole actual fixed linker derivation")
 expected_stack={"maximum_path_bytes":maximum,"required_stack_bytes":required,"reserved_usable_bytes":rounded,"guard_bytes_each":4096,"stack_mapping_bytes":rounded+8192,"stack_top_offset":rounded+4096,"maximum_stack_bytes":8388608,"maximum_image_bytes":16777216}
 _hj_same({k:model[k]for k in expected_stack},expected_stack,"complete MACHINE stack/guard/extent binding")
 _hj_need(new_image[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<HH",new_image,16)==(2,62) and struct.unpack_from("<Q",new_image,372)[0]==required,"actual original ELF target and exact stack")
 expected_immediates=[{"offset":at,"value":value}for at,value in sorted({248:rounded+8192,305:rounded+8192,317:rounded,353:rounded+4096}.items())]
 _hj_same(model["current_immediates"],expected_immediates,"whole four actual stack immediates")
 for row in expected_immediates:_hj_need(struct.unpack_from("<I",new_image,row["offset"])[0]==row["value"],"actual stack immediate bytes")
 _hj_need((rounded+8192)-(rounded+4096)==4096 and (rounded+4096)-rounded==4096 and (rounded+4096)%16==0,"both original guard pages and stack alignment")

 edits=[];made=bytearray(before);relocations=[];targets={}
 for off in(96,104):
  _hj_need(struct.unpack_from("<Q",old_image,off)[0]==len(old_image) and struct.unpack_from("<Q",new_image,off)[0]==len(new_image),"both complete program segment extents")
  replacement=len(new_image).to_bytes(8,"little");edits.append({"offset":off,"before_hex":bytes(made[off:off+8]).hex(),"after_hex":replacement.hex(),"role":"program-segment-extent"});made[off:off+8]=replacement
 for index,(name,off)in enumerate((("step",875),("close",1357))):
  pair=[]
  for side,image in(("old",old_image),("new",new_image)):
   row=links[side]["startup_calls"][index];delta=struct.unpack_from("<i",image,off)[0];target=off+4+delta
   _hj_need(image[off-1]==0xe8 and 4096<=target and target+4<=len(image) and image[target:target+4]==b"\x55\x48\x89\xe5","whole actual startup direct call and target prologue")
   _hj_same(row,{"file_offset":target,"name":name,"operand":off,"signed_rel32":delta,"target":"owners/"+name},"entire linked startup target correspondence")
   pair.append(row)
  replacement=struct.pack("<i",pair[1]["signed_rel32"]);edits.append({"offset":off,"before_hex":bytes(made[off:off+4]).hex(),"after_hex":replacement.hex(),"role":name});made[off:off+4]=replacement
  target=pair[1]["file_offset"];targets[name]=target
  relocations.append({"role":name,"offset":off,"bytes_hex":replacement.hex(),"signed_rel32":pair[1]["signed_rel32"],"target_file_offset":target,"target_prologue_hex":new_image[target:target+4].hex()})
 _hj_same(paired["edits"],edits,"exact full four-edit header relation")
 _hj_need(bytes(made)==after,"all4096 original header bytes beyond four edits unchanged")
 for e in reversed(edits):
  off=e["offset"];b=bytes.fromhex(e["after_hex"]);_hj_need(bytes(made[off:off+len(b)])==b,"complete inverse header operand");made[off:off+len(b)]=bytes.fromhex(e["before_hex"])
 _hj_need(bytes(made)==before,"whole4096 header inverse")
 _hj_same(model["current_callsite_relocations"],relocations,"same two actual HIA-modeled and paired startup relocations")

 typed=model["all44_typed_SSA_CFG"];_hj_need(type(typed)is list and len(typed)==44,"all44 actual complete typed HIA functions")
 _hj_same([r["name"]for r in typed],["f"+str(i)for i in range(44)],"exact whole HIA function population")
 names={r["name"]for r in typed}
 for r in typed:
  for key in("blocks","instructions","max_block_parameters","ssa_definitions","typed_edges"):_hj_int(r[key],0,1<<30,"typed HIA record "+key)
  _hj_need(type(r["ordered_calls"])is list and all(type(n)is str and n in names for n in r["ordered_calls"]),"complete typed HIA callees")
 trace=model["complete_header_execution"]
 _hj_need(set(trace)=={"steps","ordered_calls","complete_loads","complete_stores"},"whole actual HIA execution record")
 _hj_int(trace["steps"],1,1<<30,"actual HIA step count")
 _hj_need(type(trace["ordered_calls"])is list and trace["ordered_calls"] and trace["ordered_calls"][0]=="f6" and all(type(n)is str and n in names for n in trace["ordered_calls"]),"actual complete header call trace")
 work=bytearray(128)
 for off,value in((64,len(new_image)),(88,targets["step"]),(96,targets["close"]),(104,maximum)):struct.pack_into("<Q",work,off,value)
 _hj_need(type(trace["complete_loads"])is list and type(trace["complete_stores"])is list and trace["complete_loads"] and trace["complete_stores"],"whole actual HIA memory event traces")
 for row in trace["complete_loads"]:
  _hj_need(type(row)is list and len(row)==2,"actual whole HIA load event");off,value=row;_hj_int(off,0,127,"actual model work offset");_hj_int(value,0,255,"actual model work byte");_hj_need(work[off]==value,"every actual model load binds current size, calls and stack")
 emitted=bytearray(4096)
 for row in trace["complete_stores"]:
  _hj_need(type(row)is list and len(row)==2,"actual whole HIA store event");off,value=row;_hj_int(off,0,4095,"actual header store offset");_hj_int(value,0,255,"actual header store byte");emitted[off]=value
 _hj_need(bytes(emitted)==after and trace["steps"]>=len(trace["ordered_calls"])+len(trace["complete_loads"])+len(trace["complete_stores"]),"entire ordered stored HIA header and complete trace population")
 _hj_need((trace["steps"],len(trace["ordered_calls"]),len(trace["complete_loads"]),len(trace["complete_stores"]))==(23822,204,40,1533),"entire fixed e157 HIA trace population")

 return {"schema":"heptatorch.disp8.final.whole-machine-HIA-and-paired-header-join.v1","status":"PASS_COMPLETE_ORIGINAL_HEADER_EVIDENCE_JOIN","old_image":_hj_pin(old_image),"new_image":_hj_pin(new_image),"old_header":_hj_pin(before),"new_header":_hj_pin(after),"all44_typed_functions":44,"HIA_header_execution_stage":"machine","actual_HIA_execution_steps":trace["steps"],"actual_HIA_calls":len(trace["ordered_calls"]),"actual_HIA_loads":len(trace["complete_loads"]),"actual_HIA_stores":len(trace["complete_stores"]),"paired_header_HIA_model_rerun":False,"machine_whole_actual_HIA_header_executed":True,"HIA_model_reexecuted_by_this_reader":False,"whole_four_edit_forward_inverse_checked":True,"all_authority_inputs":input_pins,"all_original_caps_unchanged":True}
