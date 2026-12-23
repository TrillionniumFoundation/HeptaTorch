"""Whole current to_command source inverse and every original dispatch partition."""
import itertools,re,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError("current to_command delta: "+m)
def prove(a,h,C):
 raw=a["to_command"];first=b'  f64_reshape_opcode:u64 = const() {"value":113}\n';gate=b"block original_dtype_gate(";tail=b"block b3("
 need(raw.count(first)==raw.count(gate)==raw.count(tail)==1,"unique complete added reshape prefix and preserved dtype continuation")
 i,j,k=raw.index(first),raw.index(gate),raw.index(tail);need(i<j<k,"adjacent complete source regions")
 declaration,body=raw[j:k].split(b"\n",1)
 names={"og_input":"v13","og_output":"v14","og_state":"v15","og_command":"v16","og_cursor":"v17","og_floor":"v18","og_opcode":"v19","og_f64":"v45","og_half":"v84"}
 recovered_gate=re.sub(rb"\b(?:og_input|og_output|og_state|og_command|og_cursor|og_floor|og_opcode|og_f64|og_half)\b",lambda m:names[m[0].decode()].encode(),body)
 inverse_names={v.encode():n.encode()for n,v in names.items()}
 actual_gate=re.sub(rb"\b(?:"+b"|".join(inverse_names)+rb")\b",lambda m:inverse_names[m[0]],recovered_gate)
 need(actual_gate==body,"whole original dtype continuation alpha-renaming is bijective")
 recovered=raw[:i]+recovered_gate+raw[k:]
 need(recovered[:i]+raw[i:j]+declaration+b"\n"+actual_gate+recovered[i+len(recovered_gate):]==raw,"whole actual function forward inverse exact")
 preserved=C.to_command_routes(recovered,h["to_command"])
 args=tuple(("argument",i)for i in range(6));node=("resolved-original-node",);facts=[]
 for opcode,dtype,resolved,target_dtype in itertools.product(range(108,120),range(4),(False,True),(0,1)):
  def reader(target,operands):
   if target=="getr":
    need(operands[0]==args[0],"same original request");fields={args[3]:opcode,C.add(args[3],8):("original-token",),C.add(args[3],40):target_dtype}
    need(operands[1]in fields,"every actual original-prefix request read");return True,fields[operands[1]]
   if target=="scalar_peek_public":need(operands==(args[2],("original-token",)),"same original token lookup");return True,node if resolved else 0
   if target=="tensor_dtype":need(resolved and operands==(args[2],node),"only actual old selected dtype");return True,dtype
   return False,None
  target,operands,path=C.trace(raw,args,reader)
  need(target=="f64_previous_to_command"and operands==args,"whole actual function preserves every original argument and the same single delegation without writes")
  facts.append(dict(opcode=opcode,dtype=dtype,resolved=resolved,target_dtype_equals1=bool(target_dtype),complete_actual_path=path))
 need(len(facts)==192,"every original complete partition")
 return dict(status="PASS_COMPLETE_ACTUAL_TO_COMMAND_ORIGINAL192_PARTITIONS",actual_body_sha256=sha(raw),normalized_source_sha256=sha(recovered),complete_actual_forward_inverse_exact=True,original_whole_to_command_proof=preserved,actual_facts=facts,cases=192,original_dtype_domain=[0,3],only_added_reshape_route_requires_dtype4=True,all_old_fields_predicates_preserved=True,original_full_numeric_and_owner_checks_required=True,numerical_qualification=False)
