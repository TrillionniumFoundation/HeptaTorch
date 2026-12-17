"""Exact pure-clone constructor/VJP graft; preserve all current nonselected paths."""
import hashlib,re
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
PARENT={"bytes":10248806,"sha256":"bb9456e4961112ca321fed5d5219b247c34116b58f87bdfcf44dac93eab82b9d"}
DONOR={"bytes":10020515,"sha256":"c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393"}
CHANGED=("clone","command_argument","f64ad_backward")
PRIVATE={
 "f64clonechain_link_valid":"f64clonejoin_link_valid",
 "f64clonechain_chain_leaf":"f64clonejoin_chain_leaf",
 "f64clonechain_parent_valid":"f64clonejoin_parent_valid",
 "f64clone_copy_valid":"f64clonejoin_copy_valid",
 "f64clonechain_previous_f64clone_copy_valid":"f64clonejoin_direct_copy_valid",
 "f64clonechain_previous_f64clone_root_backward":"f64clonejoin_direct_root_backward",
 "f64clone_root_backward":"f64clonejoin_root_backward",
 "unifiedinplace_previous_clone":"f64clonejoin_construct",
 "unifiedinplace_previous_f64ad_backward":"f64clonejoin_route_backward",
}
REUSE={
 "f64clone_contract_matches":"f64inplacead_contract_matches",
 "f64clone_gradient_copy":"f64inplacead_gradient_copy",
 "f64clone_leaf_valid":"f64inplacead_leaf_valid",
 "f64clone_previous_clone":"f64mmad2806_previous_clone",
 "f64clone_previous_native_memory_format_clone":"native_memory_format_clone",
 "f64clone_previous_f64ad_node_valid":"f64mmad2806_previous_f64ad_node_valid",
 "f64clone_previous_f64ad_backward":"f64mmad2806_previous_f64ad_backward",
}
CURRENT_ALIASES={"clone":"f64clonejoin_previous_clone",
 "command_argument":"f64clonejoin_previous_argument","f64ad_backward":"f64clonejoin_previous_backward"}
CALLEES=dict(REUSE,**PRIVATE,
 unifiedinplace_canonical_clone=CURRENT_ALIASES["clone"],
 unifiedinplace_canonical_f64ad_backward=CURRENT_ALIASES["f64ad_backward"])
READONLY=("f64clonejoin_link_valid","f64clonejoin_chain_leaf","f64clonejoin_parent_valid",
 "f64clonejoin_copy_valid","f64clonejoin_direct_copy_valid")
PROTECTED=("native_memory_format_clone","native_memory_format_clone_copy","f64ad_node_valid",
 "f64ad_chain_check","f64ad_step","f64ad_seed","f64ad_accumulate","f64inplacead_gradient_copy",
 "tensor_row_release","typedclone2711_previous_tensor_row_release","graph_node_release",
 "dtype_original_graph_node_release","sgd","f64sgd2971_value","matmul",
 "f64savedjoin_canonical_backward","f64savedfix_accumulate","f64savedfix_accumulate_body",
 "f64savedfix_retained_sum","f64savedjoin_previous_canonical_backward","f64savedjoin_seed_layout","f64seedstride_seed")
ARGUMENT=b'''fn command_argument(start_s:mutbuf,start_opcode:u64,start_position:u64,start_handle:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_opcode:u64,start_position:u64,start_handle:u64)
  clone_opcode:u64 = const() {"value":18}
  clone_selected:bool = compare.eq(start_opcode,clone_opcode)
  first_position:u64 = const() {"value":1}
  first_selected:bool = compare.eq(start_position,first_position)
  selected:bool = bool.and(clone_selected,first_selected)
  branch selected lookup(start_s,start_opcode,start_position,start_handle) previous(start_s,start_opcode,start_position,start_handle)
block lookup(lookup_s:mutbuf,lookup_opcode:u64,lookup_position:u64,lookup_handle:u64)
  node:u64 = call(lookup_s,lookup_handle) {"function":"rankn_previous_public_node"}
  zero_value:u64 = const() {"value":0}
  present:bool = compare.ne(node,zero_value)
  branch present dtype(lookup_s,lookup_opcode,lookup_position,lookup_handle,node) zero()
block dtype(dtype_s:mutbuf,dtype_opcode:u64,dtype_position:u64,dtype_handle:u64,dtype_node:u64)
  dtype_value:u64 = call(dtype_s,dtype_node) {"function":"tensor_dtype"}
  four:u64 = const() {"value":4}
  f64:bool = compare.eq(dtype_value,four)
  branch f64 validate(dtype_s,dtype_opcode,dtype_position,dtype_handle,dtype_node) previous(dtype_s,dtype_opcode,dtype_position,dtype_handle)
block validate(validate_s:mutbuf,validate_opcode:u64,validate_position:u64,validate_handle:u64,validate_node:u64)
  valid_value:u64 = call(validate_s,validate_node) {"function":"f64clonejoin_parent_valid"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(valid_value,one)
  branch accepted yes(validate_node) previous(validate_s,validate_opcode,validate_position,validate_handle)
block yes(yes_node:u64)
  ret(yes_node)
block previous(previous_s:mutbuf,previous_opcode:u64,previous_position:u64,previous_handle:u64)
  result:u64 = call(previous_s,previous_opcode,previous_position,previous_handle) {"function":"f64clonejoin_previous_argument"}
  ret(result)
block zero()
  result_zero:u64 = const() {"value":0}
  ret(result_zero)
end
'''
def need(v,message):
 if not v: raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def bodies(raw,count):
 matches=list(FUNCTION.finditer(raw));out={}
 cursor=len(HEADER);need(raw[:cursor]==HEADER,"complete fixed production envelope")
 for m in matches:
  need(m.start()==cursor,"all top-level bytes consumed")
  name=m[1].decode();need(name not in out,"unique full body")
  out[name]=m[0];cursor=m.end()
 need(cursor==len(raw) and len(out)==count,"whole source and complete function population")
 return out
def decl(raw,name):
 return re.sub(rb"^fn \w+\(",b"fn "+name.encode()+b"(",raw,count=1)
def remap(raw,name,mapping):
 raw=decl(raw,name)
 for old,new in mapping.items():
  raw=raw.replace(('"function":"'+old+'"').encode(),('"function":"'+new+'"').encode())
 return raw
def inverse(raw,name,mapping):
 for old,new in reversed(list(mapping.items())):
  raw=raw.replace(('"function":"'+new+'"').encode(),('"function":"'+old+'"').encode())
 return decl(raw,name)
def generate(parent,donor):
 need(pin(parent)==PARENT and pin(donor)==DONOR,"both complete immutable source identities")
 p=bodies(parent,3131);d=bodies(donor,3061)
 need(len(set(CALLEES.values()))==len(CALLEES),"unambiguous inverse callee mapping")
 new_names=set(PRIVATE.values())|set(CURRENT_ALIASES.values())
 need(not new_names.intersection(p),"all private names absent from current parent")
 evidence=[]
 for old,current in REUSE.items():
  candidate=remap(d[old],current,REUSE)
  need(candidate==p[current],"complete current reusable body "+old)
  need(inverse(candidate,old,REUSE)==d[old],"entire reusable body inverse "+old)
  evidence.append({"old":old,"current":current,"old_identity":pin(d[old]),"current_identity":pin(p[current]),"whole_inverse":True})
 additions={}
 for old,new in PRIVATE.items():
  raw=remap(d[old],new,CALLEES)
  need(inverse(raw,old,CALLEES)==d[old],"complete donor private inverse "+old)
  additions[new]=raw
 for old,new in CURRENT_ALIASES.items():
  additions[new]=decl(p[old],new)
  need(decl(additions[new],old)==p[old],"entire current fallback inverse "+old)
 replacements={"clone":remap(d["clone"],"clone",CALLEES),
  "f64ad_backward":remap(d["f64ad_backward"],"f64ad_backward",CALLEES),"command_argument":ARGUMENT}
 for name in ("clone","f64ad_backward"):
  need(inverse(replacements[name],name,CALLEES)==d[name],"entire donor dispatch inverse "+name)
 source=parent
 for name in CHANGED:
  need(source.count(p[name])==1,"one complete public entry "+name)
  source=source.replace(p[name],replacements[name],1)
 suffix=b"".join(additions[k] for k in sorted(additions))
 source+=suffix
 current=bodies(source,3143)
 restored=source[:-len(suffix)]
 for name in reversed(CHANGED):
  need(restored.count(replacements[name])==1,"one complete inverse public entry")
  restored=restored.replace(replacements[name],p[name],1)
 need(restored==parent,"every original3131 byte recovered")
 need(all(current[k]==v for k,v in p.items() if k not in CHANGED),"all3128 other current functions byte-identical")
 need(all(current[k]==p[k] for k in PROTECTED),"all actual SGD Saved matmul public-seed and release bodies protected")
 return source,{"schema":"heptatorch.current-f64-pure-clone-graft.v1","parent":PARENT,"donor":DONOR,
  "source":pin(source),"functions":3143,"changed":list(CHANGED),"added":sorted(additions),
  "complete_current_parent_inverse":True,"complete_current_fallback_aliases":{k:{"alias":v,"current":pin(p[k]),"alias_identity":pin(additions[v])} for k,v in CURRENT_ALIASES.items()},
  "complete_donor_private_inverses":{old:{"current":new,"old":pin(d[old]),"generated":pin(additions[new])} for old,new in PRIVATE.items()},
  "complete_donor_dispatch_inverses":{k:pin(d[k]) for k in ("clone","f64ad_backward")},
  "verified_reuse":evidence,"protected_current_bodies":{k:pin(p[k]) for k in PROTECTED},
  "scope":{"pure_F64_direct_leaf_or_clone_chain_only":True,"existing_le256_and_rank0_4_predicates_retained":True,
   "existing_native_memory_format_clone_unchanged":True,"current_clone_of_matmul_or_elementary_falls_back":True,
   "new_command_selection_only_opcode18_first_argument_F64":True,"all_nonselected_current_bodies_preserved":True,
   "native_executed":False,"Torch_executed":False,"runtime_qualified":False}}
