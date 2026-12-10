#!/usr/bin/env python3
"""Independent physical RReLU reference over every unchanged original observation."""
import base64,hashlib,json,math,struct
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def bounds(spec):return [struct.unpack('<d',struct.pack('<Q',spec[key]))[0]for key in('lower_word','upper_word')]
def state(generator):
 raw=bytes(generator.get_state().tolist());assert len(raw)==5056
 return dict(bytes=5056,sha256=hashlib.sha256(raw).hexdigest(),base64=base64.b64encode(raw).decode())
def generator_from_state(torch,observation):
 raw=base64.b64decode(observation['base64'],validate=True);assert len(raw)==observation['bytes']==5056 and hashlib.sha256(raw).hexdigest()==observation['sha256']
 generator=torch.Generator(device='cpu');generator.set_state(torch.tensor(list(raw),dtype=torch.uint8));assert state(generator)==observation;return generator
def reference(torch,value,spec,generator):
 lower,upper=bounds(spec);return torch.ops.aten.rrelu.default(value,lower,upper,bool(spec['training']),generator=generator)
def noise_metadata(value):
 return dict(shape=list(value.shape),strides=list(value.stride()),numel=value.numel(),storage_offset=value.storage_offset()*value.element_size(),storage_bytes=value.untyped_storage().nbytes(),version=value._version,requires_grad=int(value.requires_grad))
def verify_snapshot(actual,original):
 meta=original['metadata'];assert list(struct.unpack('<%dI'%actual['numel'],bytes.fromhex(actual['logical_hex'])))==original['words']
 assert actual['shape']==meta['shape']and actual['strides']==meta['strides']and actual['storage_offset']==meta['offset']*4
 assert actual['version']==meta['version']and actual['requires_grad']==int(meta['requires_grad'])and meta['dtype']=='torch.float32'
def verify_frozen_reference(expected,spec,frozen):
 assert frozen['specification']==spec['original']and frozen['status']=='OBSERVED_SUCCESS'
 assert expected['index']==spec['index']and expected['original_index']==spec['original_index']and expected['original_observation_sha256']==digest(frozen)
 for key,old in(('input','input'),('seed','seed'),('output','output'),('contribution','direct_gradient'),('leaf_first','leaf_first'),('leaf_second','leaf_second')):verify_snapshot(expected[key],frozen[old])
 assert expected['root']['shape']==spec['root_shape']and expected['root']['physical_hex']==spec['root_hex']and expected['seed_root']['physical_hex']==spec['seed_root_hex']
 for key in('rng_before','rng_after_forward','rng_after_all_backwards'):assert expected[key]==frozen[key]
 if spec['training']:verify_snapshot(expected['saved_noise'],frozen['saved_noise'])
 else:
  meta=frozen['saved_noise']['metadata'];got=expected['saved_noise_metadata'];assert got['shape']==meta['shape']and got['strides']==meta['strides']and got['version']==meta['version']and got['requires_grad']==int(meta['requires_grad'])and got['storage_offset']==meta['offset']*4
 assert expected['same_leaf_gradient_object']is True and expected['first_gradient_after_repeat']==expected['leaf_second']
 assert expected['rng_after_forward']==expected['rng_after_all_backwards']and expected['complete_original_reference_observation_unchanged']is True
def observe(torch,strict,spec,study,helper,frozen):
 original=study.observe(torch,spec['original'],helper);assert original==frozen,('whole1826 observation changed',spec['original_index'])
 root=strict.tensor(torch,bytes.fromhex(spec['root_hex'])).reshape(spec['root_shape'])
 value=torch.as_strided(root,spec['shape'],spec['input_strides'],spec['input_offset']).detach().requires_grad_(True)
 seed_root=strict.tensor(torch,bytes.fromhex(spec['seed_root_hex']))
 seed=torch.as_strided(seed_root,spec['shape'],spec['seed_strides'],spec['seed_offset']).detach()
 generator=generator_from_state(torch,frozen['rng_before']);result=dict(index=spec['index'],original_index=spec['original_index'],root=strict.snapshot(root),input=strict.snapshot(value),seed_root=strict.snapshot(seed_root),seed=strict.snapshot(seed),rng_before=state(generator))
 output=reference(torch,value,spec,generator);noise=output.grad_fn._saved_noise;saved=output.grad_fn._saved_self
 assert saved.untyped_storage()._cdata==value.untyped_storage()._cdata
 result.update(output=strict.snapshot(output),saved_input=strict.snapshot(saved),saved_input_shares_storage=True,saved_noise_metadata=noise_metadata(noise),rng_after_forward=state(generator))
 if spec['training']:result['saved_noise']=strict.snapshot(noise)
 contribution,=torch.autograd.grad(output,value,seed,retain_graph=True);result['contribution']=strict.snapshot(contribution)
 output.backward(seed,retain_graph=True);first=value.grad;result['leaf_first']=strict.snapshot(first)
 output.backward(seed);result.update(leaf_second=strict.snapshot(value.grad),first_gradient_after_repeat=strict.snapshot(first),same_leaf_gradient_object=first is value.grad,rng_after_all_backwards=state(generator),complete_original_reference_observation_unchanged=True,original_observation_sha256=digest(original))
 assert root.grad is None and result['saved_input']==result['input']and result['rng_after_forward']==result['rng_after_all_backwards']
 for tensor,key in((root,'root'),(value,'input'),(seed_root,'seed_root'),(seed,'seed')):assert strict.snapshot(tensor)==result[key]
 assert base64.b64decode(result['rng_before']['base64'])[5016:]==base64.b64decode(result['rng_after_forward']['base64'])[5016:]
 verify_frozen_reference(result,spec,frozen);return result
def observe_rejections(torch,strict,rows,study,helper,frozen):
 output=[]
 for spec in rows:
  if not spec['reference_parity_claimed']:
   output.append(dict(spec=spec,explicit_bounded_native_scope=True));continue
  observed=study.observe(torch,spec['original'],helper);assert observed==frozen[spec['original_index']]
  assert observed['status']=='OBSERVED_REFERENCE_REFUSAL'and observed['error']['phase']=='forward'and observed['rng_before']==observed['rng_after_refusal']
  root=strict.tensor(torch,bytes.fromhex(spec['root_hex'])).reshape(spec['root_shape'])
  value=torch.as_strided(root,spec['shape'],spec['input_strides'],spec['input_offset']).detach().requires_grad_(True)
  output.append(dict(spec=spec,root=strict.snapshot(root),input=strict.snapshot(value),original_reference=observed,complete_original_reference_observation_unchanged=True))
 assert len(output)==100;return output
