"""Five exact HIA body replacements for F64 ReLU/sqrt autograd.

The prior seven-case observations are immutable. Existing native numerical
primitives and all original record/Saved routines remain unchanged.
"""
import argparse,hashlib,json,re
from pathlib import Path
BASIS='108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e'
NAMES=['halfgraph2914_previous_unary','f64ad_compute','f64mmad2806_previous_f64ad_node_valid','f64mmad2806_previous_f64ad_vjp_word','typedclone2711_previous_tensor_row_release']
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 raw=a.basis.read_bytes();assert sha(raw)==BASIS
 functions={m.group(1).decode():m.group() for m in re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',raw,re.M|re.S)}
 assert len(functions)==3757
 changed={n:functions[n].decode() for n in NAMES};edits=[]
 def replace(n,old,new):
  assert changed[n].count(old)==1,(n,old)
  changed[n]=changed[n].replace(old,new);edits.append(dict(function=n,old=old,new=new))
 n=NAMES[0]
 replace(n,'  v15:u64 = const() {"value":12}\n','  v15:u64 = const() {"value":11}\n')
 replace(n,
 '  v20:bool = bool.and(v19,v16)\n  v21:bool = bool.and(v20,v18)\n',
 '  v20:bool = bool.and(v16,v18)\n  unary_relu_tag:u64 = const() {"value":5}\n  unary_relu:bool = compare.eq(type_operation,unary_relu_tag)\n  unary_selected:bool = bool.or(v20,unary_relu)\n  v21:bool = bool.and(v19,unary_selected)\n')
 n=NAMES[1]
 replace(n,'  first:u64 = const() {"value":12}\n','  first:u64 = const() {"value":11}\n')
 replace(n,'  op_ok:bool = bool.and(op_lo,op_hi)\n',
 '  op_range:bool = bool.and(op_lo,op_hi)\n  relu_tag:u64 = const() {"value":5}\n  is_relu:bool = compare.eq(op,relu_tag)\n  op_ok:bool = bool.or(op_range,is_relu)\n')
 replace(n,
 'block legacy_element(hp_sv:mutbuf,hp_xv:u64,hp_yv:u64,hp_nv:u64,hp_iv:u64,hp_ov:u64,hp_wv:u64)\n  legacy_value:u64 = call(hp_wv,hp_ov) {"function":"trans64_2448_word"}\n  jump store_element(hp_sv,hp_xv,hp_yv,hp_nv,hp_iv,hp_ov,legacy_value)\n',
 'block legacy_element(hp_sv:mutbuf,hp_xv:u64,hp_yv:u64,hp_nv:u64,hp_iv:u64,hp_ov:u64,hp_wv:u64)\n  forward_relu_tag:u64 = const() {"value":5}\n  forward_relu:bool = compare.eq(hp_ov,forward_relu_tag)\n  branch forward_relu relu_element(hp_sv,hp_xv,hp_yv,hp_nv,hp_iv,hp_ov,hp_wv) sqrt_select(hp_sv,hp_xv,hp_yv,hp_nv,hp_iv,hp_ov,hp_wv)\n'
 'block relu_element(rs:mutbuf,rx:u64,ry:u64,rn:u64,ri:u64,ro:u64,rw:u64)\n  rdtype:u64 = const() {"value":4}\n  rphysical:u64 = const() {"value":0}\n  rinner:u64 = const() {"value":1}\n  rvalue:u64 = call(rw,rdtype,rphysical,rinner) {"function":"typed_relu_value"}\n  jump store_element(rs,rx,ry,rn,ri,ro,rvalue)\n'
 'block sqrt_select(sqrt_sel_s:mutbuf,sx:u64,sy:u64,sn:u64,si:u64,so:u64,sw:u64)\n  sqrt_tag:u64 = const() {"value":11}\n  selected_sqrt:bool = compare.eq(so,sqrt_tag)\n  branch selected_sqrt sqrt_element(sqrt_sel_s,sx,sy,sn,si,so,sw) trans_element(sqrt_sel_s,sx,sy,sn,si,so,sw)\n'
 'block sqrt_element(qs:mutbuf,qx:u64,qy:u64,qn:u64,qi:u64,qo:u64,qw:u64)\n  qvalue:u64 = call(qw) {"function":"l9_f64_sqrt_word"}\n  jump store_element(qs,qx,qy,qn,qi,qo,qvalue)\n'
 'block trans_element(ts:mutbuf,tx:u64,ty:u64,tn:u64,ti:u64,to:u64,tw:u64)\n  legacy_value:u64 = call(tw,to) {"function":"trans64_2448_word"}\n  jump store_element(ts,tx,ty,tn,ti,to,legacy_value)\n')
 n=NAMES[2]
 replace(n,'  v251:u64 = const() {"value":12}\n','  v251:u64 = const() {"value":11}\n')
 replace(n,'  v283:bool = bool.and(v252,v254)\n',
 '  unary_range:bool = bool.and(v252,v254)\n  unary_relu_tag:u64 = const() {"value":5}\n  unary_relu:bool = compare.eq(unary_op,unary_relu_tag)\n  v283:bool = bool.or(unary_range,unary_relu)\n')
 n=NAMES[3]
 replace(n,
 'block start(start_operation:u64,start_gradient:u64,start_value:u64)\n  v1:u64 = const() {"value":12}\n  v2:bool = compare.eq(start_operation,v1)\n  branch v2 exp(start_gradient,start_value) other(start_operation,start_gradient,start_value)\n',
 'block start(start_operation:u64,start_gradient:u64,start_value:u64)\n  relu_operation:u64 = const() {"value":5}\n  relu_selected:bool = compare.eq(start_operation,relu_operation)\n  branch relu_selected relu(start_gradient,start_value) sqrt_select(start_operation,start_gradient,start_value)\n'
 'block relu(relu_gradient:u64,relu_value:u64)\n  relu_sign:u64 = const() {"value":9223372036854775808}\n  relu_mask:u64 = const() {"value":9223372036854775807}\n  relu_magnitude:u64 = bit.and(relu_value,relu_mask)\n  relu_zero:u64 = const() {"value":0}\n  relu_infinity:u64 = const() {"value":9218868437227405312}\n  relu_nonzero:bool = compare.ne(relu_magnitude,relu_zero)\n  relu_positive:bool = compare.lt(relu_value,relu_sign)\n  relu_nan:bool = compare.gt(relu_magnitude,relu_infinity)\n  relu_ordered_or_nan:bool = bool.or(relu_positive,relu_nan)\n  relu_active:bool = bool.and(relu_nonzero,relu_ordered_or_nan)\n  relu_result:u64 = select(relu_active,relu_gradient,relu_zero)\n  ret(relu_result)\n'
 'block sqrt_select(sqrt_operation:u64,sqrt_gradient:u64,sqrt_value:u64)\n  sqrt_tag:u64 = const() {"value":11}\n  sqrt_selected:bool = compare.eq(sqrt_operation,sqrt_tag)\n  branch sqrt_selected sqrt(sqrt_gradient,sqrt_value) original(sqrt_operation,sqrt_gradient,sqrt_value)\n'
 'block sqrt(root_gradient:u64,root_value:u64)\n  root_two:u64 = const() {"value":4611686018427387904}\n  root_priority:u64 = const() {"value":0}\n  root_denominator:u64 = call(root_value,root_two,root_priority) {"function":"half_mul_f64"}\n  root_result:u64 = call(root_gradient,root_denominator) {"function":"half_div_f64"}\n  ret(root_result)\n'
 'block original(original_operation:u64,original_gradient:u64,original_value:u64)\n  v1:u64 = const() {"value":12}\n  v2:bool = compare.eq(original_operation,v1)\n  branch v2 exp(original_gradient,original_value) other(original_operation,original_gradient,original_value)\n')
 n=NAMES[4]
 replace(n,'  v45:u64 = const() {"value":12}\n','  v45:u64 = const() {"value":11}\n')
 replace(n,'  unary_selected:bool = bool.and(v46,v48)\n',
 '  unary_range_selected:bool = bool.and(v46,v48)\n  unary_relu_tag:u64 = const() {"value":5}\n  unary_relu_selected:bool = compare.eq(v16,unary_relu_tag)\n  unary_selected:bool = bool.or(unary_range_selected,unary_relu_selected)\n')
 a.output.mkdir(parents=True,exist_ok=False);(a.output/'before').mkdir();(a.output/'after').mkdir()
 result=raw;rows=[]
 for n in NAMES:
  old=functions[n];new=changed[n].encode();assert old!=new and result.count(old)==1
  result=result.replace(old,new)
  old_path='before/'+n+'.hepta';new_path='after/'+n+'.hepta'
  (a.output/old_path).write_bytes(old);(a.output/new_path).write_bytes(new)
  rows.append(dict(function=n,before=dict(path=old_path,bytes=len(old),sha256=sha(old)),after=dict(path=new_path,bytes=len(new),sha256=sha(new))))
 inverse=result
 for n in reversed(NAMES):assert inverse.count(changed[n].encode())==1;inverse=inverse.replace(changed[n].encode(),functions[n])
 assert inverse==raw
 for n in NAMES:
  undo=changed[n]
  for e in reversed([e for e in edits if e['function']==n]):assert undo.count(e['new'])==1;undo=undo.replace(e['new'],e['old'])
  assert undo.encode()==functions[n]
 result_functions={m.group(1).decode():m.group() for m in re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',result,re.M|re.S)}
 assert set(result_functions)==set(functions) and len(result_functions)==3757
 assert [n for n in functions if functions[n]!=result_functions[n]]==[n for n in functions if n in NAMES]
 report=dict(schema='heptatorch.f64-relu-sqrt.delta.v1',basis_source_sha256=BASIS,result_source_sha256=sha(result),result_source_bytes=len(result),changes=rows,additions=[],added_functions=0,projected_functions=3757,complete_source_inverse=True,complete_body_inverses=True,text_edits=edits,limits_changed=False,native_executed=False,source33_qualified=False,original35_qualified=False,default_qualified=False)
 (a.output/'source-change.json').write_bytes(enc(report))
 print(json.dumps({k:report[k] for k in ['basis_source_sha256','result_source_sha256','result_source_bytes','added_functions','projected_functions','complete_source_inverse']},sort_keys=True))
if __name__=='__main__':main()
