"""Emit native mixed-dtype cat/stack; retain complete same-dtype plumbing."""

PREFIX = "rankn_join_promoted_"
DERIVED = ("base", "tensor", "fill", "append", "piece", "copy")
ADDED = (PREFIX + "original_tensor", PREFIX + "pair_dtype", PREFIX + "dtype",
         PREFIX + "value", PREFIX + "scalar_copy", PREFIX + "slice_contiguous",
         *(PREFIX + name for name in DERIVED))


def once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("exactly one declared native specialization site: " + repr(old))
    return raw.replace(old, new, 1)


WRAPPER = b'''fn rankn_join_tensor(r:readbuf,s:mutbuf,list:u64,count:u64,dim:u64,action:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,s:mutbuf,list:u64,count:u64,dim:u64,action:u64)
  base:u64 = call(r,s,list,count,action) {"function":"rankn_join_promoted_base"}
  zero:u64 = const() {"value":0}
  admitted:bool = compare.ne(base,zero)
  branch admitted dtype(r,s,list,count,dim,action) failed()
block dtype(dt_r:readbuf,dt_s:mutbuf,dt_list:u64,dt_count:u64,dt_dim:u64,dt_action:u64)
  tag:u64 = call(dt_r,dt_s,dt_list,dt_count) {"function":"rankn_join_promoted_dtype"}
  mixed_bit:u64 = const() {"value":256}
  mixed:bool = compare.ge(tag,mixed_bit)
  branch mixed promoted(dt_r,dt_s,dt_list,dt_count,dt_dim,dt_action) original(dt_r,dt_s,dt_list,dt_count,dt_dim,dt_action)
block original(or_r:readbuf,or_s:mutbuf,or_list:u64,or_count:u64,or_dim:u64,or_action:u64)
  old_result:u64 = call(or_r,or_s,or_list,or_count,or_dim,or_action) {"function":"rankn_join_promoted_original_tensor"}
  ret(old_result)
block promoted(pr_r:readbuf,pr_s:mutbuf,pr_list:u64,pr_count:u64,pr_dim:u64,pr_action:u64)
  new_result:u64 = call(pr_r,pr_s,pr_list,pr_count,pr_dim,pr_action) {"function":"rankn_join_promoted_tensor"}
  ret(new_result)
block failed()
  failure:u64 = const() {"value":0}
  ret(failure)
end
'''

PAIR = b'''fn rankn_join_promoted_pair_dtype(left:u64,right:u64) -> (u64) effects(read,write,trap) entry(start)
block start(left:u64,right:u64)
  same:bool = compare.eq(left,right)
  branch same selected(left) wide(left,right)
block wide(wi_left:u64,wi_right:u64)
  double:u64 = const() {"value":4}
  left_double:bool = compare.eq(wi_left,double)
  right_double:bool = compare.eq(wi_right,double)
  has_double:bool = bool.or(left_double,right_double)
  branch has_double selected(double) float(wi_left,wi_right)
block float(fl_left:u64,fl_right:u64)
  single:u64 = const() {"value":0}
  left_single:bool = compare.eq(fl_left,single)
  right_single:bool = compare.eq(fl_right,single)
  has_single:bool = bool.or(left_single,right_single)
  branch has_single selected(single) left_bool(fl_left,fl_right)
block left_bool(lb_left:u64,lb_right:u64)
  boolean:u64 = const() {"value":1}
  is_left_bool:bool = compare.eq(lb_left,boolean)
  branch is_left_bool selected(lb_right) right_bool(lb_left,lb_right)
block right_bool(rb_left:u64,rb_right:u64)
  rb_boolean:u64 = const() {"value":1}
  is_right_bool:bool = compare.eq(rb_right,rb_boolean)
  branch is_right_bool selected(rb_left) left_integer(rb_left,rb_right)
block left_integer(li_left:u64,li_right:u64)
  integer:u64 = const() {"value":2}
  is_left_integer:bool = compare.eq(li_left,integer)
  branch is_left_integer selected(li_right) right_integer(li_left,li_right)
block right_integer(ri_left:u64,ri_right:u64)
  ri_integer:u64 = const() {"value":2}
  is_right_integer:bool = compare.eq(ri_right,ri_integer)
  branch is_right_integer selected(ri_left) mixed_half()
block mixed_half()
  promoted_single:u64 = const() {"value":0}
  ret(promoted_single)
block selected(se_dtype:u64)
  ret(se_dtype)
end
'''

DTYPE = b'''fn rankn_join_promoted_dtype(r:readbuf,s:mutbuf,list:u64,count:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,s:mutbuf,list:u64,count:u64)
  zero:u64 = const() {"value":0}
  first:u64 = call(r,s,list,zero) {"function":"rankn_join_get"}
  first_dtype:u64 = call(s,first) {"function":"tensor_dtype"}
  one:u64 = const() {"value":1}
  jump loop(r,s,list,count,one,first_dtype,first_dtype,zero)
block loop(lo_r:readbuf,lo_s:mutbuf,lo_list:u64,lo_count:u64,lo_index:u64,lo_first:u64,lo_dtype:u64,lo_mixed:u64)
  more:bool = compare.lt(lo_index,lo_count)
  branch more item(lo_r,lo_s,lo_list,lo_count,lo_index,lo_first,lo_dtype,lo_mixed) done(lo_dtype,lo_mixed)
block item(it_r:readbuf,it_s:mutbuf,it_list:u64,it_count:u64,it_index:u64,it_first:u64,it_dtype:u64,it_mixed:u64)
  node:u64 = call(it_r,it_s,it_list,it_index) {"function":"rankn_join_get"}
  dtype:u64 = call(it_s,node) {"function":"tensor_dtype"}
  promoted:u64 = call(it_dtype,dtype) {"function":"rankn_join_promoted_pair_dtype"}
  differs:bool = compare.ne(dtype,it_first)
  mixed_flag:u64 = const() {"value":256}
  mixed:u64 = select(differs,mixed_flag,it_mixed)
  it_one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(it_index,it_one)
  jump loop(it_r,it_s,it_list,it_count,next,it_first,promoted,mixed)
block done(do_dtype:u64,do_mixed:u64)
  do_one:u64 = const() {"value":1}
  encoded:u64 = int.add.wrap(do_dtype,do_one)
  result:u64 = bit.or(encoded,do_mixed)
  ret(result)
end
'''

VALUE = b'''fn rankn_join_promoted_value(word:u64,source_dtype:u64,target_dtype:u64,contiguous:u64,index:u64,count:u64) -> (u64) effects(read,write,trap) entry(start)
block start(word:u64,source_dtype:u64,target_dtype:u64,contiguous:u64,index:u64,count:u64)
  same:bool = compare.eq(source_dtype,target_dtype)
  branch same unchanged(word) target(word,source_dtype,target_dtype,contiguous,index,count)
block target(ta_word:u64,ta_source:u64,ta_target:u64,ta_contiguous:u64,ta_index:u64,ta_count:u64)
  integer:u64 = const() {"value":2}
  to_integer:bool = compare.eq(ta_target,integer)
  branch to_integer boolean_integer(ta_word) floating(ta_word,ta_source,ta_target,ta_contiguous,ta_index,ta_count)
block boolean_integer(bi_word:u64)
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  truth:bool = compare.ne(bi_word,zero)
  canonical:u64 = select(truth,one,zero)
  ret(canonical)
block floating(fl_word:u64,fl_source:u64,fl_target:u64,fl_contiguous:u64,fl_index:u64,fl_count:u64)
  unused_nan:u64 = const() {"value":32704}
  cast:u64 = call(fl_word,fl_source,fl_target,unused_nan) {"function":"half_mul_cast"}
  half:u64 = const() {"value":5}
  fl_zero:u64 = const() {"value":0}
  from_half:bool = compare.eq(fl_source,half)
  to_single:bool = compare.eq(fl_target,fl_zero)
  half_to_single:bool = bool.and(from_half,to_single)
  is_contiguous:bool = compare.ne(fl_contiguous,fl_zero)
  special:bool = bool.and(half_to_single,is_contiguous)
  branch special tail(cast,fl_index,fl_count) unchanged(cast)
block tail(ta_value:u64,ta_position:u64,ta_elements:u64)
  eight:u64 = const() {"value":8}
  groups:u64 = int.div.checked(ta_elements,eight)
  prefix:u64 = int.mul.wrap(groups,eight)
  scalar:bool = compare.ge(ta_position,prefix)
  magnitude_mask:u64 = const() {"value":2147483647}
  magnitude:u64 = bit.and(ta_value,magnitude_mask)
  infinity:u64 = const() {"value":2139095040}
  is_nan:bool = compare.gt(magnitude,infinity)
  scalar_nan:bool = bool.and(scalar,is_nan)
  result:u64 = select(scalar_nan,magnitude_mask,ta_value)
  ret(result)
block unchanged(un_word:u64)
  ret(un_word)
end
'''

SLICE_CONTIGUOUS = b'''fn rankn_join_promoted_slice_contiguous(s:mutbuf,source:u64,output:u64,axis:u64,action:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,source:u64,output:u64,axis:u64,action:u64)
  p:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,p) {"function":"getw"}
  one:u64 = const() {"value":1}
  jump loop(s,source,output,axis,action,rank,one)
block loop(lo_s:mutbuf,lo_source:u64,lo_output:u64,lo_axis:u64,lo_action:u64,lo_end:u64,lo_expected:u64)
  zero:u64 = const() {"value":0}
  more:bool = compare.ne(lo_end,zero)
  branch more dimension(lo_s,lo_source,lo_output,lo_axis,lo_action,lo_end,lo_expected) done()
block dimension(di_s:mutbuf,di_source:u64,di_output:u64,di_axis:u64,di_action:u64,di_end:u64,di_expected:u64)
  di_one:u64 = const() {"value":1}
  dim:u64 = int.sub.wrap(di_end,di_one)
  size:u64 = call(di_s,di_source,dim) {"function":"rankn_i64_dim_extent"}
  two:u64 = const() {"value":2}
  stack:bool = compare.eq(di_action,two)
  follows_axis:bool = compare.ge(dim,di_axis)
  shifted:bool = bool.and(stack,follows_axis)
  shifted_dim:u64 = int.add.wrap(dim,di_one)
  output_dim:u64 = select(shifted,shifted_dim,dim)
  strides:u64 = call(di_s,di_output) {"function":"rankn_stride_base"}
  eight:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(output_dim,eight)
  at:u64 = int.add.wrap(strides,delta)
  stride:u64 = call(di_s,at) {"function":"getw"}
  singleton:bool = compare.le(size,di_one)
  correct:bool = compare.eq(stride,di_expected)
  accepted:bool = bool.or(singleton,correct)
  extent:u64 = select(singleton,di_one,size)
  expected:u64 = int.mul.wrap(di_expected,extent)
  branch accepted loop(di_s,di_source,di_output,di_axis,di_action,dim,expected) strided()
block done()
  yes:u64 = const() {"value":1}
  ret(yes)
block strided()
  no:u64 = const() {"value":0}
  ret(no)
end
'''

SCALAR_COPY = b'''fn rankn_join_promoted_scalar_copy(s:mutbuf,source:u64,output:u64,source_index:u64,output_index:u64,normalize:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,source:u64,output:u64,source_index:u64,output_index:u64,normalize:u64)
  source_p:u64 = call(s,source) {"function":"dptr"}
  source_dtype:u64 = call(s,source) {"function":"tensor_dtype"}
  source_width:u64 = call(source_dtype) {"function":"dtype_width"}
  available:u64 = call(s,source,source_width) {"function":"rankn_index_select_available"}
  zero:u64 = const() {"value":0}
  live:bool = compare.ne(available,zero)
  branch live offset(s,source,output,source_index,output_index,source_p,source_width,available,normalize) corrupt(s)
block offset(of_s:mutbuf,of_source:u64,of_output:u64,of_source_index:u64,of_output_index:u64,of_p:u64,of_width:u64,of_available:u64,of_normalize:u64)
  rank:u64 = call(of_s,of_p) {"function":"getw"}
  shape:u64 = call(of_s,of_source) {"function":"rankn_shape_base"}
  strides:u64 = call(of_s,of_source) {"function":"rankn_stride_base"}
  encoded:u64 = call(of_s,rank,shape,strides,of_source_index,of_available) {"function":"rankn_checked_linear_offset"}
  of_zero:u64 = const() {"value":0}
  bounded:bool = compare.ne(encoded,of_zero)
  branch bounded destination(of_s,of_source,of_output,of_source_index,of_output_index,of_p,of_width,encoded,of_normalize) corrupt(of_s)
block destination(de_s:mutbuf,de_source:u64,de_output:u64,de_source_index:u64,de_index:u64,de_source_p:u64,de_width:u64,de_encoded:u64,de_normalize:u64)
  output_p:u64 = call(de_s,de_output) {"function":"dptr"}
  count_field:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(output_p,count_field)
  count:u64 = call(de_s,count_at) {"function":"getw"}
  inside:bool = compare.lt(de_index,count)
  branch inside copy(de_s,de_source,de_output,de_source_index,de_index,de_source_p,output_p,de_width,de_encoded,de_normalize) corrupt(de_s)
block copy(co_s:mutbuf,co_source:u64,co_output:u64,co_source_index:u64,co_index:u64,co_source_p:u64,co_output_p:u64,co_width:u64,co_encoded:u64,co_normalize:u64)
  one:u64 = const() {"value":1}
  relative:u64 = int.sub.wrap(co_encoded,one)
  input_delta:u64 = int.mul.wrap(relative,co_width)
  input_dtype:u64 = call(co_s,co_source) {"function":"tensor_dtype"}
  output_dtype:u64 = call(co_s,co_output) {"function":"tensor_dtype"}
  output_width:u64 = call(output_dtype) {"function":"dtype_width"}
  output_delta:u64 = int.mul.wrap(co_index,output_width)
  data_field:u64 = const() {"value":16}
  input_data_at:u64 = int.add.wrap(co_source_p,data_field)
  output_data_at:u64 = int.add.wrap(co_output_p,data_field)
  input_data:u64 = call(co_s,input_data_at) {"function":"getw"}
  output_data:u64 = call(co_s,output_data_at) {"function":"getw"}
  input_address:u64 = int.add.wrap(input_data,input_delta)
  output_address:u64 = int.add.wrap(output_data,output_delta)
  source_count_field:u64 = const() {"value":8}
  source_count_at:u64 = int.add.wrap(co_source_p,source_count_field)
  source_count:u64 = call(co_s,source_count_at) {"function":"getw"}
  word:u64 = call(co_s,input_address,co_width) {"function":"typed_load"}
  converted:u64 = call(word,input_dtype,output_dtype,co_normalize,co_source_index,source_count) {"function":"rankn_join_promoted_value"}
  stored:u64 = call(co_s,output_address,output_width,converted) {"function":"typed_store"}
  ret(stored)
block corrupt(cr_s:mutbuf)
  code:u64 = const() {"value":9}
  refusal:u64 = call(cr_s,code) {"function":"terror"}
  ret(refusal)
end
'''


def specialize(original):
    result = {
        ADDED[0]: once(original["rankn_join_tensor"], b"fn rankn_join_tensor(",
                       b"fn rankn_join_promoted_original_tensor("),
        ADDED[1]: PAIR, ADDED[2]: DTYPE, ADDED[3]: VALUE,
        ADDED[4]: SCALAR_COPY, ADDED[5]: SLICE_CONTIGUOUS,
    }
    for suffix in DERIVED:
        raw = original["rankn_join_" + suffix]
        for renamed in DERIVED:
            raw = raw.replace(("rankn_join_" + renamed).encode(), (PREFIX + renamed).encode())
        if suffix == "base":
            raw = once(raw,
                b'  current_dtype:u64 = call(ty_s,ty_node) {"function":"tensor_dtype"}\n'
                b'  same_type:bool = compare.eq(current_dtype,ty_dtype)\n'
                b'  branch same_type rank(ty_r,ty_s,ty_list,ty_count,ty_action,ty_base,ty_dtype,ty_index,ty_node) format(ty_s)\n',
                b'  jump rank(ty_r,ty_s,ty_list,ty_count,ty_action,ty_base,ty_dtype,ty_index,ty_node)\n')
            raw = once(raw,
                b'block format(fo_s:mutbuf)\n'
                b'  format_code:u64 = const() {"value":7}\n'
                b'  format_result:u64 = call(fo_s,format_code) {"function":"terror"}\n'
                b'  ret(format_result)\n', b'')
        elif suffix == "tensor":
            raw = once(raw, b'  dtype:u64 = call(de_s,de_base) {"function":"tensor_dtype"}\n',
                b'  dtype_tag:u64 = call(de_r,de_s,de_list,de_count) {"function":"rankn_join_promoted_dtype"}\n'
                b'  dtype_mask:u64 = const() {"value":255}\n'
                b'  encoded_dtype:u64 = bit.and(dtype_tag,dtype_mask)\n'
                b'  dtype_one:u64 = const() {"value":1}\n'
                b'  dtype:u64 = int.sub.wrap(encoded_dtype,dtype_one)\n')
        elif suffix == "fill":
            raw = once(raw,
                b'  copied:u64 = call(so_s,node,so_output,so_axis,so_action,so_base,so_mode) {"function":"rankn_join_promoted_append"}\n',
                b'  copy_mode:u64 = call(so_s,node,so_output,so_axis,so_action) {"function":"rankn_join_promoted_slice_contiguous"}\n'
                b'  copied:u64 = call(so_s,node,so_output,so_axis,so_action,so_base,copy_mode) {"function":"rankn_join_promoted_append"}\n')
        elif suffix == "copy":
            raw = once(raw, b'"function":"rankn_index_select_copy"',
                       b'"function":"rankn_join_promoted_scalar_copy"')
        result[PREFIX + suffix] = raw
    return result


def replacement(original):
    if "rankn_join_tensor" not in original:
        raise ValueError("complete parent join implementation required")
    return WRAPPER
