"""Reproduce the repeated pointwise layout normalization in actual isfinite."""
import hashlib,re
ORIGINAL_SHA='0bf184473428443885144a2c0dc6ac33bf444ce44f3a6cb96a7f795f196af33e'
FINAL_MASK=r'''fn native_nan_to_num_mask_stride(s:mutbuf,input:u64,axis:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,input:u64,axis:u64)
  p:u64 = call(s,input) {"function":"dptr"}
  rank:u64 = call(s,p) {"function":"getw"}
  zero:u64 = const() {"value":0}
  contiguous:u64 = call(s,input,zero) {"function":"native_nan_to_num_intermediate_contiguous"}
  c_ordered:bool = compare.ne(contiguous,zero)
  branch c_ordered c_layout(s,p,axis,rank) channels(s,input,p,axis)
block c_layout(cs:mutbuf,cp:u64,ca:u64,cr:u64)
  order_c:u64 = call(cr) {"function":"native_nan_to_num_c_order"}
  result_c:u64 = call(cs,cp,ca,order_c) {"function":"native_nan_to_num_order_stride"}
  ret(result_c)
block channels(cls:mutbuf,clx:u64,clp:u64,cla:u64)
  one_cl:u64 = const() {"value":1}
  cl:u64 = call(cls,clx,one_cl) {"function":"native_nan_to_num_intermediate_contiguous"}
  zero_cl:u64 = const() {"value":0}
  channels_last:bool = compare.ne(cl,zero_cl)
  branch channels_last cl_layout(cls,clp,cla) dense(cls,clx,cla)
block cl_layout(ls:mutbuf,lp:u64,la:u64)
  order_cl:u64 = const() {"value":131841}
  result_cl:u64 = call(ls,lp,la,order_cl) {"function":"native_nan_to_num_order_stride"}
  ret(result_cl)
block dense(ds:mutbuf,dx:u64,da:u64)
  original:u64 = call(ds,dx,da) {"function":"native_nan_to_num_mask_initial_stride"}
  ret(original)
end
'''
def one(raw,before,after):
    if raw.count(before)!=1:raise ValueError('one complete derivation site')
    return raw.replace(before,after,1)
def derive(original):
    if hashlib.sha256(original).hexdigest()!=ORIGINAL_SHA:raise ValueError('complete previous helper source')
    text=original.decode();rows={m[1]:m[0] for m in re.finditer(r'^fn (\w+)\(.*?^end\n',text,re.M|re.S)}
    if len(rows)!=5:raise ValueError('five complete original helper functions')
    old_stride=rows['native_nan_to_num_mask_stride']
    initial=one(old_stride,'fn native_nan_to_num_mask_stride(','fn native_nan_to_num_mask_initial_stride(')
    dense_before=initial[initial.index('block dense('):initial.index('block infer(')]
    dense_after='''block dense(ds:mutbuf,dx:u64,dp:u64,da:u64)
  strides_offset:u64 = const() {"value":128}
  strides:u64 = int.add.wrap(dp,strides_offset)
  jump infer(ds,dp,strides,da)
'''
    initial=one(initial,dense_before,dense_after)
    old_contiguous=rows['native_nan_to_num_mask_contiguous']
    intermediate=one(old_contiguous,'fn native_nan_to_num_mask_contiguous(','fn native_nan_to_num_intermediate_contiguous(')
    intermediate=one(intermediate,'"function":"native_nan_to_num_mask_stride"','"function":"native_nan_to_num_mask_initial_stride"')
    replacement=initial+intermediate+FINAL_MASK
    derived=one(text,old_stride,replacement)
    restored=one(derived,replacement,old_stride)
    if restored.encode()!=original:raise ValueError('complete previous helper inverse')
    record={'schema':'heptatorch.nan-to-num.isfinite-normalization.v3',
        'original_sha256':ORIGINAL_SHA,'derived_sha256':hashlib.sha256(derived.encode()).hexdigest(),
        'original_mask_stride_sha256':hashlib.sha256(old_stride.encode()).hexdigest(),
        'original_mask_contiguous_sha256':hashlib.sha256(old_contiguous.encode()).hexdigest(),
        'replacements':[{'before':old_stride,'after':replacement}],
        'complete_original_helper_inverse':True,
        'previous_source_sha256':'9f8876b7a5b53f39b4dbb568648b4218dd8b0cd9a6b845776af12b6472265448',
        'fixed_upstream_TensorCompare_cpp_sha256':'b5b82d5be1e3353a2f020417b70c640514497aa532403b3b340cc241cd239109',
        'reason':'Floating isfinite composes equality, abs, scalar inequality and multiplication. Scalar inequality broadcasts a zero-rank operand and cannot use the same-shape non-overlapping-dense fast setup. Reproduce its generic stride order and subsequent contiguous/channels-last normalization.',
        'native_execution_performed':False}
    return derived.encode(),record
