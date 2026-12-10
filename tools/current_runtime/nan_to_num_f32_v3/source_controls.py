#!/usr/bin/env python3
"""Reject complete-source NanToNum corruptions; inherited controls run once in integration."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def corruptions(p,candidate):
 rows=p.bodies(candidate)
 def edit(fn,a,b):return p.replace(candidate,rows[fn],p.replace(rows[fn],a.encode(),b.encode()))
 variants=[('truncated',candidate[:-1]),('extra-byte',candidate+b'\n'),('wrong-envelope',p.replace(candidate,b'heptatorch_runtime',b'wrong_runtime'))]
 edits=[
 ('dispatch-wire','native_parameterized_elu_unary','{"value":65557}','{"value":65556}'),
 ('presence-location','native_parameterized_elu_unary','present_offset:u64 = const() {"value":48}','present_offset:u64 = const() {"value":40}'),
 ('reserved-location','native_parameterized_elu_unary','reserved_offset:u64 = const() {"value":56}','reserved_offset:u64 = const() {"value":48}'),
 ('presence-bits','native_parameterized_elu_unary','maximum:u64 = const() {"value":7}','maximum:u64 = const() {"value":8}'),
 ('reserved-admission','native_parameterized_elu_unary','bool.and(valid_mask,valid_reserved)','bool.or(valid_mask,valid_reserved)'),
 ('nan-payload','native_parameterized_elu_unary','nan_offset:u64 = const() {"value":24}','nan_offset:u64 = const() {"value":32}'),
 ('posinf-payload','native_parameterized_elu_unary','pos_offset:u64 = const() {"value":32}','pos_offset:u64 = const() {"value":40}'),
 ('neginf-payload','native_parameterized_elu_unary','neg_offset:u64 = const() {"value":40}','neg_offset:u64 = const() {"value":24}'),
 ('default-positive-bound','native_parameterized_elu_unary','{"value":2139095039}','{"value":2139095040}'),
 ('default-negative-bound','native_parameterized_elu_unary','{"value":4286578687}','{"value":4286578688}'),
 ('default-nan-sign','native_parameterized_elu_unary','nan_default:u64 = const() {"value":0}','nan_default:u64 = const() {"value":2147483648}'),
 ('presence-selection','native_nan_to_num_parameter','bit.and(present,flag)','bit.or(present,flag)'),
 ('provided-parameter','native_nan_to_num_parameter','compare.ne(selected,zero)','compare.eq(selected,zero)'),
 ('input-admission','native_f32_nan_to_num','valid:u64 = call(s,input) {"function":"valid_f32"}','valid:u64 = const() {"value":1}'),
 ('input-refresh','native_f32_nan_to_num','call(rs,rx) {"function":"to_view_refresh"}','const() {"value":1}'),
 ('saved-input','native_f32_nan_to_num','call(gs,gy,operation,gx,gzero)','call(gs,gy,operation,gzero,gzero)'),
 ('forward-graph','native_f32_nan_to_num','{"value":78}','{"value":77}'),
 ('backward-graph','partial_apply_node','{"value":78}','{"value":77}'),
 ('nan-classification','native_f32_nan_to_num_word','compare.gt(magnitude,infinity)','compare.ge(magnitude,infinity)'),
 ('infinity-sign','native_f32_nan_to_num_word','select(negative,n,p)','select(negative,p,n)'),
 ('finite-input-preservation','native_f32_nan_to_num_word','select(is_inf,replacement,x)','select(is_inf,x,replacement)'),
 ('finite-gradient-mask','native_f32_nan_to_num_gradient_word','compare.lt(magnitude,infinity)','compare.le(magnitude,infinity)'),
 ('finite-gradient-factor','native_f32_nan_to_num_gradient_word','{"value":1065353216}','{"value":0}'),
 ('incoming-gradient-source','native_f32_nan_to_num_gradient_word','call(incoming,factor,zero)','call(input,factor,zero)'),
 ('backward-saved-input','native_f32_nan_to_num_backward','input_offset:u64 = const() {"value":48}','input_offset:u64 = const() {"value":56}'),
 ('gradient-layout-edge','native_f32_nan_to_num_backward','"function":"incoming_gadd_first"','"function":"gadd"'),
 ('virtual-mask-dense','native_nan_to_num_incoming_layout','input_dense:u64 = const() {"value":1}','input_dense:u64 = const() {"value":0}'),
 ('virtual-mask-first-operand','native_nan_to_num_operand_stride','compare.eq(operand,zero)','compare.ne(operand,zero)'),
 ('virtual-mask-saved-input','native_nan_to_num_operand_stride','saved_offset:u64 = const() {"value":48}','saved_offset:u64 = const() {"value":56}'),
 ('virtual-mask-extent','native_nan_to_num_order_stride','int.mul.wrap(astride,extent)','int.add.wrap(astride,extent)'),
 ('virtual-mask-broadcast-order','native_nan_to_num_mask_initial_stride','"function":"native_gradient_mul_axis_order"','"function":"native_clamp_empty_axis_order"'),
 ('virtual-mask-singleton','native_nan_to_num_mask_contiguous','compare.gt(size,one)','compare.ge(size,one)'),
 ]
 edits.extend([
 ('normalization-contiguous-choice','native_nan_to_num_mask_stride','compare.ne(contiguous,zero)','compare.eq(contiguous,zero)'),
 ('normalization-first-mode','native_nan_to_num_mask_stride','call(s,input,zero)','call(s,input,rank)'),
 ('normalization-channels-mode','native_nan_to_num_mask_stride','one_cl:u64 = const() {"value":1}','one_cl:u64 = const() {"value":0}'),
 ('normalization-channels-choice','native_nan_to_num_mask_stride','compare.ne(cl,zero_cl)','compare.eq(cl,zero_cl)'),
 ('normalization-initial-stage','native_nan_to_num_intermediate_contiguous','"function":"native_nan_to_num_mask_initial_stride"','"function":"native_nan_to_num_mask_stride"'),
 ('normalization-intermediate-singleton','native_nan_to_num_intermediate_contiguous','compare.gt(size,one)','compare.ge(size,one)'),
 ])
 for label,fn,a,b in edits:variants.append((label,edit(fn,a,b)))
 for name in sorted(p.ADDED):variants.append(('remove-'+name,p.replace(candidate,rows[name],b'')))
 for i,(fn,before,after) in enumerate(p.EXTRA_HOOKS):variants.append(('remove-integration-'+str(i)+'-'+fn,p.replace(candidate,after,before)))
 p.need(len(variants)==len({x for x,y in variants}),'unique complete source corruptions');return variants
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--parent-source',type=Path,required=True);a.add_argument('--fixed858-source',type=Path);a.add_argument('--output',type=Path,required=True);args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise ValueError('isolated unoptimized source-only execution')
 p=module(HERE/'project.py','nan_to_num_frozen_source_controls');watched=p.verify_inputs();parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 abi=module(HERE/'check_source_abi.py','nan_to_num_complete_abi').observe(p,candidate);rows=[]
 for name,damaged in corruptions(p,candidate):
  refused=0
  for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:reader()
   except (ValueError,KeyError):refused+=1
   else:raise AssertionError('source corruption admitted: '+name)
  rows.append(dict(name=name,sha256=p.sha(damaged),production_refusals=refused))
 p.need(all(p.read(path)==raw for path,raw in watched.items()),'all full source bytes unchanged')
 report=dict(status='PASS_SOURCE_CONTROLS_ONLY',schema='heptatorch.nan_to_num-f32.source-controls.v1',functions=p.FUNCTIONS,source_sha256=p.sha(candidate),source_proof=proof,corruptions=len(rows),production_refusals=2*len(rows),controls=rows,static_interfaces=abi,inherited_controls_executed_here=False,inherited111_controls_required_once_in_final_integration=True,native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open('x') as stream:json.dump(report,stream,sort_keys=True,indent=2);stream.write('\n')
 print(json.dumps(dict(status=report['status'],source_sha256=report['source_sha256'],functions=p.FUNCTIONS,corruptions=len(rows),production_refusals=2*len(rows),calls=abi['calls'])),flush=True)
if __name__=='__main__':main()
