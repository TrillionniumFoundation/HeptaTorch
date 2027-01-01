#!/usr/bin/env python3
"""Exact three-body Adam F64 rank0..4 state extension; existing F32 rank0..64 is retained."""
import hashlib,json
TARGETS=("adam_public_state_command_r46_v1","adam_public_state_bind_r46_v1","adam_public_state_tensor_r46_v1")
CALLEES=()
EXPECTED=json.loads(r'''{"adam_public_state_command_r46_v1":[8936,"235f921a081c193ebb780cdd600e0173e541e5b299a33f99cbc3a97ef266c744"],"adam_public_state_bind_r46_v1":[13537,"b7be6f368178f13ac6a483d18c20b05f7580bc7b65b0c09e2fa4c216d25a7d71"],"adam_public_state_tensor_r46_v1":[8254,"7971cfb4f653656ce1f5ee91c87a41232783fcc6482c7d84619a09429e79f5fe"]}''')
EDITS=json.loads(r'''{"adam_public_state_command_r46_v1":[["  adam_new_v57:bool = bool.and(adam_new_v53,adam_new_v56)\n","  adam_f64_code:u64 = const() {\"value\":4}\n  adam_f64_dtype:bool = compare.eq(adam_new_v54,adam_f64_code)\n  adam_f64_inline:bool = compare.le(adam_new_v51,adam_f64_code)\n  adam_f64_admit:bool = bool.and(adam_f64_dtype,adam_f64_inline)\n  adam_f64_allowed:bool = bool.or(adam_new_v56,adam_f64_admit)\n  adam_new_v57:bool = bool.and(adam_new_v53,adam_f64_allowed)\n"]],"adam_public_state_bind_r46_v1":[["  adam_new_v31:bool = compare.eq(adam_new_v30,adam_new_v13)\n","  adam_f64_original:bool = compare.eq(adam_new_v30,adam_new_v13)\n  adam_f64_code:u64 = const() {\"value\":4}\n  adam_f64_dtype:bool = compare.eq(adam_new_v30,adam_f64_code)\n  adam_f64_inline:bool = compare.le(adam_new_v27,adam_f64_code)\n  adam_f64_admit:bool = bool.and(adam_f64_dtype,adam_f64_inline)\n  adam_new_v31:bool = bool.or(adam_f64_original,adam_f64_admit)\n"]],"adam_public_state_tensor_r46_v1":[["  branch adam_new_v24 shape(meta_s,meta_n,meta_p,meta_k,adam_new_v6,adam_new_v11) invalid(meta_s)\n","  branch adam_new_v24 shape(meta_s,meta_n,meta_p,meta_k,adam_new_v6,adam_new_v11) wide_meta(meta_s,meta_n,meta_p,meta_k,adam_new_v6,adam_new_v11,adam_new_v15,adam_new_v17,adam_new_v18)\n"],["block shape(shape_s:mutbuf,shape_n:u64,shape_p:u64,shape_k:u64,shape_ptr:u64,shape_r:u64)\n","block wide_meta(wide_s:mutbuf,wide_n:u64,wide_p:u64,wide_k:u64,wide_ptr:u64,wide_r:u64,wide_dtype:u64,wide_private:bool,wide_plain:bool)\n  adam_f64_code:u64 = const() {\"value\":4}\n  adam_f64_dtype:bool = compare.eq(wide_dtype,adam_f64_code)\n  adam_f64_inline:bool = compare.le(wide_r,adam_f64_code)\n  adam_f64_zero:u64 = const() {\"value\":0}\n  adam_f64_moment:bool = compare.ne(wide_k,adam_f64_zero)\n  adam_f64_identity:bool = bool.and(wide_private,wide_plain)\n  adam_f64_type_rank:bool = bool.and(adam_f64_dtype,adam_f64_inline)\n  adam_f64_state:bool = bool.and(adam_f64_type_rank,adam_f64_moment)\n  adam_f64_accept:bool = bool.and(adam_f64_identity,adam_f64_state)\n  branch adam_f64_accept shape(wide_s,wide_n,wide_p,wide_k,wide_ptr,wide_r) invalid(wide_s)\nblock shape(shape_s:mutbuf,shape_n:u64,shape_p:u64,shape_k:u64,shape_ptr:u64,shape_r:u64)\n"],["  branch adam_new_v26 scalar(shape_s,shape_n,shape_ptr,shape_r) moment_rank(shape_s,shape_n,shape_p,shape_ptr,shape_r)\n","  branch adam_new_v26 scalar(shape_s,shape_n,shape_ptr,shape_r) moment_type(shape_s,shape_n,shape_p,shape_ptr,shape_r)\n"],["block moment_rank(moment_rank_s:mutbuf,moment_rank_n:u64,moment_rank_p:u64,moment_rank_ptr:u64,moment_rank_r:u64)\n","block moment_type(moment_type_s:mutbuf,moment_type_n:u64,moment_type_p:u64,moment_type_ptr:u64,moment_type_r:u64)\n  adam_f64_state_dtype:u64 = call(moment_type_s,moment_type_n) {\"function\":\"tensor_dtype\"}\n  adam_f64_parameter_dtype:u64 = call(moment_type_s,moment_type_p) {\"function\":\"tensor_dtype\"}\n  adam_f64_match:bool = compare.eq(adam_f64_state_dtype,adam_f64_parameter_dtype)\n  branch adam_f64_match moment_rank(moment_type_s,moment_type_n,moment_type_p,moment_type_ptr,moment_type_r) invalid(moment_type_s)\nblock moment_rank(moment_rank_s:mutbuf,moment_rank_n:u64,moment_rank_p:u64,moment_rank_ptr:u64,moment_rank_r:u64)\n"]]}''')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def derive(old):
 if set(old)!=set(TARGETS):raise ValueError("exact three original bodies")
 new={};relations=[]
 for n in TARGETS:
  b=old[n]
  if (len(b),hashlib.sha256(b).hexdigest())!=tuple(EXPECTED[n]):raise ValueError("fixed complete original body "+n)
  text=b.decode();after=text
  for before,replacement in EDITS[n]:
   if after.count(before)!=1:raise ValueError("unique exact original hunk")
   after=after.replace(before,replacement,1)
  reverse=after
  for before,replacement in reversed(EDITS[n]):
   if reverse.count(replacement)!=1:raise ValueError("unique exact inverse hunk")
   reverse=reverse.replace(replacement,before,1)
  if reverse!=text or after.split("\n",1)[0]!=text.split("\n",1)[0]:raise ValueError("whole body inverse and ABI")
  new[n]=after.encode();relations.append(dict(name=n,before=pin(b),after=pin(new[n]),before_body=text,after_body=after,edits=[dict(before=u,after=v,count=1)for u,v in EDITS[n]],complete_forward_inverse=True))
 return new,relations
