#!/usr/bin/env python3
"""Fixed48 overlap-VJP observation library, admitted only by reference.py.
Seven original observation/release functions are byte-identical. make_tensor
only adds the two float dtypes. Every recipe is measured, including the native
finite-domain refusals. No Torch import occurs until the supervisor supplies it.
"""
from pathlib import Path
import argparse,gc,hashlib,itertools,json,sys,traceback,weakref
from overlap_vjp167_recipes import rows
FIXED_UPSTREAM_COMMIT='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def snapshot(x):
 raw=bytes(x.untyped_storage());w=x.element_size();shape=list(x.shape);strides=list(x.stride());offset=x.storage_offset()
 logical=b"".join(raw[(offset+sum(i*s for i,s in zip(ix,strides)))*w:(offset+sum(i*s for i,s in zip(ix,strides)))*w+w] for ix in itertools.product(*(range(n) for n in shape)))
 return dict(shape=shape,strides=strides,numel=x.numel(),storage_offset=offset*w,storage_bytes=len(raw),version=x._version,
  requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,grad_fn=None if x.grad_fn is None else type(x.grad_fn).__name__,
  physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=x.is_contiguous(),channels_last=x.is_contiguous(memory_format=__import__("torch").channels_last),
  dtype=str(x.dtype),element_width=w,is_view=x._is_view(),base_is_none=x._base is None)

def make_tensor(torch,g):
 raw=bytearray.fromhex(g['physical_hex'])
 dtype={0:torch.float32,4:torch.float64,5:torch.float16,6:torch.bfloat16}[g['dtype']]
 root=torch.frombuffer(raw,dtype=dtype)
 value=torch.as_strided(root,g['shape'],g['strides'],g['storage_offset_elements']).detach()
 need(bytes(value.untyped_storage())==bytes(raw),'raw construction unchanged')
 return value
def images(values):return {n:snapshot(v)for n,v in values.items()}
def relations(values):
 return {a+'--'+b:dict(same_tensor=values[a]is values[b],same_storage=values[a].untyped_storage()._cdata==values[b].untyped_storage()._cdata,left_version=values[a]._version,right_version=values[b]._version)for a,b in itertools.combinations(values,2)}
def release_all(values,refs,spec):
 order=['export_grad','raw_grad','seed']
 order+=['view','base']if spec['release_order']=='view_then_base'else['base','view']
 steps=[]
 for name in order:
  if name not in values:continue
  del values[name];gc.collect()
  steps.append(dict(released=name,weak_liveness={n:r()is not None for n,r in refs.items()},survivors=images(values),relations=relations(values)))
 need(not values,'all local strong public references removed')
 gc.collect()
 return dict(steps=steps,final_weak_liveness={n:r()is not None for n,r in refs.items()})
def observe_one(torch,spec):
 result=dict(spec=spec,stage='construction',status=None,implementation_domain=spec['implementation_domain'],forward_reference_credit=False)
 values={};refs={};stage='construction'
 try:
  values['base']=make_tensor(torch,spec['base'])
  values['base'].requires_grad_(True)
  v=spec['view']
  values['view']=torch.as_strided(values['base'],v['shape'],v['strides'],v['storage_offset_elements'])
  if spec['seed_alias']:
   g=spec['seed']
   values['seed']=torch.as_strided(values['base'].detach(),g['shape'],g['strides'],g['storage_offset_elements']).detach()
  else:values['seed']=make_tensor(torch,spec['seed'])
  refs.update({n:weakref.ref(value)for n,value in values.items()})
  result['before']=images(values);result['relations_before']=relations(values)
  result['base_grad_before_is_none']=values['base'].grad is None
  stage='backward'
  # This is the new oracle observation. No derivative is taken from old forward
  # results, and implementation-domain labels do not alter the Torch operation.
  values['raw_grad']=torch.autograd.grad(values['view'],values['base'],values['seed'],retain_graph=True,create_graph=False,allow_unused=False)[0]
  refs['raw_grad']=weakref.ref(values['raw_grad'])
  result['raw_gradient17']=snapshot(values['raw_grad'])
  stage='gradient_export'
  values['export_grad']=values['raw_grad'].detach().clone(memory_format=torch.contiguous_format)
  refs['export_grad']=weakref.ref(values['export_grad'])
  result['export_gradient17']=snapshot(values['export_grad'])
  result['after']=images(values);result['relations_after']=relations(values)
  result['base_grad_after_is_none']=values['base'].grad is None
  result['status']='ok';result['stage']='complete'
 except Exception as e:
  result['status']='error';result['stage']=stage
  result['error']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  result['after_error']=images(values);result['relations_after_error']=relations(values)
  if 'base'in values:result['base_grad_after_is_none']=values['base'].grad is None
 finally:
  refs.update({n:weakref.ref(value)for n,value in values.items()if n not in refs})
  result['release']=release_all(values,refs,spec)
 return result
if __name__=='__main__':
 raise SystemExit('Use the SOURCE-bound reference.py supervisor; direct observation entry is closed.')
