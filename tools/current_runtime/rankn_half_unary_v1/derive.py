"""Exact inherited unary plumbing plus explicit two-byte CPU NaN-path semantics."""
import re
SUFFIXES=("value","fill","tensor","command","emit_response")
ADDED=("rankn_half_unary_previous_command","rankn_half_unary_store",
       "rankn_half_unary_vector_span","rankn_half_unary_scalar",
       *("rankn_"+d+"_unary_"+s for d in ("f16","bf16") for s in SUFFIXES))
SPAN="fn rankn_half_unary_vector_span(s:mutbuf,source:u64,output:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,source:u64,output:u64)\n  p:u64 = call(s,output) {\"function\":\"dptr\"}\n  rank:u64 = call(s,p) {\"function\":\"getw\"}\n  shape:u64 = call(s,output) {\"function\":\"rankn_shape_base\"}\n  source_strides:u64 = call(s,source) {\"function\":\"rankn_stride_base\"}\n  output_strides:u64 = call(s,output) {\"function\":\"rankn_stride_base\"}\n  zero:u64 = const() {\"value\":0}\n  one:u64 = const() {\"value\":1}\n  unset:u64 = const() {\"value\":2}\n  jump scan(s,rank,shape,source_strides,output_strides,one,unset,zero)\nblock scan(sc_s:mutbuf,sc_rank:u64,sc_shape:u64,sc_source_strides:u64,sc_output_strides:u64,sc_span:u64,sc_inner:u64,sc_axis:u64)\n  more:bool = compare.lt(sc_axis,sc_rank)\n  branch more axis(sc_s,sc_rank,sc_shape,sc_source_strides,sc_output_strides,sc_span,sc_inner,sc_axis) done(sc_span)\nblock axis(ax_s:mutbuf,ax_rank:u64,ax_shape:u64,ax_source_strides:u64,ax_output_strides:u64,ax_span:u64,ax_inner:u64,ax_axis:u64)\n  width:u64 = const() {\"value\":8}\n  delta:u64 = int.mul.wrap(ax_axis,width)\n  shape_at:u64 = int.add.wrap(ax_shape,delta)\n  size:u64 = call(ax_s,shape_at) {\"function\":\"getw\"}\n  output_at:u64 = int.add.wrap(ax_output_strides,delta)\n  output_step:u64 = call(ax_s,output_at) {\"function\":\"getw\"}\n  ax_one:u64 = const() {\"value\":1}\n  active:bool = compare.gt(size,ax_one)\n  matching:bool = compare.eq(output_step,ax_span)\n  candidate:bool = bool.and(active,matching)\n  branch candidate source_step(ax_s,ax_rank,ax_shape,ax_source_strides,ax_output_strides,ax_span,ax_inner,delta,size) next_axis(ax_s,ax_rank,ax_shape,ax_source_strides,ax_output_strides,ax_span,ax_inner,ax_axis)\nblock next_axis(nx_s:mutbuf,nx_rank:u64,nx_shape:u64,nx_source_strides:u64,nx_output_strides:u64,nx_span:u64,nx_inner:u64,nx_axis:u64)\n  nx_one:u64 = const() {\"value\":1}\n  next:u64 = int.add.wrap(nx_axis,nx_one)\n  jump scan(nx_s,nx_rank,nx_shape,nx_source_strides,nx_output_strides,nx_span,nx_inner,next)\nblock source_step(ss_s:mutbuf,ss_rank:u64,ss_shape:u64,ss_source_strides:u64,ss_output_strides:u64,ss_span:u64,ss_inner:u64,ss_delta:u64,ss_size:u64)\n  source_at:u64 = int.add.wrap(ss_source_strides,ss_delta)\n  input_step:u64 = call(ss_s,source_at) {\"function\":\"getw\"}\n  ss_unset:u64 = const() {\"value\":2}\n  first:bool = compare.eq(ss_inner,ss_unset)\n  branch first first_axis(ss_s,ss_rank,ss_shape,ss_source_strides,ss_output_strides,ss_span,ss_size,input_step) merge_axis(ss_s,ss_rank,ss_shape,ss_source_strides,ss_output_strides,ss_span,ss_inner,ss_size,input_step)\nblock first_axis(fi_s:mutbuf,fi_rank:u64,fi_shape:u64,fi_source_strides:u64,fi_output_strides:u64,fi_span:u64,fi_size:u64,fi_step:u64)\n  fi_one:u64 = const() {\"value\":1}\n  vectorizable:bool = compare.le(fi_step,fi_one)\n  branch vectorizable extend(fi_s,fi_rank,fi_shape,fi_source_strides,fi_output_strides,fi_span,fi_step,fi_size) scalar_only()\nblock merge_axis(me_s:mutbuf,me_rank:u64,me_shape:u64,me_source_strides:u64,me_output_strides:u64,me_span:u64,me_inner:u64,me_size:u64,me_step:u64)\n  expected:u64 = int.mul.wrap(me_span,me_inner)\n  coalesced:bool = compare.eq(me_step,expected)\n  branch coalesced extend(me_s,me_rank,me_shape,me_source_strides,me_output_strides,me_span,me_inner,me_size) done(me_span)\nblock extend(ex_s:mutbuf,ex_rank:u64,ex_shape:u64,ex_source_strides:u64,ex_output_strides:u64,ex_span:u64,ex_inner:u64,ex_size:u64)\n  extended:u64 = int.mul.wrap(ex_span,ex_size)\n  first_axis_index:u64 = const() {\"value\":0}\n  jump scan(ex_s,ex_rank,ex_shape,ex_source_strides,ex_output_strides,extended,ex_inner,first_axis_index)\nblock scalar_only()\n  no_vector:u64 = const() {\"value\":0}\n  ret(no_vector)\nblock done(done_span:u64)\n  ret(done_span)\nend\n"
SCALAR="fn rankn_half_unary_scalar(s:mutbuf,output:u64,index:u64,span:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,output:u64,index:u64,span:u64)\n  chunk:u64 = const() {\"value\":32}\n  has_vector:bool = compare.ge(span,chunk)\n  branch has_vector metadata(s,output,index,span) scalar()\nblock metadata(me_s:mutbuf,me_output:u64,me_index:u64,me_span:u64)\n  p:u64 = call(me_s,me_output) {\"function\":\"dptr\"}\n  rank:u64 = call(me_s,p) {\"function\":\"getw\"}\n  field:u64 = const() {\"value\":8}\n  count_at:u64 = int.add.wrap(p,field)\n  count:u64 = call(me_s,count_at) {\"function\":\"getw\"}\n  shape:u64 = call(me_s,me_output) {\"function\":\"rankn_shape_base\"}\n  strides:u64 = call(me_s,me_output) {\"function\":\"rankn_stride_base\"}\n  encoded:u64 = call(me_s,rank,shape,strides,me_index,count) {\"function\":\"rankn_checked_linear_offset\"}\n  zero:u64 = const() {\"value\":0}\n  valid:bool = compare.ne(encoded,zero)\n  branch valid position(encoded,me_span) corrupt(me_s)\nblock position(po_encoded:u64,po_span:u64)\n  one:u64 = const() {\"value\":1}\n  relative:u64 = int.sub.wrap(po_encoded,one)\n  quotient:u64 = int.div.checked(relative,po_span)\n  outer:u64 = int.mul.wrap(quotient,po_span)\n  inner:u64 = int.sub.wrap(relative,outer)\n  vector_chunk:u64 = const() {\"value\":32}\n  vector_groups:u64 = int.div.checked(po_span,vector_chunk)\n  boundary:u64 = int.mul.wrap(vector_groups,vector_chunk)\n  tail:bool = compare.ge(inner,boundary)\n  po_zero:u64 = const() {\"value\":0}\n  result:u64 = select(tail,one,po_zero)\n  ret(result)\nblock scalar()\n  scalar_result:u64 = const() {\"value\":1}\n  ret(scalar_result)\nblock corrupt(co_s:mutbuf)\n  error:u64 = const() {\"value\":9}\n  refused:u64 = call(co_s,error) {\"function\":\"terror\"}\n  invalid:u64 = const() {\"value\":2}\n  ret(invalid)\nend\n"
VALUE="fn rankn_@DTYPE@_unary_value(action:u64,word:u64,scalar:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(action:u64,word:u64,scalar:u64)\n  mask:u64 = const() {\"value\":32767}\n  magnitude:u64 = bit.and(word,mask)\n  infinity:u64 = const() {\"value\":@INF@}\n  is_nan:bool = compare.gt(magnitude,infinity)\n  sign_mask:u64 = const() {\"value\":32768}\n  sign_bit:u64 = bit.and(word,sign_mask)\n  three:u64 = const() {\"value\":3}\n  is_sign:bool = compare.eq(action,three)\n  branch is_sign signed_unit(magnitude,sign_bit,is_nan) arithmetic(action,word,scalar,magnitude,is_nan,sign_mask)\nblock signed_unit(su_magnitude:u64,su_sign:u64,su_nan:bool)\n  zero:u64 = const() {\"value\":0}\n  one_bits:u64 = const() {\"value\":@ONE@}\n  signed_one:u64 = bit.or(one_bits,su_sign)\n  is_zero:bool = compare.eq(su_magnitude,zero)\n  zero_result:bool = bool.or(is_zero,su_nan)\n  result:u64 = select(zero_result,zero,signed_one)\n  ret(result)\nblock arithmetic(ar_action:u64,ar_word:u64,ar_scalar:u64,ar_magnitude:u64,ar_nan:bool,ar_sign_mask:u64)\n  one:u64 = const() {\"value\":1}\n  negate:bool = compare.eq(ar_action,one)\n  negated:u64 = bit.xor(ar_word,ar_sign_mask)\n  raw_result:u64 = select(negate,negated,ar_magnitude)\n  ar_zero:u64 = const() {\"value\":0}\n  scalar_path:bool = compare.ne(ar_scalar,ar_zero)\n  convert_nan:bool = bool.and(ar_nan,scalar_path)\n  branch convert_nan scalar_nan(raw_result) raw(raw_result)\nblock scalar_nan(sn_raw:u64)\n@SCALAR_NAN@\n  ret(converted)\nblock raw(raw_word:u64)\n  ret(raw_word)\nend\n"
def once(b,a,z):
    assert b.count(a)==1,repr(a)
    return b.replace(a,z)
def symbols(b,m):
    return re.sub(rb"\b(?:"+b"|".join(re.escape(k.encode()) for k in m)+rb")\b",
                  lambda x:m[x[0].decode()].encode(),b)
def specialize(o):
    r={ADDED[0]:once(o["command"],b"fn command(",b"fn rankn_half_unary_previous_command("),
       "rankn_half_unary_vector_span":SPAN.encode(),"rankn_half_unary_scalar":SCALAR.encode()}
    r["rankn_half_unary_store"]=once(symbols(o["rankn_f32_binary_store"],
        {"rankn_f32_binary_store":"rankn_half_unary_store",
         "rankn_f32_binary_available":"rankn_half_compare_available"}),
        b'width:u64 = const() {"value":4}',b'width:u64 = const() {"value":2}')
    for dtype,code,opcode,inf,unit in (("f16",5,181,31744,15360),("bf16",6,182,32640,16256)):
        p="rankn_"+dtype+"_unary_"
        mapping={"rankn_f32_unary_"+s:p+s for s in SUFFIXES}
        mapping.update({"rankn_f32_binary_admit":"rankn_"+dtype+"_compare_admit",
                        "rankn_f32_binary_layout":"rankn_half_compare_binary_layout",
                        "rankn_f32_binary_available":"rankn_half_compare_available",
                        "rankn_f32_binary_store":"rankn_half_unary_store"})
        for suffix in SUFFIXES:
            b=symbols(o["rankn_f32_unary_"+suffix],mapping)
            if suffix=="value":
                quiet='  quiet:u64 = const() {"value":512}\n  converted:u64 = bit.or(sn_raw,quiet)' if dtype=="f16" else '  converted:u64 = const() {"value":32704}'
                b=VALUE.replace("@DTYPE@",dtype).replace("@INF@",str(inf)).replace("@ONE@",str(unit)).replace("@SCALAR_NAN@",quiet).encode()
            elif suffix=="tensor":
                b=once(b,b'dtype:u64 = const() {"value":0}',('dtype:u64 = const() {"value":%d}'%code).encode())
            elif suffix=="emit_response":
                b=once(b,b'const() {"value":169}',('const() {"value":%d}'%opcode).encode())
            elif suffix=="fill":
                b=once(b,b'width:u64 = const() {"value":4}',b'width:u64 = const() {"value":2}')
                b=once(b,b'  first:u64 = const() {"value":0}',b'  span:u64 = call(me_s,me_source,me_output) {"function":"rankn_half_unary_vector_span"}\n  first:u64 = const() {"value":0}')
                for old,new in (
                  (b",count,first)",b",count,first,span)"),
                  (b",lo_index:u64)",b",lo_index:u64,lo_span:u64)"),
                  (b",lo_count,lo_index)",b",lo_count,lo_index,lo_span)"),
                  (b",of_index:u64)",b",of_index:u64,of_span:u64)"),
                  (b",of_index,encoded)",b",of_index,encoded,of_span)"),
                  (b",el_encoded:u64)",b",el_encoded:u64,el_span:u64)")):
                    b=once(b,old,new)
                old=('  result:u64 = call(el_action,word) {"function":"'+p+'value"}\n'
                     '  stored:u64 = call(el_s,el_output,el_index,result) {"function":"rankn_half_unary_store"}\n'
                     '  el_zero:u64 = const() {"value":0}\n'
                     '  written:bool = compare.ne(stored,el_zero)\n'
                     '  next:u64 = int.add.wrap(el_index,one)\n'
                     '  branch written loop(el_s,el_output,el_action,el_available,el_rank,el_shape,el_strides,el_data,el_count,next) corrupt(el_s)\n').encode()
                new=('  scalar_code:u64 = call(el_s,el_output,el_index,el_span) {"function":"rankn_half_unary_scalar"}\n'
                     '  mode_valid:bool = compare.le(scalar_code,one)\n'
                     '  branch mode_valid compute(el_s,el_output,el_action,el_available,el_rank,el_shape,el_strides,el_data,el_count,el_index,el_span,word,scalar_code) corrupt(el_s)\n'
                     'block compute(cm_s:mutbuf,cm_output:u64,cm_action:u64,cm_available:u64,cm_rank:u64,cm_shape:u64,cm_strides:u64,cm_data:u64,cm_count:u64,cm_index:u64,cm_span:u64,cm_word:u64,cm_scalar:u64)\n'
                     '  result:u64 = call(cm_action,cm_word,cm_scalar) {"function":"'+p+'value"}\n'
                     '  stored:u64 = call(cm_s,cm_output,cm_index,result) {"function":"rankn_half_unary_store"}\n'
                     '  cm_zero:u64 = const() {"value":0}\n'
                     '  written:bool = compare.ne(stored,cm_zero)\n'
                     '  cm_one:u64 = const() {"value":1}\n'
                     '  next:u64 = int.add.wrap(cm_index,cm_one)\n'
                     '  branch written loop(cm_s,cm_output,cm_action,cm_available,cm_rank,cm_shape,cm_strides,cm_data,cm_count,next,cm_span) corrupt(cm_s)\n').encode()
                b=once(b,old,new)
            r[p+suffix]=b
    assert len(r)==14 and set(r)==set(ADDED)
    return r
def dispatch(o):
    b=symbols(o["command"],{"rankn_f16_classify_command":"rankn_f16_unary_command",
       "rankn_bf16_classify_command":"rankn_bf16_unary_command",
       "rankn_half_classify_previous_command":"rankn_half_unary_previous_command"})
    return once(once(b,b'const() {"value":179}',b'const() {"value":181}'),
                b'const() {"value":180}',b'const() {"value":182}')
