"""Author explicit HIA source; this module never executes a numerical Tensor kernel."""
import re
from pathlib import Path

FUNCTIONS = {}


def add(short, signature, source):
    name = "rankn_roll228_" + short
    bodies = []
    sections = re.split(r"(?=^block )", source.strip() + "\n", flags=re.M)
    first = None
    for section in sections:
        if not section:
            continue
        match = re.match(r"block (b_[a-z0-9_]+)\(([^\n]*)\)\n", section)
        if not match:
            raise ValueError("complete named HIA block")
        block, parameters = match.groups()
        variables = [p.split(":")[0] for p in parameters.split(",") if p]
        variables += re.findall(r"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", section, re.M)
        if len(variables) != len(set(variables)) or len(parameters.split(",")) > 16:
            raise ValueError("unique SSA and at most16 block inputs")
        mapping = {v: block + "_" + v for v in variables}
        def rename(token):
            text = token[0]
            return text if text.startswith('"') else mapping.get(text, text)
        transformed = re.sub(r'"(?:[^"\\]|\\.)*"|[A-Za-z_][A-Za-z0-9_]*', rename, section)
        bodies.append(transformed)
        if first is None:
            if parameters != signature:
                raise ValueError("entry signature differs")
            first = ",".join(mapping[p.split(":")[0]] + ":" + p.split(":")[1]
                             for p in signature.split(",") if p)
    header = f"fn {name}({first}) -> (u64) effects(read,write,trap) entry(b_start)\n"
    FUNCTIONS[name] = header + "".join(bodies) + "end\n"


add("axis", "s:mutbuf,source:u64,dimension:u64", '''
block b_start(s:mutbuf,source:u64,dimension:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  sign:u64 = const() {"value":9223372036854775808}
  negative:bool = compare.ge(dimension,sign)
  wrapped:u64 = int.add.wrap(dimension,rank)
  axis:u64 = select(negative,wrapped,dimension)
  valid:bool = compare.lt(axis,rank)
  branch valid b_done(axis) b_error(s)
block b_done(axis:u64)
  one:u64 = const() {"value":1}
  encoded:u64 = int.add.wrap(axis,one)
  ret(encoded)
block b_error(s:mutbuf)
  status:u64 = const() {"value":7}
  refused:u64 = call(s,status) {"function":"terror"}
  ret(refused)
''')

add("start", "s:mutbuf,extent:u64,shift:u64", '''
block b_start(s:mutbuf,extent:u64,shift:u64)
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(extent,zero)
  branch empty b_encode(zero) b_sign(s,extent,shift)
block b_sign(s:mutbuf,extent:u64,shift:u64)
  sign:u64 = const() {"value":9223372036854775808}
  negative:bool = compare.ge(shift,sign)
  branch negative b_negative(s,extent,shift) b_positive(extent,shift)
block b_negative(s:mutbuf,extent:u64,shift:u64)
  zero:u64 = const() {"value":0}
  magnitude:u64 = int.sub.wrap(zero,shift)
  maximum:u64 = const() {"value":9223372036854775807}
  limit:u64 = int.sub.wrap(maximum,extent)
  bounded:bool = compare.le(magnitude,limit)
  branch bounded b_left(extent,magnitude) b_error(s)
block b_left(extent:u64,magnitude:u64)
  start:u64 = int.rem.checked(magnitude,extent)
  jump b_encode(start)
block b_positive(extent:u64,shift:u64)
  relative:u64 = int.rem.checked(shift,extent)
  zero:u64 = const() {"value":0}
  unchanged:bool = compare.eq(relative,zero)
  difference:u64 = int.sub.wrap(extent,relative)
  start:u64 = select(unchanged,zero,difference)
  jump b_encode(start)
block b_encode(start:u64)
  one:u64 = const() {"value":1}
  encoded:u64 = int.add.wrap(start,one)
  ret(encoded)
block b_error(s:mutbuf)
  status:u64 = const() {"value":7}
  refused:u64 = call(s,status) {"function":"terror"}
  ret(refused)
''')

add("contiguous", "s:mutbuf,source:u64,axis:u64,extent:u64", '''
block b_start(s:mutbuf,source:u64,axis:u64,extent:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  eight:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(pointer,eight)
  count:u64 = call(s,count_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(count,zero)
  selected:bool = compare.lt(axis,rank)
  zero_extent:bool = compare.eq(extent,zero)
  empty_slice:bool = bool.and(selected,zero_extent)
  trivial:bool = bool.or(empty,empty_slice)
  branch trivial b_yes() b_prepare(s,source,axis,extent,rank)
block b_prepare(s:mutbuf,source:u64,axis:u64,extent:u64,rank:u64)
  shape:u64 = call(s,source) {"function":"rankn_shape_base"}
  strides:u64 = call(s,source) {"function":"rankn_stride_base"}
  one:u64 = const() {"value":1}
  jump b_loop(s,shape,strides,axis,extent,rank,one)
block b_loop(s:mutbuf,shape:u64,strides:u64,axis:u64,extent:u64,remaining:u64,step:u64)
  zero:u64 = const() {"value":0}
  more:bool = compare.ne(remaining,zero)
  branch more b_read(s,shape,strides,axis,extent,remaining,step) b_yes()
block b_read(s:mutbuf,shape:u64,strides:u64,axis:u64,extent:u64,remaining:u64,step:u64)
  one:u64 = const() {"value":1}
  current:u64 = int.sub.wrap(remaining,one)
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(current,width)
  size_at:u64 = int.add.wrap(shape,delta)
  original:u64 = call(s,size_at) {"function":"getw"}
  selected:bool = compare.eq(current,axis)
  size:u64 = select(selected,extent,original)
  singleton:bool = compare.eq(size,one)
  branch singleton b_loop(s,shape,strides,axis,extent,current,step) b_stride(s,shape,strides,axis,extent,current,step,delta,size)
block b_stride(s:mutbuf,shape:u64,strides:u64,axis:u64,extent:u64,current:u64,step:u64,delta:u64,size:u64)
  stride_at:u64 = int.add.wrap(strides,delta)
  stride:u64 = call(s,stride_at) {"function":"getw"}
  exact:bool = compare.eq(stride,step)
  next_step:u64 = int.mul.wrap(step,size)
  branch exact b_loop(s,shape,strides,axis,extent,current,next_step) b_no()
block b_yes()
  yes:u64 = const() {"value":1}
  ret(yes)
block b_no()
  no:u64 = const() {"value":0}
  ret(no)
''')

add("channels", "s:mutbuf,source:u64,axis:u64,extent:u64", '''
block b_start(s:mutbuf,source:u64,axis:u64,extent:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  four:u64 = const() {"value":4}
  five:u64 = const() {"value":5}
  rank4:bool = compare.eq(rank,four)
  rank5:bool = compare.eq(rank,five)
  allowed:bool = bool.or(rank4,rank5)
  branch allowed b_prepare(s,source,axis,extent,rank) b_no()
block b_prepare(s:mutbuf,source:u64,axis:u64,extent:u64,rank:u64)
  shape:u64 = call(s,source) {"function":"rankn_shape_base"}
  strides:u64 = call(s,source) {"function":"rankn_stride_base"}
  width:u64 = const() {"value":8}
  channel_at:u64 = int.add.wrap(strides,width)
  channel_stride:u64 = call(s,channel_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  nonzero:bool = compare.ne(channel_stride,zero)
  branch nonzero b_loop(s,shape,strides,axis,extent,rank,channel_stride,zero,zero) b_no()
block b_loop(s:mutbuf,shape:u64,strides:u64,axis:u64,extent:u64,rank:u64,cstride:u64,index:u64,lower:u64)
  more:bool = compare.lt(index,rank)
  branch more b_axis(s,shape,strides,axis,extent,rank,cstride,index,lower) b_yes()
block b_axis(s:mutbuf,shape:u64,strides:u64,axis:u64,extent:u64,rank:u64,cstride:u64,index:u64,lower:u64)
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  first:bool = compare.eq(index,zero)
  last:u64 = int.sub.wrap(rank,one)
  final:bool = compare.eq(index,last)
  reversed:u64 = int.sub.wrap(rank,index)
  rest:u64 = select(final,zero,reversed)
  current:u64 = select(first,one,rest)
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(current,width)
  size_at:u64 = int.add.wrap(shape,delta)
  original:u64 = call(s,size_at) {"function":"getw"}
  selected:bool = compare.eq(current,axis)
  size:u64 = select(selected,extent,original)
  stride_at:u64 = int.add.wrap(strides,delta)
  stride:u64 = call(s,stride_at) {"function":"getw"}
  nonempty:bool = compare.ne(size,zero)
  ordered:bool = compare.ge(stride,lower)
  valid:bool = bool.and(nonempty,ordered)
  branch valid b_ambiguity(s,shape,strides,axis,extent,rank,cstride,index,lower,current,size,stride) b_no()
block b_ambiguity(s:mutbuf,shape:u64,strides:u64,axis:u64,extent:u64,rank:u64,cstride:u64,index:u64,lower:u64,current:u64,size:u64,stride:u64)
  zero:u64 = const() {"value":0}
  batch:bool = compare.eq(current,zero)
  same:bool = compare.eq(lower,cstride)
  ambiguous:bool = bool.and(batch,same)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(index,one)
  new_lower:u64 = int.mul.wrap(stride,size)
  branch ambiguous b_no() b_loop(s,shape,strides,axis,extent,rank,cstride,next,new_lower)
block b_yes()
  yes:u64 = const() {"value":1}
  ret(yes)
block b_no()
  no:u64 = const() {"value":0}
  ret(no)
''')

add("shape_admit", "s:mutbuf,source:u64", '''
block b_start(s:mutbuf,source:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  shape:u64 = call(s,source) {"function":"rankn_shape_base"}
  one:u64 = const() {"value":1}
  jump b_loop(s,shape,rank,one)
block b_loop(s:mutbuf,shape:u64,remaining:u64,step:u64)
  one:u64 = const() {"value":1}
  more:bool = compare.gt(remaining,one)
  branch more b_axis(s,shape,remaining,step) b_yes()
block b_axis(s:mutbuf,shape:u64,remaining:u64,step:u64)
  one:u64 = const() {"value":1}
  current:u64 = int.sub.wrap(remaining,one)
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(current,width)
  at:u64 = int.add.wrap(shape,delta)
  size:u64 = call(s,at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(size,zero)
  factor:u64 = select(empty,one,size)
  maximum:u64 = const() {"value":9223372036854775807}
  limit:u64 = int.div.checked(maximum,factor)
  valid:bool = compare.le(step,limit)
  next_step:u64 = int.mul.wrap(step,factor)
  branch valid b_loop(s,shape,current,next_step) b_error(s)
block b_yes()
  yes:u64 = const() {"value":1}
  ret(yes)
block b_error(s:mutbuf)
  status:u64 = const() {"value":7}
  refused:u64 = call(s,status) {"function":"terror"}
  ret(refused)
''')


add("format", "s:mutbuf,source:u64,axis:u64,start:u64", '''
block b_start(s:mutbuf,source:u64,axis:u64,start:u64)
  shape:u64 = call(s,source) {"function":"rankn_shape_base"}
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(axis,width)
  at:u64 = int.add.wrap(shape,delta)
  size:u64 = call(s,at) {"function":"getw"}
  tail:u64 = int.sub.wrap(size,start)
  first:u64 = call(s,source,axis,tail) {"function":"rankn_roll228_channels"}
  second:u64 = call(s,source,axis,start) {"function":"rankn_roll228_channels"}
  both:u64 = bit.and(first,second)
  ret(both)
''')

add("layout", "s:mutbuf,rank:u64,shape:u64,strides:u64,format:u64", '''
block b_start(s:mutbuf,rank:u64,shape:u64,strides:u64,format:u64)
  zero:u64 = const() {"value":0}
  contiguous:bool = compare.eq(format,zero)
  one:u64 = const() {"value":1}
  branch contiguous b_contiguous(s,rank,shape,strides) b_loop(s,rank,shape,strides,zero,one)
block b_contiguous(s:mutbuf,rank:u64,shape:u64,strides:u64)
  result:u64 = call(s,rank,shape,strides) {"function":"rankn_i64_binary_strides"}
  ret(result)
block b_loop(s:mutbuf,rank:u64,shape:u64,strides:u64,index:u64,step:u64)
  more:bool = compare.lt(index,rank)
  branch more b_axis(s,rank,shape,strides,index,step) b_done()
block b_axis(s:mutbuf,rank:u64,shape:u64,strides:u64,index:u64,step:u64)
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  first:bool = compare.eq(index,zero)
  last:u64 = int.sub.wrap(rank,one)
  final:bool = compare.eq(index,last)
  reversed:u64 = int.sub.wrap(rank,index)
  rest:u64 = select(final,zero,reversed)
  axis:u64 = select(first,one,rest)
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(axis,width)
  stride_at:u64 = int.add.wrap(strides,delta)
  stored:u64 = call(s,stride_at,step) {"function":"putw"}
  size_at:u64 = int.add.wrap(shape,delta)
  size:u64 = call(s,size_at) {"function":"getw"}
  next_step:u64 = int.mul.wrap(step,size)
  next:u64 = int.add.wrap(index,one)
  jump b_loop(s,rank,shape,strides,next,next_step)
block b_done()
  one:u64 = const() {"value":1}
  ret(one)
''')

add("rawbool", "s:mutbuf,source:u64,axis:u64,start:u64,flat:u64,format:u64", '''
block b_start(s:mutbuf,source:u64,axis:u64,start:u64,flat:u64,format:u64)
  zero:u64 = const() {"value":0}
  flattened:bool = compare.ne(flat,zero)
  branch flattened b_flat(s,source,start) b_explicit(s,source,axis,start,format)
block b_flat(s:mutbuf,source:u64,start:u64)
  zero:u64 = const() {"value":0}
  nonzero:bool = compare.ne(start,zero)
  none:u64 = const() {"value":18446744073709551615}
  contiguous:u64 = call(s,source,none,zero) {"function":"rankn_roll228_contiguous"}
  one:u64 = const() {"value":1}
  dense:bool = compare.eq(contiguous,one)
  raw:bool = bool.and(nonzero,dense)
  result:u64 = select(raw,one,zero)
  ret(result)
block b_explicit(s:mutbuf,source:u64,axis:u64,start:u64,format:u64)
  zero:u64 = const() {"value":0}
  axis_zero:bool = compare.eq(axis,zero)
  regular:bool = compare.eq(format,zero)
  potential:bool = bool.and(axis_zero,regular)
  branch potential b_rank(s,source,axis,start) b_no()
block b_rank(s:mutbuf,source:u64,axis:u64,start:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  one:u64 = const() {"value":1}
  rank1:bool = compare.eq(rank,one)
  zero:u64 = const() {"value":0}
  no_shift:bool = compare.eq(start,zero)
  skipped:bool = bool.and(rank1,no_shift)
  branch skipped b_no() b_slices(s,source,axis,start)
block b_slices(s:mutbuf,source:u64,axis:u64,start:u64)
  shape:u64 = call(s,source) {"function":"rankn_shape_base"}
  size:u64 = call(s,shape) {"function":"getw"}
  tail:u64 = int.sub.wrap(size,start)
  first:u64 = call(s,source,axis,tail) {"function":"rankn_roll228_contiguous"}
  second:u64 = call(s,source,axis,start) {"function":"rankn_roll228_contiguous"}
  both:u64 = bit.and(first,second)
  ret(both)
block b_no()
  zero:u64 = const() {"value":0}
  ret(zero)
''')

add("offset", "s:mutbuf,source:u64,index:u64,axis:u64,start:u64,flat:u64,available:u64", '''
block b_start(s:mutbuf,source:u64,index:u64,axis:u64,start:u64,flat:u64,available:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  shape:u64 = call(s,source) {"function":"rankn_shape_base"}
  strides:u64 = call(s,source) {"function":"rankn_stride_base"}
  zero:u64 = const() {"value":0}
  flattened:bool = compare.ne(flat,zero)
  one:u64 = const() {"value":1}
  branch flattened b_flat(s,pointer,rank,shape,strides,index,start,available) b_inner(s,rank,shape,strides,index,axis,start,available,rank,one)
block b_flat(s:mutbuf,pointer:u64,rank:u64,shape:u64,strides:u64,index:u64,start:u64,available:u64)
  eight:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(pointer,eight)
  count:u64 = call(s,count_at) {"function":"getw"}
  shifted:u64 = int.add.wrap(index,start)
  wrapped:u64 = int.rem.checked(shifted,count)
  jump b_offset(s,rank,shape,strides,wrapped,available)
block b_inner(s:mutbuf,rank:u64,shape:u64,strides:u64,index:u64,axis:u64,start:u64,available:u64,remaining:u64,inner:u64)
  one:u64 = const() {"value":1}
  stop:u64 = int.add.wrap(axis,one)
  more:bool = compare.gt(remaining,stop)
  branch more b_product(s,rank,shape,strides,index,axis,start,available,remaining,inner) b_coordinate(s,rank,shape,strides,index,axis,start,available,inner)
block b_product(s:mutbuf,rank:u64,shape:u64,strides:u64,index:u64,axis:u64,start:u64,available:u64,remaining:u64,inner:u64)
  one:u64 = const() {"value":1}
  current:u64 = int.sub.wrap(remaining,one)
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(current,width)
  at:u64 = int.add.wrap(shape,delta)
  extent:u64 = call(s,at) {"function":"getw"}
  next_inner:u64 = int.mul.wrap(inner,extent)
  jump b_inner(s,rank,shape,strides,index,axis,start,available,current,next_inner)
block b_coordinate(s:mutbuf,rank:u64,shape:u64,strides:u64,index:u64,axis:u64,start:u64,available:u64,inner:u64)
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(axis,width)
  at:u64 = int.add.wrap(shape,delta)
  extent:u64 = call(s,at) {"function":"getw"}
  outer:u64 = int.div.checked(index,inner)
  coordinate:u64 = int.rem.checked(outer,extent)
  shifted:u64 = int.add.wrap(coordinate,start)
  wrapped:u64 = int.rem.checked(shifted,extent)
  previous:u64 = int.mul.wrap(coordinate,inner)
  replacement:u64 = int.mul.wrap(wrapped,inner)
  remaining:u64 = int.sub.wrap(index,previous)
  mapped:u64 = int.add.wrap(remaining,replacement)
  jump b_offset(s,rank,shape,strides,mapped,available)
block b_offset(s:mutbuf,rank:u64,shape:u64,strides:u64,index:u64,available:u64)
  encoded:u64 = call(s,rank,shape,strides,index,available) {"function":"rankn_checked_linear_offset"}
  ret(encoded)
''')

add("fill", "s:mutbuf,source:u64,output:u64,axis:u64,start:u64,flat:u64,raw:u64", '''
block b_start(s:mutbuf,source:u64,output:u64,axis:u64,start:u64,flat:u64,raw:u64)
  available:u64 = call(s,source) {"function":"rankn_clone_common_available"}
  zero:u64 = const() {"value":0}
  ready:bool = compare.ne(available,zero)
  branch ready b_metadata(s,source,output,axis,start,flat,raw,available) b_error(s)
block b_metadata(s:mutbuf,source:u64,output:u64,axis:u64,start:u64,flat:u64,raw:u64,available:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  field16:u64 = const() {"value":16}
  data_at:u64 = int.add.wrap(pointer,field16)
  data:u64 = call(s,data_at) {"function":"getw"}
  field8:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(pointer,field8)
  count:u64 = call(s,count_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  jump b_loop(s,source,output,axis,start,flat,raw,available,data,count,zero)
block b_loop(s:mutbuf,source:u64,output:u64,axis:u64,start:u64,flat:u64,raw:u64,available:u64,data:u64,count:u64,index:u64)
  more:bool = compare.lt(index,count)
  branch more b_offset(s,source,output,axis,start,flat,raw,available,data,count,index) b_done()
block b_offset(s:mutbuf,source:u64,output:u64,axis:u64,start:u64,flat:u64,raw:u64,available:u64,data:u64,count:u64,index:u64)
  encoded:u64 = call(s,source,index,axis,start,flat,available) {"function":"rankn_roll228_offset"}
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(encoded,zero)
  branch valid b_element(s,source,output,axis,start,flat,raw,available,data,count,index,encoded) b_error(s)
block b_element(s:mutbuf,source:u64,output:u64,axis:u64,start:u64,flat:u64,raw:u64,available:u64,data:u64,count:u64,index:u64,encoded:u64)
  one:u64 = const() {"value":1}
  relative:u64 = int.sub.wrap(encoded,one)
  dtype:u64 = call(s,source) {"function":"tensor_dtype"}
  width:u64 = call(dtype) {"function":"dtype_width"}
  delta:u64 = int.mul.wrap(relative,width)
  at:u64 = int.add.wrap(data,delta)
  word:u64 = call(s,at,width) {"function":"typed_load"}
  stored:u64 = call(s,output,index,word,raw) {"function":"rankn_flip_rawbool_store"}
  zero:u64 = const() {"value":0}
  complete:bool = compare.ne(stored,zero)
  next:u64 = int.add.wrap(index,one)
  branch complete b_loop(s,source,output,axis,start,flat,raw,available,data,count,next) b_error(s)
block b_done()
  one:u64 = const() {"value":1}
  ret(one)
block b_error(s:mutbuf)
  status:u64 = const() {"value":9}
  refused:u64 = call(s,status) {"function":"terror"}
  ret(refused)
''')


add("flat_stride", "s:mutbuf,source:u64", '''
block b_start(s:mutbuf,source:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  eight:u64 = const() {"value":8}
  at:u64 = int.add.wrap(pointer,eight)
  count:u64 = call(s,at) {"function":"getw"}
  one:u64 = const() {"value":1}
  zero:u64 = const() {"value":0}
  rank1:bool = compare.eq(rank,one)
  empty:bool = compare.eq(count,zero)
  preserve:bool = bool.and(rank1,empty)
  branch preserve b_preserve(s,source) b_unit()
block b_preserve(s:mutbuf,source:u64)
  strides:u64 = call(s,source) {"function":"rankn_stride_base"}
  stride:u64 = call(s,strides) {"function":"getw"}
  ret(stride)
block b_unit()
  one:u64 = const() {"value":1}
  ret(one)
''')

add("single", "s:mutbuf,source:u64,axis:u64,start:u64,flat:u64", '''
block b_start(s:mutbuf,source:u64,axis:u64,start:u64,flat:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  eight:u64 = const() {"value":8}
  at:u64 = int.add.wrap(pointer,eight)
  count:u64 = call(s,at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(count,zero)
  explicit:bool = compare.eq(flat,zero)
  clone:bool = bool.and(empty,explicit)
  branch clone b_clone(s,source) b_choose(s,source,axis,start,flat,rank,count)
block b_clone(s:mutbuf,source:u64)
  zero:u64 = const() {"value":0}
  result:u64 = call(s,source,source,zero) {"function":"rankn_clone_common_tensor"}
  ret(result)
block b_choose(s:mutbuf,source:u64,axis:u64,start:u64,flat:u64,rank:u64,count:u64)
  zero:u64 = const() {"value":0}
  flattened:bool = compare.ne(flat,zero)
  one:u64 = const() {"value":1}
  branch flattened b_allocate(s,source,axis,start,flat,one,count,zero) b_format(s,source,axis,start,flat,rank,count)
block b_format(s:mutbuf,source:u64,axis:u64,start:u64,flat:u64,rank:u64,count:u64)
  format:u64 = call(s,source,axis,start) {"function":"rankn_roll228_format"}
  jump b_allocate(s,source,axis,start,flat,rank,count,format)
block b_allocate(s:mutbuf,source:u64,axis:u64,start:u64,flat:u64,rank:u64,count:u64,format:u64)
  header:u64 = const() {"value":64}
  axis_bytes:u64 = const() {"value":16}
  arrays:u64 = int.mul.wrap(rank,axis_bytes)
  bytes:u64 = int.add.wrap(header,arrays)
  geometry:u64 = call(s,bytes) {"function":"alloc"}
  zero:u64 = const() {"value":0}
  status:u64 = call(s,zero) {"function":"getw"}
  ready:bool = compare.eq(status,zero)
  branch ready b_geometry(s,source,axis,start,flat,rank,count,format,geometry) b_zero()
block b_geometry(s:mutbuf,source:u64,axis:u64,start:u64,flat:u64,rank:u64,count:u64,format:u64,geometry:u64)
  field:u64 = const() {"value":80}
  hold:u64 = call(s,field) {"function":"getw"}
  header:u64 = const() {"value":64}
  shape:u64 = int.add.wrap(geometry,header)
  zero:u64 = const() {"value":0}
  flattened:bool = compare.ne(flat,zero)
  branch flattened b_flat_shape(s,source,axis,start,flat,rank,count,format,geometry,hold,shape) b_shape(s,source,axis,start,flat,rank,count,format,geometry,hold,shape)
block b_flat_shape(s:mutbuf,source:u64,axis:u64,start:u64,flat:u64,rank:u64,count:u64,format:u64,geometry:u64,hold:u64,shape:u64)
  stored_size:u64 = call(s,shape,count) {"function":"putw"}
  eight:u64 = const() {"value":8}
  strides:u64 = int.add.wrap(shape,eight)
  stride:u64 = call(s,source) {"function":"rankn_roll228_flat_stride"}
  stored_stride:u64 = call(s,strides,stride) {"function":"putw"}
  jump b_descriptor(s,source,axis,start,flat,rank,count,format,geometry,hold)
block b_shape(s:mutbuf,source:u64,axis:u64,start:u64,flat:u64,rank:u64,count:u64,format:u64,geometry:u64,hold:u64,shape:u64)
  original:u64 = call(s,source) {"function":"rankn_shape_base"}
  eight:u64 = const() {"value":8}
  bytes:u64 = int.mul.wrap(rank,eight)
  copied:u64 = call(s,original,shape,bytes) {"function":"rankn_copy_same_buffer_bytes"}
  strides:u64 = int.add.wrap(shape,bytes)
  written:u64 = call(s,rank,shape,strides,format) {"function":"rankn_roll228_layout"}
  zero:u64 = const() {"value":0}
  success:bool = compare.ne(written,zero)
  branch success b_descriptor(s,source,axis,start,flat,rank,count,format,geometry,hold) b_zero()
block b_descriptor(s:mutbuf,source:u64,axis:u64,start:u64,flat:u64,rank:u64,count:u64,format:u64,geometry:u64,hold:u64)
  dtype:u64 = call(s,source) {"function":"tensor_dtype"}
  zero:u64 = const() {"value":0}
  output:u64 = call(s,dtype,rank,count,count,zero,geometry,hold,zero) {"function":"rankn_make_descriptor"}
  made:bool = compare.ne(output,zero)
  branch made b_empty(s,source,output,axis,start,flat,count,format) b_zero()
block b_empty(s:mutbuf,source:u64,output:u64,axis:u64,start:u64,flat:u64,count:u64,format:u64)
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(count,zero)
  branch empty b_validate(s,output) b_fill(s,source,output,axis,start,flat,format)
block b_fill(s:mutbuf,source:u64,output:u64,axis:u64,start:u64,flat:u64,format:u64)
  raw:u64 = call(s,source,axis,start,flat,format) {"function":"rankn_roll228_rawbool"}
  filled:u64 = call(s,source,output,axis,start,flat,raw) {"function":"rankn_roll228_fill"}
  one:u64 = const() {"value":1}
  success:bool = compare.eq(filled,one)
  branch success b_validate(s,output) b_zero()
block b_validate(s:mutbuf,output:u64)
  valid:u64 = call(s,output) {"function":"rankn_descriptor_valid"}
  one:u64 = const() {"value":1}
  success:bool = compare.eq(valid,one)
  branch success b_done(output) b_error(s)
block b_done(output:u64)
  ret(output)
block b_error(s:mutbuf)
  status:u64 = const() {"value":9}
  refused:u64 = call(s,status) {"function":"terror"}
  ret(refused)
block b_zero()
  zero:u64 = const() {"value":0}
  ret(zero)
''')

add("drop", "s:mutbuf,node:u64", '''
block b_start(s:mutbuf,node:u64)
  pointer:u64 = call(s,node) {"function":"dptr"}
  field:u64 = const() {"value":192}
  at:u64 = int.add.wrap(pointer,field)
  handle:u64 = call(s,at) {"function":"getw"}
  dropped:u64 = call(s,handle) {"function":"rankn_drop_tensor"}
  zero:u64 = const() {"value":0}
  status:u64 = call(s,zero) {"function":"getw"}
  success:bool = compare.eq(status,zero)
  one:u64 = const() {"value":1}
  result:u64 = select(success,one,zero)
  ret(result)
''')

add("wrap", "s:mutbuf,source:u64,root:u64", '''
block b_start(s:mutbuf,source:u64,root:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  rank:u64 = call(s,pointer) {"function":"getw"}
  header:u64 = const() {"value":64}
  axis_bytes:u64 = const() {"value":16}
  arrays:u64 = int.mul.wrap(rank,axis_bytes)
  bytes:u64 = int.add.wrap(header,arrays)
  geometry:u64 = call(s,bytes) {"function":"alloc"}
  zero:u64 = const() {"value":0}
  status:u64 = call(s,zero) {"function":"getw"}
  ready:bool = compare.eq(status,zero)
  branch ready b_shape(s,source,root,rank,geometry) b_zero()
block b_shape(s:mutbuf,source:u64,root:u64,rank:u64,geometry:u64)
  field:u64 = const() {"value":80}
  hold:u64 = call(s,field) {"function":"getw"}
  original:u64 = call(s,source) {"function":"rankn_shape_base"}
  header:u64 = const() {"value":64}
  shape:u64 = int.add.wrap(geometry,header)
  width:u64 = const() {"value":8}
  bytes:u64 = int.mul.wrap(rank,width)
  copied:u64 = call(s,original,shape,bytes) {"function":"rankn_copy_same_buffer_bytes"}
  strides:u64 = int.add.wrap(shape,bytes)
  one:u64 = const() {"value":1}
  rank1:bool = compare.eq(rank,one)
  branch rank1 b_rank1(s,source,root,rank,geometry,hold,strides) b_contiguous(s,root,rank,geometry,hold,shape,strides)
block b_rank1(s:mutbuf,source:u64,root:u64,rank:u64,geometry:u64,hold:u64,strides:u64)
  stride:u64 = call(s,source) {"function":"rankn_roll228_flat_stride"}
  written:u64 = call(s,strides,stride) {"function":"putw"}
  jump b_descriptor(s,root,rank,geometry,hold)
block b_contiguous(s:mutbuf,root:u64,rank:u64,geometry:u64,hold:u64,shape:u64,strides:u64)
  written:u64 = call(s,rank,shape,strides) {"function":"rankn_i64_binary_strides"}
  one:u64 = const() {"value":1}
  complete:bool = compare.eq(written,one)
  branch complete b_descriptor(s,root,rank,geometry,hold) b_zero()
block b_descriptor(s:mutbuf,root:u64,rank:u64,geometry:u64,hold:u64)
  output:u64 = call(s,root,rank,geometry,hold) {"function":"rankn_shape_views_descriptor"}
  zero:u64 = const() {"value":0}
  made:bool = compare.ne(output,zero)
  branch made b_release(s,root,output) b_zero()
block b_release(s:mutbuf,root:u64,output:u64)
  released:u64 = call(s,root) {"function":"rankn_roll228_drop"}
  one:u64 = const() {"value":1}
  complete:bool = compare.eq(released,one)
  branch complete b_done(output) b_zero()
block b_done(output:u64)
  ret(output)
block b_zero()
  zero:u64 = const() {"value":0}
  ret(zero)
''')


add("admit", "r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,ndims:u64", '''
block b_start(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,ndims:u64)
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  nonempty:bool = compare.ne(nshifts,zero)
  same:bool = compare.eq(nshifts,ndims)
  no_dims:bool = compare.eq(ndims,zero)
  single:bool = compare.eq(nshifts,one)
  flat:bool = bool.and(no_dims,single)
  cardinality:bool = bool.or(same,flat)
  valid:bool = bool.and(nonempty,cardinality)
  branch valid b_work(r,s,source,payload,nshifts,ndims) b_error(s)
block b_work(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,ndims:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  width:u64 = const() {"value":8}
  at:u64 = int.add.wrap(pointer,width)
  count:u64 = call(s,at) {"function":"getw"}
  maximum:u64 = const() {"value":16777216}
  limit:u64 = int.div.checked(maximum,nshifts)
  bounded:bool = compare.le(count,limit)
  branch bounded b_choose(r,s,source,payload,nshifts,ndims,count) b_error(s)
block b_choose(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,ndims:u64,count:u64)
  zero:u64 = const() {"value":0}
  flat:bool = compare.eq(ndims,zero)
  branch flat b_flat(r,s,source,payload,count) b_empty(r,s,source,payload,nshifts,count)
block b_flat(r:readbuf,s:mutbuf,source:u64,payload:u64,count:u64)
  maximum:u64 = const() {"value":262144}
  bounded:bool = compare.le(count,maximum)
  branch bounded b_shape(r,s,source,payload,count) b_error(s)
block b_shape(r:readbuf,s:mutbuf,source:u64,payload:u64,count:u64)
  valid:u64 = call(s,source) {"function":"rankn_roll228_shape_admit"}
  one:u64 = const() {"value":1}
  admitted:bool = compare.eq(valid,one)
  branch admitted b_flat_shift(r,s,payload,count) b_zero()
block b_flat_shift(r:readbuf,s:mutbuf,payload:u64,count:u64)
  shift:u64 = call(r,payload) {"function":"getr"}
  encoded:u64 = call(s,count,shift) {"function":"rankn_roll228_start"}
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(encoded,zero)
  branch valid b_yes() b_zero()
block b_empty(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,count:u64)
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(count,zero)
  branch empty b_yes() b_loop(r,s,source,payload,nshifts,zero)
block b_loop(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64)
  more:bool = compare.lt(index,nshifts)
  branch more b_read(r,s,source,payload,nshifts,index) b_yes()
block b_read(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64)
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(index,width)
  shift_at:u64 = int.add.wrap(payload,delta)
  shift:u64 = call(r,shift_at) {"function":"getr"}
  shift_bytes:u64 = int.mul.wrap(nshifts,width)
  dim_at:u64 = int.add.wrap(shift_at,shift_bytes)
  dimension:u64 = call(r,dim_at) {"function":"getr"}
  encoded:u64 = call(s,source,dimension) {"function":"rankn_roll228_axis"}
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(encoded,zero)
  branch valid b_extent(r,s,source,payload,nshifts,index,shift,encoded) b_zero()
block b_extent(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64,shift:u64,encoded:u64)
  one:u64 = const() {"value":1}
  axis:u64 = int.sub.wrap(encoded,one)
  shape:u64 = call(s,source) {"function":"rankn_shape_base"}
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(axis,width)
  at:u64 = int.add.wrap(shape,delta)
  extent:u64 = call(s,at) {"function":"getw"}
  start:u64 = call(s,extent,shift) {"function":"rankn_roll228_start"}
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(start,zero)
  next:u64 = int.add.wrap(index,one)
  branch valid b_loop(r,s,source,payload,nshifts,next) b_zero()
block b_yes()
  one:u64 = const() {"value":1}
  ret(one)
block b_error(s:mutbuf)
  status:u64 = const() {"value":7}
  refused:u64 = call(s,status) {"function":"terror"}
  ret(refused)
block b_zero()
  zero:u64 = const() {"value":0}
  ret(zero)
''')

add("wire_single", "r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64", '''
block b_start(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64)
  pointer:u64 = call(s,source) {"function":"dptr"}
  width:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(pointer,width)
  count:u64 = call(s,count_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(count,zero)
  branch empty b_empty(s,source) b_read(r,s,source,payload,nshifts,index)
block b_empty(s:mutbuf,source:u64)
  zero:u64 = const() {"value":0}
  output:u64 = call(s,source,zero,zero,zero) {"function":"rankn_roll228_single"}
  ret(output)
block b_read(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64)
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(index,width)
  shift_at:u64 = int.add.wrap(payload,delta)
  shift:u64 = call(r,shift_at) {"function":"getr"}
  shift_bytes:u64 = int.mul.wrap(nshifts,width)
  dim_at:u64 = int.add.wrap(shift_at,shift_bytes)
  dimension:u64 = call(r,dim_at) {"function":"getr"}
  encoded:u64 = call(s,source,dimension) {"function":"rankn_roll228_axis"}
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(encoded,zero)
  branch valid b_extent(s,source,shift,encoded) b_zero()
block b_extent(s:mutbuf,source:u64,shift:u64,encoded:u64)
  one:u64 = const() {"value":1}
  axis:u64 = int.sub.wrap(encoded,one)
  shape:u64 = call(s,source) {"function":"rankn_shape_base"}
  width:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(axis,width)
  at:u64 = int.add.wrap(shape,delta)
  extent:u64 = call(s,at) {"function":"getw"}
  encoded_start:u64 = call(s,extent,shift) {"function":"rankn_roll228_start"}
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(encoded_start,zero)
  branch valid b_copy(s,source,axis,encoded_start) b_zero()
block b_copy(s:mutbuf,source:u64,axis:u64,encoded:u64)
  one:u64 = const() {"value":1}
  start:u64 = int.sub.wrap(encoded,one)
  zero:u64 = const() {"value":0}
  output:u64 = call(s,source,axis,start,zero) {"function":"rankn_roll228_single"}
  ret(output)
block b_zero()
  zero:u64 = const() {"value":0}
  ret(zero)
''')

add("tensor", "r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,ndims:u64", '''
block b_start(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,ndims:u64)
  admitted:u64 = call(r,s,source,payload,nshifts,ndims) {"function":"rankn_roll228_admit"}
  one:u64 = const() {"value":1}
  allowed:bool = compare.eq(admitted,one)
  branch allowed b_choose(r,s,source,payload,nshifts,ndims) b_zero()
block b_choose(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,ndims:u64)
  zero:u64 = const() {"value":0}
  flat:bool = compare.eq(ndims,zero)
  branch flat b_flat(r,s,source,payload) b_loop(r,s,source,payload,nshifts,zero,source)
block b_flat(r:readbuf,s:mutbuf,source:u64,payload:u64)
  shift:u64 = call(r,payload) {"function":"getr"}
  pointer:u64 = call(s,source) {"function":"dptr"}
  width:u64 = const() {"value":8}
  at:u64 = int.add.wrap(pointer,width)
  count:u64 = call(s,at) {"function":"getw"}
  encoded:u64 = call(s,count,shift) {"function":"rankn_roll228_start"}
  one:u64 = const() {"value":1}
  start:u64 = int.sub.wrap(encoded,one)
  zero:u64 = const() {"value":0}
  root:u64 = call(s,source,zero,start,one) {"function":"rankn_roll228_single"}
  made:bool = compare.ne(root,zero)
  branch made b_wrap(s,source,root) b_zero()
block b_wrap(s:mutbuf,source:u64,root:u64)
  output:u64 = call(s,source,root) {"function":"rankn_roll228_wrap"}
  ret(output)
block b_loop(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64,current:u64)
  more:bool = compare.lt(index,nshifts)
  branch more b_copy(r,s,source,payload,nshifts,index,current) b_done(current)
block b_copy(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64,current:u64)
  output:u64 = call(r,s,current,payload,nshifts,index) {"function":"rankn_roll228_wire_single"}
  zero:u64 = const() {"value":0}
  made:bool = compare.ne(output,zero)
  branch made b_release_gate(r,s,source,payload,nshifts,index,current,output) b_zero()
block b_release_gate(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64,current:u64,output:u64)
  intermediate:bool = compare.ne(current,source)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(index,one)
  branch intermediate b_release(r,s,source,payload,nshifts,next,current,output) b_loop(r,s,source,payload,nshifts,next,output)
block b_release(r:readbuf,s:mutbuf,source:u64,payload:u64,nshifts:u64,index:u64,current:u64,output:u64)
  released:u64 = call(s,current) {"function":"rankn_roll228_drop"}
  one:u64 = const() {"value":1}
  complete:bool = compare.eq(released,one)
  branch complete b_loop(r,s,source,payload,nshifts,index,output) b_zero()
block b_done(output:u64)
  ret(output)
block b_zero()
  zero:u64 = const() {"value":0}
  ret(zero)
''')


add("command", "r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64", '''
block b_start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  field8:u64 = const() {"value":8}
  version_at:u64 = int.add.wrap(rec,field8)
  version:u64 = call(r,version_at) {"function":"getr"}
  field16:u64 = const() {"value":16}
  action_at:u64 = int.add.wrap(rec,field16)
  action:u64 = call(r,action_at) {"function":"getr"}
  one:u64 = const() {"value":1}
  version_ok:bool = compare.eq(version,one)
  action_ok:bool = compare.eq(action,one)
  header_ok:bool = bool.and(version_ok,action_ok)
  field56:u64 = const() {"value":56}
  unused_at:u64 = int.add.wrap(rec,field56)
  unused:u64 = call(r,unused_at) {"function":"getr"}
  zero:u64 = const() {"value":0}
  reserved_ok:bool = compare.eq(unused,zero)
  valid:bool = bool.and(header_ok,reserved_ok)
  branch valid b_arguments(r,o,s,rec,at,floor) b_error(s,o,at)
block b_arguments(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  field24:u64 = const() {"value":24}
  handle_at:u64 = int.add.wrap(rec,field24)
  handle:u64 = call(r,handle_at) {"function":"getr"}
  field32:u64 = const() {"value":32}
  payload_at:u64 = int.add.wrap(rec,field32)
  payload:u64 = call(r,payload_at) {"function":"getr"}
  field40:u64 = const() {"value":40}
  shifts_at:u64 = int.add.wrap(rec,field40)
  nshifts:u64 = call(r,shifts_at) {"function":"getr"}
  field48:u64 = const() {"value":48}
  dims_at:u64 = int.add.wrap(rec,field48)
  ndims:u64 = call(r,dims_at) {"function":"getr"}
  maximum:u64 = const() {"value":64}
  shifts_ok:bool = compare.le(nshifts,maximum)
  dims_ok:bool = compare.le(ndims,maximum)
  counts_ok:bool = bool.and(shifts_ok,dims_ok)
  branch counts_ok b_range(r,o,s,at,floor,handle,payload,nshifts,ndims) b_error(s,o,at)
block b_range(r:readbuf,o:mutbuf,s:mutbuf,at:u64,floor:u64,handle:u64,payload:u64,nshifts:u64,ndims:u64)
  size:usize = buffer.len(r)
  total:u64 = int.cast(size) {"mode":"wrap"}
  seven:u64 = const() {"value":7}
  alignment:u64 = bit.and(payload,seven)
  zero:u64 = const() {"value":0}
  aligned:bool = compare.eq(alignment,zero)
  after_records:bool = compare.ge(payload,floor)
  before_end:bool = compare.le(payload,total)
  low:bool = bool.and(aligned,after_records)
  valid:bool = bool.and(low,before_end)
  branch valid b_extent(r,o,s,at,handle,payload,nshifts,ndims,total) b_error(s,o,at)
block b_extent(r:readbuf,o:mutbuf,s:mutbuf,at:u64,handle:u64,payload:u64,nshifts:u64,ndims:u64,total:u64)
  count:u64 = int.add.wrap(nshifts,ndims)
  width:u64 = const() {"value":8}
  bytes:u64 = int.mul.wrap(count,width)
  remaining:u64 = int.sub.wrap(total,payload)
  valid:bool = compare.le(bytes,remaining)
  branch valid b_lookup(r,o,s,at,handle,payload,nshifts,ndims) b_error(s,o,at)
block b_lookup(r:readbuf,o:mutbuf,s:mutbuf,at:u64,handle:u64,payload:u64,nshifts:u64,ndims:u64)
  field:u64 = const() {"value":8}
  startnode:u64 = call(s,field) {"function":"getw"}
  source:u64 = call(s,handle) {"function":"rankn_expand225_lookup"}
  zero:u64 = const() {"value":0}
  found:bool = compare.ne(source,zero)
  branch found b_tensor(r,o,s,at,source,payload,nshifts,ndims,startnode) b_failed(s,o,at)
block b_tensor(r:readbuf,o:mutbuf,s:mutbuf,at:u64,source:u64,payload:u64,nshifts:u64,ndims:u64,startnode:u64)
  output:u64 = call(r,s,source,payload,nshifts,ndims) {"function":"rankn_roll228_tensor"}
  handle:u64 = call(s,output,startnode) {"function":"rankn_created_result"}
  zero:u64 = const() {"value":0}
  end:u64 = call(s,o,at,handle,zero) {"function":"rankn_roll228_emit"}
  ret(end)
block b_error(s:mutbuf,o:mutbuf,at:u64)
  status:u64 = const() {"value":7}
  refused:u64 = call(s,status) {"function":"terror"}
  jump b_failed(s,o,at)
block b_failed(s:mutbuf,o:mutbuf,at:u64)
  zero:u64 = const() {"value":0}
  end:u64 = call(s,o,at,zero,zero) {"function":"rankn_roll228_emit"}
  ret(end)
''')

add("emit", "s:mutbuf,o:mutbuf,at:u64,result:u64,payload:u64", '''
block b_start(s:mutbuf,o:mutbuf,at:u64,result:u64,payload:u64)
  zero:u64 = const() {"value":0}
  status:u64 = call(s,zero) {"function":"getw"}
  failed:bool = compare.ne(status,zero)
  value:u64 = select(failed,zero,result)
  length:u64 = select(failed,zero,payload)
  opcode:u64 = const() {"value":228}
  opcode_written:u64 = call(o,at,opcode) {"function":"putw"}
  eight:u64 = const() {"value":8}
  status_at:u64 = int.add.wrap(at,eight)
  status_written:u64 = call(o,status_at,status) {"function":"putw"}
  sixteen:u64 = const() {"value":16}
  result_at:u64 = int.add.wrap(at,sixteen)
  result_written:u64 = call(o,result_at,value) {"function":"putw"}
  twenty_four:u64 = const() {"value":24}
  length_at:u64 = int.add.wrap(at,twenty_four)
  length_written:u64 = call(o,length_at,length) {"function":"putw"}
  header:u64 = const() {"value":32}
  body:u64 = int.add.wrap(at,header)
  end:u64 = int.add.wrap(body,length)
  ret(end)
''')

ROUTER = '''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  selected_opcode:u64 = const() {"value":228}
  selected:bool = compare.eq(opcode,selected_opcode)
  branch selected roll(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block roll(ro_r:readbuf,ro_o:mutbuf,ro_s:mutbuf,ro_rec:u64,ro_at:u64,ro_floor:u64)
  result:u64 = call(ro_r,ro_o,ro_s,ro_rec,ro_at,ro_floor) {"function":"rankn_roll228_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  old_result:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"rankn_roll228_previous_command"}
  ret(old_result)
end
'''


def write():
    here = Path(__file__).resolve().parent
    for name, source in FUNCTIONS.items():
        (here / (name + ".hepta")).write_text(source)
    (here / "command.hepta").write_text(ROUTER)


if __name__ == "__main__":
    write()
