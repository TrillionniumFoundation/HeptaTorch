"""Explicit reversible derivation of existing TensorIterator-style layout bodies."""
import hashlib,json
from pathlib import Path

RENAMES={
 'native_gradient_mul_axis_order':'native_nan_to_num_gradient_axis_order',
 'native_gradient_mul_compare_axes':'native_nan_to_num_gradient_compare_axes',
 'native_parameterized_elu_incoming_layout':'native_nan_to_num_incoming_layout',
}
EDITS={
 'native_gradient_mul_axis_order':[
  ('"function":"native_gradient_mul_compare_axes"','"function":"native_nan_to_num_gradient_compare_axes"'),
 ],
 'native_gradient_mul_compare_axes':[
  ('  left_value:u64 = call(v16,left_at) {"function":"getw"}\n',
   '  left_value:u64 = call(v16,v17,v32,v20,v22) {"function":"native_nan_to_num_operand_stride"}\n'),
  ('  right_value:u64 = call(v16,right_at) {"function":"getw"}\n',
   '  right_value:u64 = call(v16,v17,v32,v21,v22) {"function":"native_nan_to_num_operand_stride"}\n'),
 ],
 'native_parameterized_elu_incoming_layout':[
  ('  input_c:u64 = call(s,saved) {"function":"is_contiguous"}\n',
   '  input_c:u64 = call(s,saved,zero) {"function":"native_nan_to_num_mask_contiguous"}\n'),
  ('  input_cl:u64 = call(cs,cx) {"function":"pointwise_channels_last"}\n',
   '  mask_cl_mode:u64 = const() {"value":1}\n  input_cl:u64 = call(cs,cx,mask_cl_mode) {"function":"native_nan_to_num_mask_contiguous"}\n'),
  ('  input_dense:u64 = call(dcs,dcx) {"function":"is_dense"}\n',
   '  input_dense:u64 = const() {"value":1}\n'),
  ('  input_stride:u64 = call(sss,input_at) {"function":"getw"}\n',
   '  finite_operand:u64 = const() {"value":1}\n  input_stride:u64 = call(sss,ssp,ssi,ssa,finite_operand) {"function":"native_nan_to_num_operand_stride"}\n'),
  ('"function":"native_gradient_mul_axis_order"','"function":"native_nan_to_num_gradient_axis_order"'),
 ],
}

def derive(rows):
 outputs=[];records=[]
 for name,new in RENAMES.items():
  original=rows[name]
  if isinstance(original,bytes):original=original.decode()
  changes=[('fn '+name+'(','fn '+new+'(')]+EDITS[name]
  result=original
  for old,replacement in changes:
   if result.count(old)!=1:raise ValueError('one complete source site: '+name)
   result=result.replace(old,replacement,1)
  restored=result
  for old,replacement in reversed(changes):
   if restored.count(replacement)!=1:raise ValueError('one complete inverse site: '+name)
   restored=restored.replace(replacement,old,1)
  if restored!=original:raise ValueError('whole original source inverse: '+name)
  records.append(dict(original=name,derived=new,original_sha256=hashlib.sha256(original.encode()).hexdigest(),derived_sha256=hashlib.sha256(result.encode()).hexdigest(),edits=[dict(before=x,after=y) for x,y in changes],whole_original_body_inverse=True))
  outputs.append(result)
 return ''.join(outputs).encode(),dict(schema='heptatorch.nan-to-num.layout-derivation.v1',functions=records,source_only=True,native_execution_performed=False)

if __name__=='__main__':
 here=Path(__file__).resolve().parent;parent=here.parent/'next-native-glu-audit-v1/native1063/bodies'
 raw,record=derive({n:(parent/(n+'.hepta')).read_bytes() for n in RENAMES})
 (here/'layout-derived.hepta').write_bytes(raw)
 (here/'layout-derivation.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
 print(json.dumps({'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'functions':len(record['functions'])}))
