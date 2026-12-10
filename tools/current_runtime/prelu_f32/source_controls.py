#!/usr/bin/env python3
"""Reject complete-source PReLU corruptions; inherited controls run once in the eventual integration."""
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
 ('dispatch-wire','native_parameterized_elu_unary','{"value":65556}','{"value":65557}'),
 ('weight-payload','native_parameterized_elu_unary','weight_offset:u64 = const() {"value":24}','weight_offset:u64 = const() {"value":32}'),
 ('weight-handle','native_parameterized_elu_unary','"function":"resolve_handle"','"function":"public_node"'),
 ('input-admission','native_f32_prelu','input_valid:u64 = call(s,input) {"function":"valid_f32"}','input_valid:u64 = const() {"value":1}'),
 ('weight-admission','native_f32_prelu','weight_valid:u64 = call(ws,ww) {"function":"valid_f32"}','weight_valid:u64 = const() {"value":1}'),
 ('channel-shape','native_f32_prelu','compare.eq(mn,mc)','compare.ne(mn,mc)'),
 ('weight-rank','native_f32_prelu','compare.le(wrank,one_r)','compare.gt(wrank,one_r)'),
 ('input-refresh','native_f32_prelu','call(vs,vx) {"function":"to_view_refresh"}','const() {"value":1}'),
 ('weight-refresh','native_f32_prelu','call(ts,tw) {"function":"to_view_refresh"}','const() {"value":1}'),
 ('requires-union','native_f32_prelu','bit.or(input_requires,weight_requires)','bit.and(input_requires,weight_requires)'),
 ('saved-input','native_f32_prelu','call(gs,gy,operation,gx,gw)','call(gs,gy,operation,gw,gw)'),
 ('saved-weight','native_f32_prelu','call(gs,gy,operation,gx,gw)','call(gs,gy,operation,gx,gx)'),
 ('forward-graph','native_f32_prelu','{"value":77}','{"value":76}'),
 ('backward-graph','partial_apply_node','{"value":77}','{"value":76}'),
 ('channel-coordinate','native_prelu_weight_index','call(cs,cp,ci,axis)','call(cs,cp,axis,ci)'),
 ('weight-phase-coalescing','native_prelu_forward_phase','compare.eq(cweight,expected_weight)','compare.ne(cweight,expected_weight)'),
 ('weight-phase-NaN','native_prelu_forward_phase','compare.eq(ws,zero_f)','compare.ne(ws,zero_f)'),
 ('forward-NaN-priority','native_f32_prelu_word','select(weight_first,left_first,right_first)','select(weight_first,right_first,left_first)'),
 ('input-gradient-multiplier','native_f32_prelu_input_gradient_word','call(w,g,weight_first)','call(g,g,weight_first)'),
 ('weight-gradient-positive','native_f32_prelu_weight_gradient_word','value:u64 = const() {"value":0}','value:u64 = const() {"value":2147483648}'),
 ('gradient-first-edge','native_f32_prelu_backward','"function":"incoming_gadd_first"','"function":"incoming_gadd_second"'),
 ('gradient-second-edge','native_f32_prelu_backward','"function":"incoming_gadd_second"','"function":"incoming_gadd_first"'),
 ('coalesced-inner','native_prelu_weight_gradient','int.mul.wrap(einner,size)','int.add.wrap(einner,size)'),
 ('four-row-reduction','native_prelu_weight_gradient','scalar_batch:u64 = const() {"value":4}','scalar_batch:u64 = const() {"value":8}'),
 ('cascade-step','native_prelu_reduce_level_step','int.shl.checked(one_f,power)','int.shr.checked(one_f,power)'),
 ('default-empty-strides','native_prelu_input_gradient_layout','compare.eq(axis,expected)','compare.ne(axis,expected)'),
 ('reduction-coordinate','native_prelu_reduction_element','int.rem.checked(di,size)','int.div.checked(di,size)'),
 ]
 for label,fn,a,b in edits:variants.append((label,edit(fn,a,b)))
 for name in sorted(p.ADDED):variants.append(('remove-'+name,p.replace(candidate,rows[name],b'')))
 for i,(fn,before,after) in enumerate(p.EXTRA_HOOKS):variants.append(('remove-integration-'+str(i)+'-'+fn,p.replace(candidate,after,before)))
 p.need(len(variants)==len({x for x,y in variants}),'unique complete source corruptions');return variants
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--parent-source',type=Path,required=True);a.add_argument('--fixed858-source',type=Path);a.add_argument('--output',type=Path,required=True);args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise ValueError('isolated unoptimized source-only execution')
 p=module(HERE/'project.py','prelu_frozen_source_controls');watched=p.verify_inputs();parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 abi=module(HERE/'check_source_abi.py','prelu_complete_abi').observe(p,candidate);rows=[]
 for name,damaged in corruptions(p,candidate):
  refused=0
  for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:reader()
   except (ValueError,KeyError):refused+=1
   else:raise AssertionError('source corruption admitted: '+name)
  rows.append(dict(name=name,sha256=p.sha(damaged),production_refusals=refused))
 p.need(all(p.read(path)==raw for path,raw in watched.items()),'all full source bytes unchanged')
 report=dict(status='PASS_SOURCE_CONTROLS_ONLY',schema='heptatorch.prelu-f32.source-controls.v1',functions=p.FUNCTIONS,source_sha256=p.sha(candidate),source_proof=proof,
  corruptions=len(rows),production_refusals=2*len(rows),controls=rows,static_interfaces=abi,inherited_controls_executed_here=False,
  inherited111_controls_required_once_in_final_integration=True,native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open('x') as stream:json.dump(report,stream,sort_keys=True,indent=2);stream.write('\n')
 print(json.dumps(dict(status=report['status'],source_sha256=report['source_sha256'],functions=p.FUNCTIONS,corruptions=len(rows),production_refusals=2*len(rows),calls=abi['calls'])),flush=True)
if __name__=='__main__':main()
