#!/usr/bin/env python3
"""Emit the admitted-injective leaf's physical-storage count division."""
KERNEL = r'''fn leafdiv2934_span(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  pointer:u64 = call(s,node) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  count_field:u64 = const() {"value":8}
  count_address:u64 = int.add.wrap(pointer,count_field)
  count:u64 = call(s,count_address) {"function":"getw"}
  available:u64 = call(s,node) {"function":"leaflayout2849_available"}
  zero:u64 = const() {"value":0}
  positive:bool = compare.gt(count,zero)
  storage:bool = compare.gt(available,zero)
  valid:bool = bool.and(positive,storage)
  branch valid geometry(s,node,rank,count,available) absent()
block geometry(ge_s:mutbuf,ge_node:u64,ge_rank:u64,ge_count:u64,ge_available:u64)
  one:u64 = const() {"value":1}
  last:u64 = int.sub.wrap(ge_count,one)
  shape:u64 = call(ge_s,ge_node) {"function":"rankn_shape_base"}
  strides:u64 = call(ge_s,ge_node) {"function":"rankn_stride_base"}
  encoded_span:u64 = call(ge_s,ge_rank,shape,strides,last,ge_available) {"function":"rankn_checked_linear_offset"}
  ret(encoded_span)
block absent()
  failure:u64 = const() {"value":0}
  ret(failure)
end
fn leafdiv2934_normalize(s:mutbuf,view:u64,base:u64,output:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,view:u64,base:u64,output:u64)
  sufficient:u64 = call(s,base) {"function":"leaflayout2849_nonoverlap"}
  one:u64 = const() {"value":1}
  no_count_division:bool = compare.eq(sufficient,one)
  branch no_count_division done() spans(s,view,base,output)
block spans(sp_s:mutbuf,sp_view:u64,sp_base:u64,sp_output:u64)
  base_span:u64 = call(sp_s,sp_base) {"function":"leafdiv2934_span"}
  view_span:u64 = call(sp_s,sp_view) {"function":"leafdiv2934_span"}
  base_available:u64 = call(sp_s,sp_base) {"function":"leaflayout2849_available"}
  base_pointer:u64 = call(sp_s,sp_base) {"function":"dptr"}
  view_pointer:u64 = call(sp_s,sp_view) {"function":"dptr"}
  offset_field:u64 = const() {"value":232}
  base_offset_address:u64 = int.add.wrap(base_pointer,offset_field)
  view_offset_address:u64 = int.add.wrap(view_pointer,offset_field)
  base_offset:u64 = call(sp_s,base_offset_address) {"function":"getw"}
  view_offset:u64 = call(sp_s,view_offset_address) {"function":"getw"}
  width:u64 = const() {"value":2}
  base_remainder:u64 = int.rem.checked(base_offset,width)
  view_remainder:u64 = int.rem.checked(view_offset,width)
  zero_sp:u64 = const() {"value":0}
  base_aligned:bool = compare.eq(base_remainder,zero_sp)
  view_aligned:bool = compare.eq(view_remainder,zero_sp)
  base_nonempty:bool = compare.gt(base_span,zero_sp)
  view_nonempty:bool = compare.gt(view_span,zero_sp)
  ordered_offsets:bool = compare.ge(view_offset,base_offset)
  base_bounded:bool = compare.le(base_span,base_available)
  aligned:bool = bool.and(base_aligned,view_aligned)
  both_nonempty:bool = bool.and(base_nonempty,view_nonempty)
  valid_offsets:bool = bool.and(ordered_offsets,aligned)
  valid_spans:bool = bool.and(both_nonempty,base_bounded)
  valid_sp:bool = bool.and(valid_offsets,valid_spans)
  branch valid_sp offset(sp_s,sp_base,sp_output,base_span,view_span,base_available,base_offset,view_offset) invalid()
block offset(of_s:mutbuf,of_base:u64,of_output:u64,of_base_span:u64,of_view_span:u64,of_available:u64,of_base_offset:u64,of_view_offset:u64)
  bytes_delta:u64 = int.sub.wrap(of_view_offset,of_base_offset)
  width_of:u64 = const() {"value":2}
  delta:u64 = int.div.checked(bytes_delta,width_of)
  delta_valid:bool = compare.lt(delta,of_available)
  branch delta_valid room(of_s,of_base,of_output,of_base_span,of_view_span,of_available,delta) invalid()
block room(ro_s:mutbuf,ro_base:u64,ro_output:u64,ro_base_span:u64,ro_view_span:u64,ro_available:u64,ro_delta:u64)
  view_room:u64 = int.sub.wrap(ro_available,ro_delta)
  fits:bool = compare.le(ro_view_span,view_room)
  branch fits extent(ro_s,ro_base,ro_output,ro_base_span,ro_view_span,ro_available,ro_delta) invalid()
block extent(ex_s:mutbuf,ex_base:u64,ex_output:u64,ex_base_span:u64,ex_view_span:u64,ex_available:u64,ex_delta:u64)
  view_end:u64 = int.add.wrap(ex_delta,ex_view_span)
  base_larger:bool = compare.ge(ex_base_span,view_end)
  physical_extent:u64 = select(base_larger,ex_base_span,view_end)
  lanes:u64 = const() {"value":32}
  groups:u64 = int.div.checked(physical_extent,lanes)
  vector_extent:u64 = int.mul.wrap(groups,lanes)
  same_shape:u64 = call(ex_s,ex_base,ex_output) {"function":"typed_autograd217_shape_equal"}
  one_ex:u64 = const() {"value":1}
  same:bool = compare.eq(same_shape,one_ex)
  branch same geometry(ex_s,ex_base,ex_output,ex_available,vector_extent) invalid()
block geometry(ge_s:mutbuf,ge_base:u64,ge_output:u64,ge_available:u64,ge_vector_extent:u64)
  output_available:u64 = call(ge_s,ge_output) {"function":"rankn_half_compare_available"}
  dtype:u64 = call(ge_s,ge_base) {"function":"tensor_dtype"}
  base_pointer_ge:u64 = call(ge_s,ge_base) {"function":"dptr"}
  count_field_ge:u64 = const() {"value":8}
  count_at_ge:u64 = int.add.wrap(base_pointer_ge,count_field_ge)
  count_ge:u64 = call(ge_s,count_at_ge) {"function":"getw"}
  half:u64 = const() {"value":5}
  bf16:u64 = const() {"value":6}
  is_half:bool = compare.eq(dtype,half)
  is_bf16:bool = compare.eq(dtype,bf16)
  typed:bool = bool.or(is_half,is_bf16)
  zero_ge:u64 = const() {"value":0}
  output_live:bool = compare.gt(output_available,zero_ge)
  count_live:bool = compare.gt(count_ge,zero_ge)
  limit:u64 = const() {"value":262144}
  count_bounded:bool = compare.le(count_ge,limit)
  state_ge:u64 = call(ge_s,zero_ge) {"function":"getw"}
  healthy_ge:bool = compare.eq(state_ge,zero_ge)
  domain_ge:bool = bool.and(typed,count_bounded)
  storage_ge:bool = bool.and(output_live,count_live)
  admitted_ge:bool = bool.and(domain_ge,storage_ge)
  ready_ge:bool = bool.and(admitted_ge,healthy_ge)
  branch ready_ge loop(ge_s,ge_base,ge_output,ge_available,output_available,count_ge,dtype,ge_vector_extent,zero_ge) invalid()
block loop(lo_s:mutbuf,lo_base:u64,lo_output:u64,lo_base_available:u64,lo_output_available:u64,lo_count:u64,lo_dtype:u64,lo_vector_extent:u64,lo_index:u64)
  more:bool = compare.lt(lo_index,lo_count)
  branch more element(lo_s,lo_base,lo_output,lo_base_available,lo_output_available,lo_count,lo_dtype,lo_vector_extent,lo_index) done()
block element(el_s:mutbuf,el_base:u64,el_output:u64,el_base_available:u64,el_output_available:u64,el_count:u64,el_dtype:u64,el_vector_extent:u64,el_index:u64)
  pointer_el:u64 = call(el_s,el_base) {"function":"dptr"}
  rank_el:u64 = call(el_s,pointer_el) {"function":"getw"}
  shape_el:u64 = call(el_s,el_base) {"function":"rankn_shape_base"}
  strides_el:u64 = call(el_s,el_base) {"function":"rankn_stride_base"}
  physical_encoded:u64 = call(el_s,rank_el,shape_el,strides_el,el_index,el_base_available) {"function":"rankn_checked_linear_offset"}
  zero_el:u64 = const() {"value":0}
  address_valid:bool = compare.gt(physical_encoded,zero_el)
  branch address_valid divide(el_s,el_base,el_output,el_base_available,el_output_available,el_count,el_dtype,el_vector_extent,el_index,physical_encoded) invalid()
block divide(di_s:mutbuf,di_base:u64,di_output:u64,di_base_available:u64,di_output_available:u64,di_count:u64,di_dtype:u64,di_vector_extent:u64,di_index:u64,di_physical_encoded:u64)
  one_di:u64 = const() {"value":1}
  physical_index:u64 = int.sub.wrap(di_physical_encoded,one_di)
  vector:bool = compare.lt(physical_index,di_vector_extent)
  vector_nan:u64 = const() {"value":65535}
  scalar_nan:u64 = const() {"value":32704}
  nan_word:u64 = select(vector,vector_nan,scalar_nan)
  half_di:u64 = const() {"value":5}
  half_type:bool = compare.eq(di_dtype,half_di)
  half_one:u64 = const() {"value":15360}
  bf16_one:u64 = const() {"value":16256}
  typed_one:u64 = select(half_type,half_one,bf16_one)
  word:u64 = call(di_s,di_output,di_output,di_index,di_output_available) {"function":"rankn_half_arithmetic_load"}
  divide_action:u64 = const() {"value":4}
  priority:u64 = const() {"value":0}
  value:u64 = call(divide_action,word,typed_one,di_dtype,nan_word,priority) {"function":"rankn_half_arithmetic_value"}
  zero_di:u64 = const() {"value":0}
  state_di:u64 = call(di_s,zero_di) {"function":"getw"}
  healthy_di:bool = compare.eq(state_di,zero_di)
  branch healthy_di store(di_s,di_base,di_output,di_base_available,di_output_available,di_count,di_dtype,di_vector_extent,di_index,value) invalid()
block store(st_s:mutbuf,st_base:u64,st_output:u64,st_base_available:u64,st_output_available:u64,st_count:u64,st_dtype:u64,st_vector_extent:u64,st_index:u64,st_value:u64)
  stored:u64 = call(st_s,st_output,st_index,st_value) {"function":"rankn_half_unary_store"}
  one_st:u64 = const() {"value":1}
  written:bool = compare.eq(stored,one_st)
  zero_st:u64 = const() {"value":0}
  state_st:u64 = call(st_s,zero_st) {"function":"getw"}
  healthy_st:bool = compare.eq(state_st,zero_st)
  next_index:u64 = int.add.wrap(st_index,one_st)
  complete_st:bool = bool.and(written,healthy_st)
  branch complete_st loop(st_s,st_base,st_output,st_base_available,st_output_available,st_count,st_dtype,st_vector_extent,next_index) invalid()
block done()
  success:u64 = const() {"value":1}
  ret(success)
block invalid()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
fn leaflayout2849_scatter(s:mutbuf,view:u64,base:u64,seed:u64,output:u64,plan:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,view:u64,base:u64,seed:u64,output:u64,plan:u64)
  original_result:u64 = call(s,view,base,seed,output,plan) {"function":"leafdiv2934_previous_scatter"}
  one:u64 = const() {"value":1}
  complete:bool = compare.eq(original_result,one)
  branch complete normalize(s,view,base,output) previous(original_result)
block normalize(no_s:mutbuf,no_view:u64,no_base:u64,no_output:u64)
  result:u64 = call(no_s,no_view,no_base,no_output) {"function":"leafdiv2934_normalize"}
  ret(result)
block previous(pr_result:u64)
  ret(pr_result)
end
'''
def emit():
    return KERNEL.encode('ascii')
if __name__=='__main__':
    import argparse,pathlib
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    with a.output.open('xb')as f:f.write(emit())
