"""Reduce one PReLU block to the frozen 16-parameter ABI by readonly recomputation."""
import hashlib,json
ORIGINAL_SHA256="2b9f201b5657c970c95962aae1edfed10d0af69c305df7ffa12ee986715e923a"
CORRECTED_SHA256="25ae74e67387f9d12983658d9cfbf419c0cfad098f36c60fca47ee7a107f3258"
REPLACEMENTS=json.loads("[[\"coalesce(ss,sp,sx,sw,si,sr,so,sj,sn,sos,sxs,sws,spos,ssize,out_stride,in_stride,weight_stride,coordinate)\",\"coalesce(ss,sp,sx,sw,si,sj,sn,sos,sxs,sws,spos,ssize,out_stride,in_stride,weight_stride,coordinate)\"],[\"block coalesce(cs:mutbuf,cp:u64,cx:u64,cw:u64,ci:u64,cr:u64,co:u64,cj:u64,cn:u64,cos:u64,cxs:u64,cws:u64,cpos:u64,csize:u64,cout:u64,cin:u64,cweight:u64,ccoord:u64)\\n\",\"block coalesce(cs:mutbuf,cp:u64,cx:u64,cw:u64,ci:u64,cj:u64,cn:u64,cos:u64,cxs:u64,cws:u64,cpos:u64,csize:u64,cout:u64,cin:u64,cweight:u64,ccoord:u64)\\n  cr:u64 = call(cs,cp) {\\\"function\\\":\\\"getw\\\"}\\n  co_stride_offset:u64 = const() {\\\"value\\\":128}\\n  co_output_strides:u64 = int.add.wrap(cp,co_stride_offset)\\n  co_input_strides:u64 = int.add.wrap(cx,co_stride_offset)\\n  co:u64 = call(cs,cp,co_output_strides,co_input_strides) {\\\"function\\\":\\\"native_gradient_mul_axis_order\\\"}\\n\"]]")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def replace(raw,before,after):
 if not before or before==after or raw.count(before)!=1:raise ValueError("one complete declared phase source site")
 return raw.replace(before,after,1)
def transform(raw):
 result=raw
 for before,after in REPLACEMENTS:result=replace(result,before.encode(),after.encode())
 inverse=result
 for before,after in reversed(REPLACEMENTS):inverse=replace(inverse,after.encode(),before.encode())
 if inverse!=raw:raise ValueError("entire phase source inverse")
 return result
def derive(raw):
 if sha(raw)!=ORIGINAL_SHA256:raise ValueError("entire original frozen PReLU phase body")
 result=transform(raw)
 if sha(result)!=CORRECTED_SHA256:raise ValueError("entire corrected PReLU phase body")
 return result
def inverse(raw):
 if sha(raw)!=CORRECTED_SHA256:raise ValueError("entire corrected phase source")
 result=raw
 for before,after in reversed(REPLACEMENTS):result=replace(result,after.encode(),before.encode())
 if sha(result)!=ORIGINAL_SHA256 or derive(result)!=raw:raise ValueError("entire frozen phase restored")
 return result
