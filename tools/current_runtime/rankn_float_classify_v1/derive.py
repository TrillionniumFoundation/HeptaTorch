"""Derive checked unary plumbing; scalar classification executes only in HIA."""

SUFFIXES = ("emit_response", "command", "tensor", "fill", "value", "layout")
ADDED = ("rankn_float_classify_previous_command", "rankn_float_classify_scalar_layout",
         "rankn_float_classify_scalar_compare", "rankn_float_classify_scalar_permutation", *(
    "rankn_" + dtype + "_classify_" + suffix
    for dtype in ("f32", "f64") for suffix in SUFFIXES
))


def once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("one complete classification specialization site: " + repr(old))
    return raw.replace(old, new, 1)


def value(dtype):
    sign = 1 << (31 if dtype == "f32" else 63)
    infinity = 0x7f800000 if dtype == "f32" else 0x7ff0000000000000
    return f'''fn rankn_{dtype}_classify_value(action:u64,word:u64) -> (u64) effects(read,write,trap) entry(start)
block start(action:u64,word:u64)
  zero:u64 = const() {{"value":0}}
  one:u64 = const() {{"value":1}}
  two:u64 = const() {{"value":2}}
  three:u64 = const() {{"value":3}}
  four:u64 = const() {{"value":4}}
  five:u64 = const() {{"value":5}}
  sign_mask:u64 = const() {{"value":{sign}}}
  magnitude_mask:u64 = const() {{"value":{sign - 1}}}
  infinity:u64 = const() {{"value":{infinity}}}
  negative_infinity:u64 = const() {{"value":{infinity | sign}}}
  magnitude:u64 = bit.and(word,magnitude_mask)
  sign:u64 = bit.and(word,sign_mask)
  nan_test:bool = compare.gt(magnitude,infinity)
  infinity_test:bool = compare.eq(magnitude,infinity)
  finite_test:bool = compare.lt(magnitude,infinity)
  sign_test:bool = compare.ne(sign,zero)
  positive_test:bool = compare.eq(word,infinity)
  negative_test:bool = compare.eq(word,negative_infinity)
  nan_value:u64 = select(nan_test,one,zero)
  infinity_value:u64 = select(infinity_test,one,zero)
  finite_value:u64 = select(finite_test,one,zero)
  sign_value:u64 = select(sign_test,one,zero)
  positive_value:u64 = select(positive_test,one,zero)
  negative_value:u64 = select(negative_test,one,zero)
  action_one:bool = compare.eq(action,one)
  action_two:bool = compare.eq(action,two)
  action_three:bool = compare.eq(action,three)
  action_four:bool = compare.eq(action,four)
  action_five:bool = compare.eq(action,five)
  selected_five:u64 = select(action_five,positive_value,negative_value)
  selected_four:u64 = select(action_four,sign_value,selected_five)
  selected_three:u64 = select(action_three,finite_value,selected_four)
  selected_two:u64 = select(action_two,infinity_value,selected_three)
  result:u64 = select(action_one,nan_value,selected_two)
  ret(result)
end
'''.encode()


def specialize(original):
    result = {ADDED[0]: once(original["command"], b"fn command(",
                           b"fn rankn_float_classify_previous_command(")}
    result[ADDED[1]] = scalar_layout()
    comparator = original["rankn_f32_binary_operand_compare"]
    start = comparator.index(b"  zero:u64 =")
    result[ADDED[2]] = b'''fn rankn_float_classify_scalar_compare(s:mutbuf,input_strides:u64,element_width:u64,rank:u64,shape:u64,first:u64,second:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,input_strides:u64,element_width:u64,rank:u64,shape:u64,first:u64,second:u64)
  word_width:u64 = const() {"value":8}
  first_delta:u64 = int.mul.wrap(first,word_width)
  second_delta:u64 = int.mul.wrap(second,word_width)
  first_at:u64 = int.add.wrap(input_strides,first_delta)
  second_at:u64 = int.add.wrap(input_strides,second_delta)
  first_elements:u64 = call(s,first_at) {"function":"getw"}
  second_elements:u64 = call(s,second_at) {"function":"getw"}
  left:u64 = int.mul.wrap(first_elements,element_width)
  right:u64 = int.mul.wrap(second_elements,element_width)
''' + comparator[start:]
    # SSA identifiers are unique across the complete HIA function.
    result[ADDED[2]] = result[ADDED[2]].replace(b"first_delta", b"scalar_first_delta").replace(
        b"second_delta", b"scalar_second_delta").replace(b"first_at", b"scalar_first_at").replace(
        b"second_at", b"scalar_second_at")
    # The inherited tie block needs separate names from the added entry loads.
    tie = result[ADDED[2]].index(b"block tie(")
    result[ADDED[2]] = result[ADDED[2]][:tie] + result[ADDED[2]][tie:].replace(b"scalar_first_", b"tie_first_").replace(b"scalar_second_", b"tie_second_")
    permutation = original["rankn_f32_binary_permutation"].replace(
        b"rankn_f32_binary_permutation", b"rankn_float_classify_scalar_permutation")
    result[ADDED[3]] = once(permutation, b'"function":"rankn_f32_binary_compare"',
                          b'"function":"rankn_float_classify_scalar_compare"')
    for dtype, opcode, prior in (("f32", 173, 169), ("f64", 174, 170)):
        unary = "rankn_" + dtype + "_unary_"
        prefix = "rankn_" + dtype + "_classify_"
        for suffix in SUFFIXES:
            name = prefix + suffix
            if suffix == "value":
                raw = value(dtype)
            elif suffix == "layout":
                raw = layout(dtype)
            elif suffix == "tensor":
                compare = "rankn_" + dtype + "_compare_"
                raw = once(original[compare + "tensor"], ("fn " + compare + "tensor(").encode(),
                           ("fn " + name + "(").encode())
                raw = once(raw, ('"function":"' + compare + 'fill"').encode(),
                           ('"function":"' + prefix + 'fill"').encode())
                raw = once(raw, ('call(st_s,st_left,st_right,st_rank,st_shape,output_strides) {"function":"' + compare + 'layout"}').encode(),
                           ('call(st_s,st_left,st_right,st_rank,st_shape,output_strides,st_action) {"function":"' + prefix + 'layout"}').encode())
            else:
                raw = original[unary + suffix].replace(unary.encode(), prefix.encode())
                if suffix == "emit_response":
                    raw = once(raw, ('const() {"value":' + str(prior) + '}').encode(),
                               ('const() {"value":' + str(opcode) + '}').encode())
                elif suffix == "command":
                    raw = once(raw, b'ac_three:u64 = const() {"value":3}', b'ac_six:u64 = const() {"value":6}')
                    raw = once(raw, b'compare.le(operation,ac_three)', b'compare.le(operation,ac_six)')
                elif suffix == "fill":
                    raw = once(raw, ('"function":"rankn_' + dtype + '_binary_store"').encode(),
                               b'"function":"rankn_i64_compare_store"')
            result[name] = raw
    return result


def dispatch(original):
    raw = original["command"].replace(b"_compare_", b"_classify_")
    raw = once(raw, b'const() {"value":171}', b'const() {"value":173}')
    return once(raw, b'const() {"value":172}', b'const() {"value":174}')


def layout(dtype):
    width = 4 if dtype == "f32" else 8
    return f'''fn rankn_{dtype}_classify_layout(s:mutbuf,left:u64,right:u64,rank:u64,shape:u64,strides:u64,action:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,left:u64,right:u64,rank:u64,shape:u64,strides:u64,action:u64)
  two:u64 = const() {{"value":2}}
  isinf:bool = compare.eq(action,two)
  branch isinf absolute(s,left,right,rank,shape,strides) ordinary(s,left,right,rank,shape,strides)
block ordinary(or_s:mutbuf,or_left:u64,or_right:u64,or_rank:u64,or_shape:u64,or_strides:u64)
  regular:u64 = call(or_s,or_left,or_right,or_rank,or_shape,or_strides) {{"function":"rankn_{dtype}_compare_layout"}}
  ret(regular)
block absolute(ab_s:mutbuf,ab_left:u64,ab_right:u64,ab_rank:u64,ab_shape:u64,ab_strides:u64)
  absolute_strides:u64 = call(ab_s,ab_left,ab_right,ab_rank,ab_shape,ab_strides) {{"function":"rankn_{dtype}_binary_layout"}}
  zero:u64 = const() {{"value":0}}
  valid:bool = compare.ne(absolute_strides,zero)
  branch valid scalar(ab_s,ab_rank,ab_shape,ab_strides) failed()
block scalar(sc_s:mutbuf,sc_rank:u64,sc_shape:u64,sc_strides:u64)
  element_width:u64 = const() {{"value":{width}}}
  planned:u64 = call(sc_s,sc_rank,sc_shape,sc_strides,element_width) {{"function":"rankn_float_classify_scalar_layout"}}
  ret(planned)
block failed()
  failure:u64 = const() {{"value":0}}
  ret(failure)
end
'''.encode()


def scalar_layout():
    return b'''fn rankn_float_classify_scalar_layout(s:mutbuf,rank:u64,shape:u64,strides:u64,width:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,rank:u64,shape:u64,strides:u64,width:u64)
  scalar_zero:u64 = const() {"value":0}
  scalar_rank:bool = compare.eq(rank,scalar_zero)
  branch scalar_rank done() allocate(s,rank,shape,strides,width)
block allocate(al_s:mutbuf,al_rank:u64,al_shape:u64,al_strides:u64,al_width:u64)
  word_width:u64 = const() {"value":8}
  bytes:u64 = int.mul.wrap(al_rank,word_width)
  permutation:u64 = call(al_s,bytes) {"function":"alloc"}
  zero:u64 = const() {"value":0}
  error:u64 = call(al_s,zero) {"function":"getw"}
  allocated:bool = compare.eq(error,zero)
  branch allocated sort(al_s,al_rank,al_shape,al_strides,al_width,permutation) failed(al_s)
block sort(so_s:mutbuf,so_rank:u64,so_shape:u64,so_strides:u64,so_width:u64,so_perm:u64)
  hold_field:u64 = const() {"value":80}
  hold:u64 = call(so_s,hold_field) {"function":"getw"}
  sorted:u64 = call(so_s,so_strides,so_width,so_rank,so_shape,so_perm) {"function":"rankn_float_classify_scalar_permutation"}
  so_zero:u64 = const() {"value":0}
  ready:bool = compare.ne(sorted,so_zero)
  branch ready write(so_s,so_rank,so_shape,so_strides,so_perm,hold) failed(so_s)
block write(wr_s:mutbuf,wr_rank:u64,wr_shape:u64,wr_strides:u64,wr_perm:u64,wr_hold:u64)
  written:u64 = call(wr_s,wr_rank,wr_shape,wr_strides,wr_perm) {"function":"rankn_i64_compare_permuted_strides"}
  wr_zero:u64 = const() {"value":0}
  complete:bool = compare.ne(written,wr_zero)
  branch complete release(wr_s,wr_hold) failed(wr_s)
block release(re_s:mutbuf,re_hold:u64)
  released:u64 = call(re_s,re_hold) {"function":"hold_release"}
  re_zero:u64 = const() {"value":0}
  no_error:u64 = call(re_s,re_zero) {"function":"getw"}
  dropped:bool = compare.ne(released,re_zero)
  clean:bool = compare.eq(no_error,re_zero)
  success:bool = bool.and(dropped,clean)
  branch success done() failed(re_s)
block done()
  one:u64 = const() {"value":1}
  ret(one)
block failed(fa_s:mutbuf)
  fa_zero:u64 = const() {"value":0}
  existing:u64 = call(fa_s,fa_zero) {"function":"getw"}
  unreported:bool = compare.eq(existing,fa_zero)
  branch unreported corrupt(fa_s) zero_result()
block corrupt(cr_s:mutbuf)
  corrupt_code:u64 = const() {"value":9}
  refused:u64 = call(cr_s,corrupt_code) {"function":"terror"}
  ret(refused)
block zero_result()
  absent:u64 = const() {"value":0}
  ret(absent)
end
'''
