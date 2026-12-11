#!/usr/bin/env python3
"""Derive explicit RReLU matrix additions over the complete GELU matrix gate."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def derive():
 raw=(HERE/'framework-original/gate.py').read_bytes();assert hashlib.sha256(raw).hexdigest()=='a6aae10728a46b7a2eb97392ddb533166b8b7643b33dfe4fedd7e137b55cd9a3'
 old=next(ast.get_source_segment(raw.decode(),n)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='execute');new=old;edits=[]
 def change(before,after,count=1):
  nonlocal new
  assert new.count(before)==count and before!=after,(before,new.count(before),count)
  new=new.replace(before,after);edits.append(dict(before=before,after=after,count=count))
 change('GELU','RReLU',new.count('GELU'));change('gelu','rrelu',new.count('gelu'))
 change("    ctx, strict, project = state['ctx'], state['strict'], state['project']","    ctx, strict, project = state['ctx'], state['strict'], state['project']\n    rng = state['generator']")
 change('    first_frame = native.frames + 1',"    first_frame = native.frames + 1\n    native.phase = 'rrelu-%04d-generator' % spec['index']\n    generator = rng.create(state, native, expected['rng_before'], 'RReLU initial imported state')")
 change("    audit(state, native, 'RReLU input leaf and complete storage')","    audit(state, native, 'RReLU input leaf and complete storage')\n    initial_rng = rng.check(state, native, generator, expected['rng_before'], 'RReLU state after tensor allocations')")
 change('command(value, spec)','command(value, spec, generator)')
 change("    actual = dict(index=spec['index'], original_index=spec['original_index'],","    actual = dict(index=spec['index'], original_index=spec['original_index'], rng_before=initial_rng,")
 change("actual['output']['graph_parents'][1] == 0","actual['output']['graph_parents'][1] != 0")
 change('one actual RReLU saved-input graph parent','two actual RReLU saved input and noise graph parents')
 change("    audit(state, native, 'RReLU forward and saved input')","    actual['rng_after_forward'] = rng.check(state, native, generator, expected['rng_after_forward'], 'RReLU full forward state')\n    noise = native.run([(107, target, 1)])[0]['value']\n    actual['saved_noise'] = check_noise(state, native, noise, expected, spec['training'], counters)\n    audit(state, native, 'RReLU forward and both saved tensors')")
 change("    audit(state, native, 'RReLU first backward')","    audit(state, native, 'RReLU first backward')\n    actual['rng_after_first_backward'] = rng.check(state, native, generator, expected['rng_after_all_backwards'], 'RReLU first backward preserves all state and caches')")
 change("    audit(state, native, 'RReLU repeated backward and retained publication')","    audit(state, native, 'RReLU repeated backward and retained publication')\n    actual['rng_after_all_backwards'] = rng.check(state, native, generator, expected['rng_after_all_backwards'], 'RReLU repeat backward preserves all state and caches')")
 change('[gradient, second_handle, target, seed, seed_root, value, root]','[gradient, second_handle, noise, target, seed, seed_root, value, root]')
 change('    terminal = life.counts(native.owner(), memory)','    rng.release(state, native, generator)\n    terminal = life.counts(native.owner(), memory)')
 reverse=new
 for e in reversed(edits):
  assert reverse.count(e['after'])==e['count'],e['after'];reverse=reverse.replace(e['after'],e['before'])
 assert reverse==old
 path=HERE/'gate.py';text=path.read_text();assert not any(isinstance(n,ast.FunctionDef)and n.name=='execute'for n in ast.parse(text).body)
 path.write_text(text+'\n\n'+new+'\n')
 (HERE/'native-matrix-derivation.json').write_text(json.dumps(dict(schema='heptatorch.rrelu-native-matrix-derivation.v1',source_sha256=hashlib.sha256(raw).hexdigest(),original_function=old,derived_function=new,edits=edits,whole_function_inverse_exact=True,all_original_numeric_and_metadata_predicates_retained=True,new_actual_generator_and_saved_noise_checks=True,native_executed=False),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':derive()
