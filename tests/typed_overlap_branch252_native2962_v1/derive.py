#!/usr/bin/env python3
"""Derive the complete252 native observer only from a verified actual fixed reference."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')


HELPERS = '''  def relations(values):
   tensors=[(x['node'],x['descriptor_words'][40])for x in values]
   storages=[x['descriptor_words'][27]for x in values]
   return ([[a==b for b in tensors]for a in tensors],[[a==b for b in storages]for a in storages])
  def storage_pointers(values):
   keys=[]
   for value in values:
    storage=value['storage_row_words']
    need(len(storage)==8 and storage[3]==len(bytes.fromhex(value['full_storage_hex'])),'complete observed Storage base and byte extent')
    keys.append(None if storage[3]==0 else storage[2])
   return [[a==b for b in keys]for a in keys]
  def stable_value(value):
   return (value['node'],value['descriptor_words'][40],value['descriptor_words'][27],
    value['shape'],value['strides'],value['physical_offset'],value['version'],value['hex'],value['full_storage_hex'])
'''

FORWARD = '''   need(expected['route']=='branched_direct_view','complete two-view shared-leaf route')
   for branch_index,view_spec in enumerate(expected['views']):
    geo=raw_geometry(dtype,view_spec['shape'],view_spec['stride'],view_spec['storage_offset'],capacity)
    view=call((211,1,1,leaf,wire.Payload(geo),len(geo),0,0),'overlapping-direct-view-%d'%branch_index)['value']
    need(view>0,'actual overlapping direct view');views.append(view)
    check_tensor_actual(read_value(view),view_spec,dtype,'entire direct alias geometry')
    current=view;branch=[]
    for depth in range(2):
     clone_index=2*branch_index+depth
     current=call((60020,1,1,current,0,0,0,0),'clone-%d'%clone_index)['value']
     need(current>0,'actual nonaliasing typed clone');clones.append(current);branch.append(current)
     check_tensor_actual(read_value(current),expected['clones'][clone_index],dtype,'observed forward clone including permutation')
     need(call((60025,1,8,current,0,0,0,0),'retain-%d'%clone_index)['value']==1,'actual clone retain')
     need(call((60025,1,9,current,0,0,0,0),'retained-query-%d'%clone_index,True)['value']==1,'retained flag and complete readonly Owner')
    branches.append(branch)
   need(len(views)==2 and len(set(views))==2 and len(clones)==4,'two distinct actual view handles and four clones')
   targets=[leaf,*clones];target_names=expected['target_names']
   input_tokens=[leaf,*views,*clones]
   input_before=[read_value(token)for token in input_tokens]
   input_tensor_before,input_storage_before=relations(input_before)
   need(input_tensor_before==expected['input_same_tensor_identity_before']and input_storage_before==expected['input_storage_cdata_identity_before'],'all actual seven-input Tensor and StorageImpl relations')
   for j,target in enumerate(targets):
    family=60020 if j==0 else 60025
    need(call((family,1,3,target,0,0,0,0),'initial-null-gradient-%d'%j)['value']==0,'all initial gradients are absent')
   observations=[];last_tokens=[None]*5
   for step in expected['steps']:
    i=step['index'];branch_index=step['branch_index']
    before_values=[None if token is None else read_value(token)for token in last_tokens]
    for j,(actual,wanted)in enumerate(zip(before_values,step['gradients_before'])):
     need((actual is None)==(wanted is None),'exact gradient nullability before backward')
     if actual is not None:check_tensor_actual(actual,wanted,dtype,'before step%d gradient%d'%(i,j))
    need(call((60025,1,2,branches[branch_index][-1],seeds[i],1,0,0),'backward-%d'%i)['value']==1,'actual selected-branch retained backward')
    observed=[];current_tokens=[]
    for j,(target,wanted)in enumerate(zip(targets,step['gradients'])):
     family=60020 if j==0 else 60025
     token=call((family,1,3,target,0,0,0,0),'gradient-%d-%d'%(i,j))['value']
     if wanted is None:
      need(token==0,'unvisited gradient remains absent');observed.append(None);current_tokens.append(None)
     else:
      need(token>0,'actual bound gradient');held.append(token);current_tokens.append(token)
      held_labels.append(dict(step=i,target_index=j,target=target_names[j]))
      actual=read_value(token);check_tensor_actual(actual,wanted,dtype,'step%d gradient%d'%(i,j));observed.append(actual)
    need([v is not None for v in observed]==step['gradient_presence'],'all five gradient target presence states')
    for j in step['unvisited_targets']:
     need((observed[j]is None)==(before_values[j]is None),'unvisited branch nullability unchanged')
     if observed[j]is not None:need(stable_value(observed[j])==stable_value(before_values[j]),'unvisited actual Tensor incarnation, storage, all words, geometry and Version unchanged')
    need(held_labels==step['held_labels'],'all actual held observations preserve target identity and order')
    held_observed=[read_value(token)for token in held]
    need(len(held_observed)==len(step['held']),'every original held gradient is present')
    for j,(actual,wanted)in enumerate(zip(held_observed,step['held'])):check_tensor_actual(actual,wanted,dtype,'step%d held%d'%(i,j))
    tensor_alias,storage_alias=relations(held_observed)
    storage_pointer_alias=storage_pointers(held_observed)
    need(storage_pointer_alias==step['same_storage_identity'],'complete actual held Storage base-pointer identity matrix')
    need(tensor_alias==step['same_tensor_identity']and storage_alias==step['same_storage_cdata_identity'],'all actual held tensor incarnations and StorageImpl identities')
    record=dict(index=i,branch_index=branch_index,gradients_before=before_values,gradients=observed,gradient_presence=[v is not None for v in observed],held=held_observed,held_labels=list(held_labels),same_tensor_identity=tensor_alias,same_storage_cdata_identity=storage_alias,same_storage_identity=storage_pointer_alias,original_reference_data_ptr_identity=step['same_storage_identity'],unvisited_branch_unchanged=True)
    last_tokens=current_tokens
    if step.get('cleared'):
     for j,target in enumerate(targets):
      family=60020 if j==0 else 60025
      need(call((family,1,4,target,0,0,0,0),'clear-gradient-%d'%j)['value']==1,'original complete gradient clear sequence')
     for j,target in enumerate(targets):
      family=60020 if j==0 else 60025
      need(call((family,1,3,target,0,0,0,0),'verify-null-after-clear-%d'%j)['value']==0,'every leaf and retained clone gradient actually cleared')
     last_tokens=[None]*5
     after_clear=[read_value(token)for token in held]
     for j,(actual,wanted)in enumerate(zip(after_clear,step['held_after_clear'])):check_tensor_actual(actual,wanted,dtype,'clear held%d'%j)
     need([stable_value(v)for v in after_clear]==[stable_value(v)for v in held_observed],'clearing all five gradients preserves every held allocation and Version')
     record.update(cleared=True,held_after_clear=after_clear,gradients_after_clear=[None]*5)
    observations.append(record)
'''

FINAL = '''   held_final=[read_value(token)for token in held]
   need(len(held_final)==11 and held_labels==expected['held_labels_final'],'all eleven final held observations')
   for j,(actual,wanted)in enumerate(zip(held_final,expected['held_final'])):check_tensor_actual(actual,wanted,dtype,'final held%d'%j)
   final_tensor_alias,final_storage_alias=relations(held_final)
   final_storage_pointer_alias=storage_pointers(held_final)
   need(final_storage_pointer_alias==expected['held_final_same_storage_identity'],'complete actual final held Storage base-pointer identity matrix')
   need(final_tensor_alias==expected['held_final_same_tensor_identity']and final_storage_alias==expected['held_final_same_storage_cdata_identity'],'complete final held Tensor and StorageImpl identities')
   final_leaf=read_value(leaf);check_tensor_actual(final_leaf,expected['leaf_after'],dtype,'immutable complete leaf after all backwards')
   final_seeds=[read_value(token)for token in seeds]
   for j,(actual,wanted)in enumerate(zip(final_seeds,expected['seeds_after'])):check_tensor_actual(actual,wanted,dtype,'immutable complete seed%d'%j)
   final_clones=[read_value(token)for token in clones]
   for j,(actual,wanted)in enumerate(zip(final_clones,expected['clones_after'])):check_tensor_actual(actual,wanted,dtype,'immutable complete clone%d'%j)
   final_views=[read_value(token)for token in views]
   for j,(actual,wanted)in enumerate(zip(final_views,expected['views_after'])):check_tensor_actual(actual,wanted,dtype,'immutable complete view%d'%j)
   input_after=[final_leaf,*final_views,*final_clones]
   input_tensor_after,input_storage_after=relations(input_after)
   need(input_tensor_after==expected['input_same_tensor_identity_after']==input_tensor_before and input_storage_after==expected['input_storage_cdata_identity_after']==input_storage_before,'all original seven-input identities unchanged')
   for i,token in enumerate(reversed(held)):call((147,1,5,token,0,0,0,0),'release-held-%d'%i)
   for i,token in enumerate(reversed(clones)):call((60025,1,7,token,0,0,0,0),'release-clone-%d'%i)
   for i,view in enumerate(reversed(views)):call((211,1,4,view,0,0,0,0),'release-view-%d'%i)
'''


class Derivation:
    def __init__(self, raw):
        self.original = raw
        self.text = raw.decode('ascii')
        self.edits = []

    def change(self, label, old, new, unique=True):
        count = self.text.count(old)
        assert count == 1 if unique else count > 0, (label, count)
        offset = self.text.index(old)
        self.edits.append(dict(label=label, offset_at_edit=offset, count_before=count, old=old, new=new))
        self.text = self.text[:offset] + new + self.text[offset + len(old):]

    def rename(self, old, new):
        assert old not in new
        while old in self.text:
            self.change('rename-' + old, old, new, unique=False)

    def complete(self):
        raw = self.text.encode('ascii')
        backward = self.text
        for edit in reversed(self.edits):
            at, old, new = edit['offset_at_edit'], edit['old'], edit['new']
            assert backward[at:at + len(new)] == new
            backward = backward[:at] + old + backward[at + len(new):]
        assert backward.encode('ascii') == self.original
        forward = self.original.decode('ascii')
        for edit in self.edits:
            at, old, new = edit['offset_at_edit'], edit['old'], edit['new']
            assert forward[at:at + len(old)] == old and forward.count(old) == edit['count_before']
            forward = forward[:at] + new + forward[at + len(old):]
        assert forward.encode('ascii') == raw
        compile(raw, '<complete252-derived-source>', 'exec', dont_inherit=True, optimize=0)
        return raw


def derive(observer, bound, reference, compressed, reader, population):
    assert pin(observer) == {'bytes': 28261, 'sha256': 'a55677d1c4f6b55d28a30f39516d6a7ad8a1b597b63ad212098e86b48eee3f11'}
    assert pin(bound) == {'bytes': 4855, 'sha256': 'e45336664d6b31c222ee2a8ece91bfed074c62af31e5c81a4dceb5dd923468f9'}
    assert pin(reader) == {'bytes': 21147, 'sha256': '985c0a94299587b298eebff93201e29beaf754370639c84947da4055f1ceb65c'}
    assert pin(population) == {'bytes': 531885, 'sha256': '2f1c89d91b091cb3502bd69759d23ce38171c588e77f1761f2cde90c8216a016'}
    assert gzip.decompress(compressed) == reference
    import types
    verifier = types.ModuleType('complete252_reference_source_validation')
    exec(compile(reader, '<fixed-complete252-reader>', 'exec', dont_inherit=True, optimize=0), verifier.__dict__)
    reference_data, population_data = json.loads(reference), json.loads(population)
    rows = verifier.verify(reference_data, population_data)
    assert rows is reference_data['cases'] and len(rows) == 252
    return _construct_sources(observer, bound, reference, compressed, reader, population)


def _construct_sources(observer, bound, reference, compressed, reader, population):
    source = Derivation(observer)
    old_tree = ast.parse(observer)
    old_text = observer.decode('ascii')
    inputs_node = next(n for n in old_tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'INPUTS')
    inputs = ast.literal_eval(inputs_node.value)
    del inputs['references/dual168.json.gz']
    for name, raw in [('references/branch252.json.gz', compressed), ('source/branch252_reference_reader.py', reader), ('references/branch252-population.json', population)]:
        inputs[name] = (len(raw), hashlib.sha256(raw).hexdigest())
    source.change('fixed-whole-input-identities', ast.get_source_segment(old_text, inputs_node), 'INPUTS=' + repr(inputs))
    old_plan = next(n for n in old_tree.body if isinstance(n, ast.FunctionDef) and n.name == 'plan')
    plan = '''def plan(scope):
 need(scope=='full252','one complete shared-leaf two-branch population')
 raw=gzip.decompress((HERE/'references/branch252.json.gz').read_bytes())
 need(pin(raw)==REFERENCE_PIN,'whole actual252 reference including gzip CRC/EOF')
 report=json.loads(raw);population=json.loads((HERE/'references/branch252-population.json').read_bytes())
 reader=load(HERE/'source/branch252_reference_reader.py','complete252_fixed_reference_reader')
 rows=reader.verify(report,population)
 need(rows is report['cases']and len(rows)==252,'every complete original fixed reference row without modification')
 return [dict(id=row['id'],dtype=row['dtype'],population=row['dtype'],original_row=i,original_reference_status=report['status'],expected=row)for i,row in enumerate(rows)]'''.replace('REFERENCE_PIN', repr(pin(reference)))
    source.change('complete-reference-plan', ast.get_source_segment(old_text, old_plan), plan)
    source.change('branch-owned-object-lists', 'events=[];held=[];clones=[];seeds=[]', 'events=[];held=[];clones=[];seeds=[];views=[];branches=[];held_labels=[]')
    source.change('actual-identity-relations', "  def read_value(token):\n   memory,_=owner('observe-value');return tensor(memory,token)\n", "  def read_value(token):\n   memory,_=owner('observe-value');return tensor(memory,token)\n" + HELPERS)
    start = source.text.index('   view=None;current=leaf\n')
    end = source.text.index('   held_final=[read_value(token)for token in held]\n', start)
    source.change('two-branches-and-five-gradient-lifecycle', source.text[start:end], FORWARD)
    start = source.text.index('   held_final=[read_value(token)for token in held]\n')
    end = source.text.index("   call((211,1,4,leaf,0,0,0,0),'release-leaf')", start)
    source.change('complete-final-identities-and-release-two-views', source.text[start:end], FINAL)
    source.change('result-five-targets', 'final_view=final_view,final_live_object_counts=counts', 'final_views=final_views,held_labels=held_labels,held_final_same_storage_identity=final_storage_pointer_alias,input_same_tensor_identity_before=input_tensor_before,input_storage_cdata_identity_before=input_storage_before,input_same_tensor_identity_after=input_tensor_after,input_storage_cdata_identity_after=input_storage_after,hook_callback_execution_qualified=False,final_live_object_counts=counts')
    source.change('explicit-gradient-comparison-scope', 'complete_fixed_reference_environment_verified_here=False,full_pytorch_rewrite_complete=False', 'complete_fixed_reference_environment_verified_here=False,hook_callback_execution_qualified=False,original168_qualification_granted=False,full_pytorch_rewrite_complete=False')
    for old, new in [('fixed-reference168', 'fixed-reference252'), ('dual168', 'branch252'), ('DUAL168', 'BRANCH252'), ('full168', 'full252'), ('FULL168', 'FULL252'), ('complete168', 'complete252')]:
        source.rename(old, new)
    source.change('observer-description', 'genuinely overlapping views of genuinely overlapping leaves.', 'two overlapping view branches of one shared overlapping leaf.')
    actual = source.complete()
    new_tree = ast.parse(actual)
    old_native = next(n for n in old_tree.body if isinstance(n, ast.FunctionDef) and n.name == 'native')
    new_native = next(n for n in new_tree.body if isinstance(n, ast.FunctionDef) and n.name == 'native')
    for name in ('tensor', 'owner', 'call', 'create'):
        a = next(n for n in ast.walk(old_native) if isinstance(n, ast.FunctionDef) and n.name == name)
        b = next(n for n in ast.walk(new_native) if isinstance(n, ast.FunctionDef) and n.name == name)
        assert ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False)
        assert ast.get_source_segment(old_text, a) == ast.get_source_segment(actual.decode(), b)
    begin, end = '   # BEGIN ORIGINAL COMPLETE CLEANUP', '   # END ORIGINAL COMPLETE CLEANUP'
    assert old_text[old_text.index(begin):old_text.index(end)] == source.text[source.text.index(begin):source.text.index(end)]
    wrapper = Derivation(bound)
    for old, new in [('full168', 'full252'), ('complete168', 'complete252'), ('all504', 'all756')]:
        wrapper.rename(old, new)
    wrapper.change('whole-case-count', 'expected=168', 'expected=252')
    wrapper.change('whole-backward-count', "report['planned_backward_calls']==504", "report['planned_backward_calls']==756")
    wrapped = wrapper.complete()
    return actual, wrapped, source.edits, wrapper.edits, inputs


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('basis', 'bound', 'reference-gzip', 'reader', 'population', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    paths = [args.basis, args.bound, args.reference_gzip, args.reader, args.population]
    originals = {str(p): p.read_bytes() for p in paths}
    compressed = originals[str(args.reference_gzip)]
    reference = gzip.decompress(compressed)
    actual, wrapped, edits, wrapper_edits, inputs = derive(originals[str(args.basis)], originals[str(args.bound)], reference, compressed, originals[str(args.reader)], originals[str(args.population)])
    args.output.mkdir(parents=True, exist_ok=False)
    fixture = args.output / 'fixture'
    (fixture / 'references').mkdir(parents=True)
    (fixture / 'source').mkdir()
    (fixture / 'branch252.py').write_bytes(actual)
    (args.output / 'run_bound.py').write_bytes(wrapped)
    (fixture / 'references/branch252.json.gz').write_bytes(compressed)
    (fixture / 'references/branch252-population.json').write_bytes(originals[str(args.population)])
    (fixture / 'source/branch252_reference_reader.py').write_bytes(originals[str(args.reader)])
    for name, (size, digest) in inputs.items():
        target = fixture / name
        if not target.exists():
            raw = (args.basis.parent / name).read_bytes()
            assert pin(raw) == {'bytes': size, 'sha256': digest}
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        assert pin(target.read_bytes()) == {'bytes': size, 'sha256': digest}
    (args.output / 'basis-dual168.py').write_bytes(originals[str(args.basis)])
    (args.output / 'basis-run_bound.py').write_bytes(originals[str(args.bound)])
    (args.output / 'executed.py').write_bytes(Path(__file__).read_bytes())
    dump(args.output / 'fixture-edits.json', edits)
    dump(args.output / 'wrapper-edits.json', wrapper_edits)
    assert all(p.read_bytes() == originals[str(p)] for p in paths)
    report = dict(status='PASS_BRANCH252_NATIVE_OBSERVER_COMPLETE_SOURCE_DERIVATION_ONLY', fixture=pin(actual), wrapper=pin(wrapped), fixture_edits=len(edits), wrapper_edits=len(wrapper_edits), reference=pin(reference), reference_gzip=pin(compressed), reader=pin(originals[str(args.reader)]), cases=252, planned_backwards=756, complete_parent168_byte_inverses=True, four_complete_Owner_function_AST_and_bytes_preserved=True, complete_original_cleanup_bytes_preserved=True, source_inputs_unchanged=True, native_executed=False, Torch_executed=False, runtime_qualified=False, hook_callback_execution_qualified=False)
    dump(args.output / 'derivation.json', report)
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
