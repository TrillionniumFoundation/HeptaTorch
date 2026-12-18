#!/usr/bin/env python3
"""Emit the two fixed typed public-state bodies; original bodies remain aliases."""
KERNEL = b'''fn u1542_rankn_adview_public_state_valid(start_state:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_state:mutbuf,start_node:u64)
  previous:u64 = call(start_state,start_node) {"function":"typedviewrefs2937_previous_public_state_valid"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(previous,one)
  branch accepted done(previous) typed(start_state,start_node)
block typed(typed_state:mutbuf,typed_node:u64)
  added:u64 = call(typed_state,typed_node) {"function":"typedviewrefs2937_public_state"}
  ret(added)
block done(done_value:u64)
  ret(done_value)
end

fn typedviewrefs2937_public_state(start_state:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_state:mutbuf,start_node:u64)
  family_field:u64 = const() {"value":4088}
  family:u64 = call(start_state,family_field) {"function":"getw"}
  zero:u64 = const() {"value":0}
  ordinary:bool = compare.eq(family,zero)
  errno:u64 = call(start_state,zero) {"function":"getw"}
  no_error:bool = compare.eq(errno,zero)
  allowed:bool = bool.and(ordinary,no_error)
  branch allowed descriptor(start_state,start_node) no()
block descriptor(desc_state:mutbuf,desc_node:u64)
  valid:u64 = call(desc_state,desc_node) {"function":"u1542_rankn_adview_descriptor_valid"}
  desc_one:u64 = const() {"value":1}
  desc_ok:bool = compare.eq(valid,desc_one)
  branch desc_ok dtype(desc_state,desc_node) no()
block dtype(dtype_state:mutbuf,dtype_node:u64)
  dtype_p:u64 = call(dtype_state,dtype_node) {"function":"dptr"}
  dtype_field:u64 = const() {"value":576}
  dtype_at:u64 = int.add.wrap(dtype_p,dtype_field)
  dtype_value:u64 = call(dtype_state,dtype_at) {"function":"getw"}
  half:u64 = const() {"value":5}
  bf16:u64 = const() {"value":6}
  is_half:bool = compare.eq(dtype_value,half)
  is_bf16:bool = compare.eq(dtype_value,bf16)
  typed_dtype:bool = bool.or(is_half,is_bf16)
  branch typed_dtype operation(dtype_state,dtype_node,dtype_p) no()
block operation(op_state:mutbuf,op_node:u64,op_p:u64)
  op_field:u64 = const() {"value":40}
  op_at:u64 = int.add.wrap(op_p,op_field)
  op:u64 = call(op_state,op_at) {"function":"getw"}
  op_zero:u64 = const() {"value":0}
  is_leaf:bool = compare.eq(op,op_zero)
  branch is_leaf leaf(op_state,op_node) maybe_view(op_state,op_node,op)
block leaf(leaf_state:mutbuf,leaf_node:u64)
  leaf_valid:u64 = call(leaf_state,leaf_node) {"function":"typedclone2711_leaf_valid"}
  leaf_one:u64 = const() {"value":1}
  leaf_ok:bool = compare.eq(leaf_valid,leaf_one)
  branch leaf_ok flags(leaf_state,leaf_node,leaf_node) no()
block maybe_view(maybe_state:mutbuf,maybe_node:u64,maybe_operation:u64)
  view_operation:u64 = const() {"value":44}
  is_view:bool = compare.eq(maybe_operation,view_operation)
  branch is_view view(maybe_state,maybe_node) no()
block view(view_state:mutbuf,view_node:u64)
  view_valid:u64 = call(view_state,view_node) {"function":"typedview2765_view_valid"}
  view_one:u64 = const() {"value":1}
  view_ok:bool = compare.eq(view_valid,view_one)
  branch view_ok base(view_state,view_node) no()
block base(base_state:mutbuf,base_node:u64)
  base_p:u64 = call(base_state,base_node) {"function":"dptr"}
  base_field:u64 = const() {"value":640}
  base_at:u64 = int.add.wrap(base_p,base_field)
  base_node_id:u64 = call(base_state,base_at) {"function":"getw"}
  jump flags(base_state,base_node,base_node_id)
block flags(flag_state:mutbuf,flag_node:u64,flag_base:u64)
  flag_p:u64 = call(flag_state,flag_node) {"function":"dptr"}
  flag_bp:u64 = call(flag_state,flag_base) {"function":"dptr"}
  active_a:u64 = const() {"value":424}
  active_b:u64 = const() {"value":432}
  node_a_at:u64 = int.add.wrap(flag_p,active_a)
  node_b_at:u64 = int.add.wrap(flag_p,active_b)
  base_a_at:u64 = int.add.wrap(flag_bp,active_a)
  base_b_at:u64 = int.add.wrap(flag_bp,active_b)
  node_a:u64 = call(flag_state,node_a_at) {"function":"getw"}
  node_b:u64 = call(flag_state,node_b_at) {"function":"getw"}
  base_a:u64 = call(flag_state,base_a_at) {"function":"getw"}
  base_b:u64 = call(flag_state,base_b_at) {"function":"getw"}
  node_flags:u64 = bit.or(node_a,node_b)
  base_flags:u64 = bit.or(base_a,base_b)
  all_flags:u64 = bit.or(node_flags,base_flags)
  flag_zero:u64 = const() {"value":0}
  flags_clear:bool = compare.eq(all_flags,flag_zero)
  flag_one:u64 = const() {"value":1}
  result:u64 = select(flags_clear,flag_one,flag_zero)
  ret(result)
block no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''

def emit():
    return KERNEL

if __name__ == "__main__":
    import sys
    sys.stdout.buffer.write(emit())
