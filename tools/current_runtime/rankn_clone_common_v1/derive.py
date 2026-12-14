"""Author a new six-dtype rank-N preserve-format clone layer.

All tensor work executes in HIA. Existing complete command, descriptor, copy,
sorting and lifecycle primitives are reused through explicit source transforms.
The former unpublished opcode-185 candidate is not an input to this layer.
"""
import re

ADDED = (
    "rankn_clone_common_previous_command", "rankn_clone_common_command",
    "rankn_clone_common_emit_response", "rankn_clone_common_tensor",
    "rankn_clone_common_fill", "rankn_clone_common_store",
    "rankn_clone_common_available", "rankn_clone_common_layout",
    "rankn_clone_common_compare", "rankn_clone_common_permutation",
    "rankn_clone_common_reorder",
)


def once(raw, before, after):
    if raw.count(before) != 1:
        raise ValueError("one exact clone transformation: " + repr(before))
    return raw.replace(before, after, 1)


def symbols(raw, mapping):
    pattern = rb"\b(?:" + b"|".join(re.escape(k.encode()) for k in mapping) + rb")\b"
    return re.sub(pattern, lambda m: mapping[m[0].decode()].encode(), raw)


def available():
    return b'''fn rankn_clone_common_available(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  p:u64 = call(s,node) {"function":"dptr"}
  dtype:u64 = call(s,node) {"function":"tensor_dtype"}
  width:u64 = call(dtype) {"function":"dtype_width"}
  storage_field:u64 = const() {"value":216}
  storage_at:u64 = int.add.wrap(p,storage_field)
  storage:u64 = call(s,storage_at) {"function":"getw"}
  row:u64 = call(s,storage) {"function":"so_storage_live"}
  zero:u64 = const() {"value":0}
  live:bool = compare.ne(row,zero)
  known:bool = compare.ne(width,zero)
  ready:bool = bool.and(live,known)
  branch ready span(s,p,row,width) corrupt(s)
block span(sp_s:mutbuf,sp_p:u64,sp_row:u64,sp_width:u64)
  length_field:u64 = const() {"value":24}
  length_at:u64 = int.add.wrap(sp_row,length_field)
  length:u64 = call(sp_s,length_at) {"function":"so_uget"}
  offset_field:u64 = const() {"value":232}
  offset_at:u64 = int.add.wrap(sp_p,offset_field)
  offset:u64 = call(sp_s,offset_at) {"function":"getw"}
  bounded:bool = compare.le(offset,length)
  branch bounded capacity(sp_s,length,offset,sp_width) corrupt(sp_s)
block capacity(ca_s:mutbuf,ca_length:u64,ca_offset:u64,ca_width:u64)
  remaining:u64 = int.sub.wrap(ca_length,ca_offset)
  available:u64 = int.div.checked(remaining,ca_width)
  ca_zero:u64 = const() {"value":0}
  nonempty:bool = compare.ne(available,ca_zero)
  branch nonempty done(available) corrupt(ca_s)
block done(done_available:u64)
  ret(done_available)
block corrupt(co_s:mutbuf)
  error:u64 = const() {"value":9}
  refused:u64 = call(co_s,error) {"function":"terror"}
  ret(refused)
end
'''


def layout():
    return b'''fn rankn_clone_common_layout(s:mutbuf,left:u64,right:u64,rank:u64,shape:u64,strides:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,left:u64,right:u64,rank:u64,shape:u64,strides:u64)
  dense:u64 = call(s,left) {"function":"rankn_i64_default_dense"}
  zero:u64 = const() {"value":0}
  preserve:bool = compare.ne(dense,zero)
  branch preserve copy(s,left,rank,strides) infer(s,left,right,rank,shape,strides)
block copy(co_s:mutbuf,co_left:u64,co_rank:u64,co_strides:u64)
  original:u64 = call(co_s,co_left) {"function":"rankn_stride_base"}
  width:u64 = const() {"value":8}
  bytes:u64 = int.mul.wrap(co_rank,width)
  copied:u64 = call(co_s,original,co_strides,bytes) {"function":"rankn_copy_same_buffer_bytes"}
  ret(copied)
block infer(in_s:mutbuf,in_left:u64,in_right:u64,in_rank:u64,in_shape:u64,in_strides:u64)
  inferred:u64 = call(in_s,in_left,in_right,in_rank,in_shape,in_strides) {"function":"rankn_clone_common_reorder"}
  ret(inferred)
end
'''


def compare():
    # Fixed ExpandUtils.cpp infer_dense_strides comparator. The admitted
    # element strides are nonnegative int64; no byte-width multiplication.
    return b'''fn rankn_clone_common_compare(s:mutbuf,left:u64,right:u64,rank:u64,shape:u64,first:u64,second:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,left:u64,right:u64,rank:u64,shape:u64,first:u64,second:u64)
  strides:u64 = call(s,left) {"function":"rankn_stride_base"}
  width:u64 = const() {"value":8}
  first_delta:u64 = int.mul.wrap(first,width)
  second_delta:u64 = int.mul.wrap(second,width)
  first_at:u64 = int.add.wrap(strides,first_delta)
  second_at:u64 = int.add.wrap(strides,second_delta)
  first_stride:u64 = call(s,first_at) {"function":"getw"}
  second_stride:u64 = call(s,second_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  first_zero:bool = compare.eq(first_stride,zero)
  second_zero:bool = compare.eq(second_stride,zero)
  ambiguous:bool = bool.or(first_zero,second_zero)
  branch ambiguous same() order(s,shape,first_delta,second_delta,first_stride,second_stride)
block order(or_s:mutbuf,or_shape:u64,or_first:u64,or_second:u64,or_left:u64,or_right:u64)
  smaller:bool = compare.lt(or_left,or_right)
  branch smaller before() greater(or_s,or_shape,or_first,or_second,or_left,or_right)
block greater(gr_s:mutbuf,gr_shape:u64,gr_first:u64,gr_second:u64,gr_left:u64,gr_right:u64)
  larger:bool = compare.gt(gr_left,gr_right)
  branch larger after() tie(gr_s,gr_shape,gr_first,gr_second)
block tie(ti_s:mutbuf,ti_shape:u64,ti_first:u64,ti_second:u64)
  first_size_at:u64 = int.add.wrap(ti_shape,ti_first)
  second_size_at:u64 = int.add.wrap(ti_shape,ti_second)
  first_size:u64 = call(ti_s,first_size_at) {"function":"getw"}
  second_size:u64 = call(ti_s,second_size_at) {"function":"getw"}
  larger_size:bool = compare.gt(first_size,second_size)
  branch larger_size after() same()
block before()
  before_code:u64 = const() {"value":2}
  ret(before_code)
block after()
  after_code:u64 = const() {"value":1}
  ret(after_code)
block same()
  ambiguous_code:u64 = const() {"value":0}
  ret(ambiguous_code)
end
'''


def specialize(parent):
    result = {}
    result[ADDED[0]] = once(parent["command"], b"fn command(",
                           b"fn rankn_clone_common_previous_command(")
    mapping = {
        "rankn_f32_relu_command": "rankn_clone_common_command",
        "rankn_f32_relu_emit_response": "rankn_clone_common_emit_response",
        "rankn_f32_relu_tensor": "rankn_clone_common_tensor",
        "rankn_f32_relu_fill": "rankn_clone_common_fill",
        "rankn_f32_binary_admit": "rankn_views_admit",
        "rankn_f32_binary_layout": "rankn_clone_common_layout",
    }
    result[ADDED[1]] = symbols(parent["rankn_f32_relu_command"], mapping)
    result[ADDED[2]] = once(symbols(parent["rankn_f32_relu_emit_response"], mapping),
                           b'const() {"value":186}', b'const() {"value":185}')
    result[ADDED[3]] = once(symbols(parent["rankn_f32_relu_tensor"], mapping),
        b'  dtype:u64 = const() {"value":0}',
        b'  dtype:u64 = call(de_s,de_left) {"function":"tensor_dtype"}')
    mapping2 = {
        "rankn_f32_unary_fill": "rankn_clone_common_fill",
        "rankn_f32_binary_available": "rankn_clone_common_available",
        "rankn_f32_binary_store": "rankn_clone_common_store",
    }
    fill = symbols(parent["rankn_f32_unary_fill"], mapping2)
    fill = once(fill, b'  width:u64 = const() {"value":4}',
        b'  copy_dtype:u64 = call(el_s,el_output) {"function":"tensor_dtype"}\n'
        b'  width:u64 = call(copy_dtype) {"function":"dtype_width"}')
    fill = once(fill,
        b'  result:u64 = call(el_action,word) {"function":"rankn_f32_unary_value"}\n', b"")
    fill = once(fill, b"call(el_s,el_output,el_index,result)",
                      b"call(el_s,el_output,el_index,word)")
    result[ADDED[4]] = fill
    store = symbols(parent["rankn_f32_binary_store"], mapping2)
    store = once(store, b'  width:u64 = const() {"value":4}',
        b'  dtype_field:u64 = const() {"value":576}\n'
        b'  dtype_at:u64 = int.add.wrap(wr_p,dtype_field)\n'
        b'  dtype:u64 = call(wr_s,dtype_at) {"function":"getw"}\n'
        b'  width:u64 = call(dtype) {"function":"dtype_width"}')
    # Fixed Torch LoadImpl<bool> first loads an unsigned byte and converts it
    # to bool. Actual scalar, vector/tail and strided clone observations agree:
    # every nonzero Bool input byte becomes 1. Other dtypes retain their bits.
    store = once(store,
        b'  stored:u64 = call(wr_s,at,width,wr_word) {"function":"typed_store"}',
        b'  bool_dtype:u64 = const() {"value":1}\n'
        b'  is_bool:bool = compare.eq(dtype,bool_dtype)\n'
        b'  normalize_zero:u64 = const() {"value":0}\n'
        b'  truth:bool = compare.ne(wr_word,normalize_zero)\n'
        b'  normalized:u64 = select(truth,bool_dtype,normalize_zero)\n'
        b'  stored_word:u64 = select(is_bool,normalized,wr_word)\n'
        b'  stored:u64 = call(wr_s,at,width,stored_word) {"function":"typed_store"}')
    result[ADDED[5]] = store
    result[ADDED[6]] = available()
    result[ADDED[7]] = layout()
    result[ADDED[8]] = compare()
    sorting = {
        "rankn_f32_binary_permutation": "rankn_clone_common_permutation",
        "rankn_f32_binary_compare": "rankn_clone_common_compare",
        "rankn_f32_binary_reorder": "rankn_clone_common_reorder",
    }
    result[ADDED[9]] = symbols(parent["rankn_f32_binary_permutation"], sorting)
    result[ADDED[10]] = symbols(parent["rankn_f32_binary_reorder"], sorting)
    if tuple(result) != ADDED:
        raise ValueError("complete ordered eleven-function clone inventory")
    return result


def dispatch(parent):
    return b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  selected_opcode:u64 = const() {"value":185}
  selected:bool = compare.eq(opcode,selected_opcode)
  branch selected clone(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block clone(cl_r:readbuf,cl_o:mutbuf,cl_s:mutbuf,cl_rec:u64,cl_at:u64,cl_floor:u64)
  result:u64 = call(cl_r,cl_o,cl_s,cl_rec,cl_at,cl_floor) {"function":"rankn_clone_common_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  previous_result:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"rankn_clone_common_previous_command"}
  ret(previous_result)
end
'''
