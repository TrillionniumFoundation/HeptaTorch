#!/usr/bin/env python3
"""Premeasurement SavedTensor, Generator, alias and resource reference roles."""
import math,struct
def cstrides(shape):
 strides=[0]*len(shape);step=1
 for i in reversed(range(len(shape))):strides[i]=step;step*=max(1,shape[i])
 return strides
def specifications():
 rows=[];lo,hi=[struct.unpack('<Q',struct.pack('<d',v))[0]for v in(.125,1/3)]
 for training in(False,True):
  for label,shape,istr,gstr,extent in(('overlap',(33,6),(0,1),(1,33),6),('dense-singleton',(2,1,3),(1,100,2),(1,100,2),6),('empty',(2,0),(1,2),(1,2),4),('transposed',(3,4),(1,3),(1,3),12),('scalar-view',(),(),(),4)):
   for mode in('repeat','release-root-first','release-view-first','saved-version','output-version','late-error','default-saved-free','release-without-backward','saved-noise-version','release-generator-first','generator-state-change-after-forward'):
    rows.append(dict(index=len(rows),name=label,shape=list(shape),output_shape=list(shape),input_strides=list(istr),seed_strides=list(gstr),extent=extent,mode=mode,direct=False,training=training,wire_training=int(training),lower_word=lo,upper_word=hi,generator_seed=1729))
  for label,shape in(('tail33',(33,)),('empty',(0,)),('scalar',())):
   rows.append(dict(index=len(rows),name='direct-'+label,shape=list(shape),output_shape=list(shape),input_strides=cstrides(shape),seed_strides=cstrides(shape),extent=math.prod(shape),mode='repeat',direct=True,training=training,wire_training=int(training),lower_word=lo,upper_word=hi,generator_seed=1729))
 assert len(rows)==116;return rows
def observe_lifecycle(torch,strict,gate):
 results=[]
 for spec in specifications():
  shape=spec['shape'];raw=struct.pack('<f',-.5)*spec['extent'];root=strict.tensor(torch,raw)
  if spec['direct']:root=root.reshape(shape)
  root.requires_grad_();view=root if spec['direct']else torch.as_strided(root,shape,spec['input_strides'],0);view.retain_grad()
  seed_extent=math.prod(shape)if spec['direct']else(4 if math.prod(shape)==0 else 1+sum((n-1)*s for n,s in zip(shape,spec['seed_strides'])))
  seed_raw=struct.pack('<f',2.)*seed_extent;seed_root=strict.tensor(torch,seed_raw)
  seed=seed_root.reshape(shape)if spec['direct']else torch.as_strided(seed_root,shape,spec['seed_strides'],0)
  generator=torch.Generator(device='cpu').manual_seed(spec['generator_seed']);before=gate.state(generator)
  target=gate.reference(torch,view,spec,generator);saved=target.grad_fn._saved_self;noise=target.grad_fn._saved_noise
  assert saved.untyped_storage()._cdata==view.untyped_storage()._cdata
  result=dict(spec=spec,source_hex=raw.hex(),seed_root_hex=seed_raw.hex(),root_before=strict.snapshot(root),input_before=strict.snapshot(view),seed=strict.snapshot(seed),output_before=strict.snapshot(target),saved_input=strict.snapshot(saved),saved_input_shares_storage=True,saved_noise_metadata=gate.noise_metadata(noise),rng_before=before,rng_after_forward=gate.state(generator),rounds=[])
  if spec['training']:result['saved_noise']=strict.snapshot(noise)
  mode=spec['mode']
  if mode in('saved-version','saved-noise-version'):
   with torch.no_grad():(root if mode=='saved-version'else noise).add_(1)
   try:target.backward(seed,retain_graph=True)
   except RuntimeError as e:result['saved_version_error']=str(e)
   else:raise AssertionError('SavedTensor mutation did not refuse '+mode)
   assert root.grad is None and view.grad is None and gate.state(generator)==result['rng_after_forward']
   old_target=target;target=gate.reference(torch,view,spec,generator);result['recovery_output']=strict.snapshot(target);result['rng_after_recovery_forward']=gate.state(generator)
   if spec['training']:result['recovery_saved_noise']=strict.snapshot(target.grad_fn._saved_noise)
   try:old_target.backward(seed,retain_graph=True)
   except RuntimeError as e:result['old_saved_version_error_after_refresh']=str(e)
   else:raise AssertionError('Refreshing new graph incorrectly repaired old SavedTensor')
   assert root.grad is None and view.grad is None
  elif mode=='output-version':
   with torch.no_grad():target.add_(1)
   result['mutated_output']=strict.snapshot(target)
  elif mode=='generator-state-change-after-forward':
   generator.manual_seed(99173);result['rng_after_external_reseed']=gate.state(generator)
  elif mode=='release-generator-first':del generator
  rng_expected=None if mode=='release-generator-first'else gate.state(generator)
  first_root=first_retained=None
  for number in range(0 if mode=='release-without-backward'else(2 if mode=='repeat'else 1)):
   target.backward(seed,retain_graph=mode!='default-saved-free')
   result['rounds'].append(dict(round=number+1,root_gradient=strict.snapshot(root.grad),retained_gradient=strict.snapshot(view.grad),same_root_object=first_root is root.grad,same_retained_object=first_retained is view.grad,first_root_after=None if first_root is None else strict.snapshot(first_root),first_retained_after=None if first_retained is None else strict.snapshot(first_retained)))
   if first_root is None:first_root=root.grad
   if first_retained is None:first_retained=view.grad
   if rng_expected is not None:assert gate.state(generator)==rng_expected
  if mode=='default-saved-free':
   before_grad=(strict.snapshot(root.grad),strict.snapshot(view.grad))
   try:target.backward(seed)
   except RuntimeError as e:result['default_saved_free_refusal']=str(e)
   else:raise AssertionError('Default backward did not release saved tensors')
   assert before_grad==(strict.snapshot(root.grad),strict.snapshot(view.grad))
  result.update(root_after=strict.snapshot(root),input_after=strict.snapshot(view),seed_after=strict.snapshot(seed),rng_after_all_backwards=rng_expected)
  if rng_expected is not None:assert gate.state(generator)==rng_expected
  results.append(result)
 assert len(results)==116;return results
def resource_reference(torch,strict,gate,training,direction):
 shape,strides=((64,128),(256,1))if direction=='forward'else((256,512),(1024,1))
 extent=1+sum((n-1)*s for n,s in zip(shape,strides));raw=struct.pack('<f',-.5)*extent
 root=strict.tensor(torch,raw).requires_grad_();view=torch.as_strided(root,shape,strides,0)
 spec=dict(training=training,wire_training=int(training),lower_word=struct.unpack('<Q',struct.pack('<d',.125))[0],upper_word=struct.unpack('<Q',struct.pack('<d',1/3))[0])
 generator=torch.Generator(device='cpu').manual_seed(1729);before=gate.state(generator);target=gate.reference(torch,view,spec,generator);after=gate.state(generator)
 noise=strict.snapshot(target.grad_fn._saved_noise)if training else None
 seed_raw=struct.pack('<f',1.)*math.prod(shape);seed=strict.tensor(torch,seed_raw).reshape(shape);target.backward(seed)
 assert gate.state(generator)==after
 return dict(spec,direction=direction,shape=list(shape),output_shape=list(shape),strides=list(strides),extent=extent,source_hex=raw.hex(),seed_raw_hex=seed_raw.hex(),seed=strict.snapshot(seed),forward=strict.snapshot(target),input=strict.snapshot(view),root_gradient=strict.snapshot(root.grad),rng_before=before,rng_after_forward=after,rng_after_backward=gate.state(generator),saved_noise=noise)
