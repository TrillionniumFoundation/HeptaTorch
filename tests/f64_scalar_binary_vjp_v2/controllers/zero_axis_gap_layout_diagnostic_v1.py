import hashlib,importlib.util,json,pathlib,sys,types
TASK=pathlib.Path('/var/tmp/HeptaTorch-e822-f64-binary-v2')
ROOT=TASK/'zero-axis-gap-layout-diagnostic-v1'
assert not ROOT.exists();ROOT.mkdir()
SOURCE=TASK/'tests/f64_scalar_binary_vjp_v2'
spec=importlib.util.spec_from_file_location('frozen_binary_observer',SOURCE/'run.py')
observer=importlib.util.module_from_spec(spec);spec.loader.exec_module(observer)
import torch
assert torch.__version__==observer.ORACLE_VERSION
assert torch.version.git_version==observer.ORACLE_COMMIT
torch.set_num_threads(1)
manifest=json.loads((SOURCE/'frozen-cases.json').read_text())
ids=['layout/add/left/64/zero_stride/gap','layout/add/right/64/zero_stride/gap','layout/sub/right/64/zero_stride/gap']
references={r['id']:r for r in json.loads((TASK/'reference-v1/results.json').read_text())['results']}
actuals={r['id']:r for r in json.loads((TASK/'candidate-zero-axis-v1-subset96/capture/results.json').read_text())['results']}
rows=[]
for index,identifier in enumerate(ids):
 case=next(r for r in manifest['cases'] if r['id']==identifier)
 args=types.SimpleNamespace(backend='torch',output=ROOT,binary=None,bindings=None,expected_binary_sha256=None)
 backend=observer.Backend(args,case,ROOT/'traces'/str(index))
 left_base,left=backend.create(case['left'],True)
 right_base,right=backend.create(case['right'],True)
 seed_base,seed=backend.create(case['seed'],False)
 other=right if case['scalar_side']=='left' else left
 key='right_base' if case['scalar_side']=='left' else 'left_base'
 observed=[]
 def incoming_hook(grads):
  incoming=grads[0]
  observed.append({'incoming':backend.observe(incoming),
                   'actual_axis_sum':backend.observe(incoming.sum(0)),
                   'contiguous_axis_sum':backend.observe(incoming.contiguous().sum(0))})
 handle=other.grad_fn.register_prehook(incoming_hook)
 output=left+right if case['operation']=='add' else left-right
 output.backward(seed)
 handle.remove()
 assert len(observed)==1
 record={'id':identifier,**observed[0],
         'reference_base_word':references[identifier]['backward'][0][key]['data_hex'],
         'candidate_base_word':actuals[identifier]['backward'][0][key]['data_hex']}
 record['reference_equals_actual_incoming_sum']=record['reference_base_word']==record['actual_axis_sum']['data_hex']
 record['candidate_equals_contiguous_incoming_sum']=record['candidate_base_word']==record['contiguous_axis_sum']['data_hex']
 rows.append(record)
 report={'torch_version':torch.__version__,'torch_git_version':torch.version.git_version,'python':sys.version,'rows':rows,'new_distinct_cases':0,'original_case_ids':ids,'candidate_native_image':actuals[identifier].get('native_image')}
 (ROOT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({'id':identifier,'incoming_strides':record['incoming']['strides'],
                   'reference_equals_actual_incoming_sum':record['reference_equals_actual_incoming_sum'],
                   'candidate_equals_contiguous_incoming_sum':record['candidate_equals_contiguous_incoming_sum']}),flush=True)
assert all(r['reference_equals_actual_incoming_sum'] and r['candidate_equals_contiguous_incoming_sum'] for r in rows)
