#!/usr/bin/env python3
"""Whole original reference preservation and same-object source checks; no Torch."""
from pathlib import Path
import argparse,ast,hashlib,json,sys
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def inverse(original,derived,record):
 need(pin(original)==record['original'] and pin(derived)==record['derived'],'complete inverse endpoints')
 f=original.decode();r=derived.decode()
 for e in record['changes']:
  need(f.count(e['before'])==e['count'],'exact forward edit');f=f.replace(e['before'],e['after'])
 for e in reversed(record['changes']):
  need(r.count(e['after'])==e['count'],'exact reverse edit');r=r.replace(e['after'],e['before'])
 need(f.encode()==derived and r.encode()==original,'every original source byte recovered')
def check(files):
 original={name[len('basis-mse-'):]:raw for name,raw in files.items() if name.startswith('basis-mse-')}
 need(len(original)==20 and pin(original['source-index.json'])==dict(bytes=2732,sha256='51b02fa4e89b01a63e66244285ebaa0407e65996cb578ef8fdf00e9ca86634f9'),'complete frozen original192 reference')
 scope={'__name__':'mse_original_reference_source','__file__':str(HERE/'basis-mse-check_reference.py')}
 exec(compile(original['check_reference.py'],'basis-mse-check_reference.py','exec'),scope)
 old_result=scope['check'](original)
 need(old_result['cases']==192 and old_result['cycles']==288 and old_result['snapshots']==1680,'original192 whole source gate remains intact')
 proof=json.loads(files['derivation.json'])
 need(proof['original_index']==pin(original['source-index.json']) and proof['original_files']==20 and proof['original_cases']==192 and proof['original192_files_unchanged'] is True,'complete basis declaration')
 need(len(proof['derived_files'])==3 and {r['name'] for r in proof['derived_files']}=={'driver.py','collect.py','run.py'},'all three whole worker/controller inverses')
 for r in proof['derived_files']:
  need(r['basis_file']=='basis-mse-'+r['name'] and r['complete_original_file_inverse'],'whole-file inverse binding')
  inverse(original[r['name']],files[r['name']],r)
 need(files['observer.py']==original['observer.py'] and pin(files['observer.py'])==proof['observer_unchanged'],'unchanged complete twelve-field observer')
 rules={'__name__':'same_parent_case_source'};exec(compile(files['population.py'],'population.py','exec'),rules)
 plan=json.loads(files['cases.json']);counts=rules['validate'](plan)
 need(plan==rules['make_cases'](),'complete deterministic literal population')
 old_plan=json.loads(original['cases.json'])
 need(plan['comparison_policy']==old_plan['comparison_policy'] and plan['public_tensor_fields']==old_plan['public_tensor_fields'],'whole original comparison policy')
 text=files['driver.py'].decode()
 need(text.count('x=make(spec["input"]);target=x;')==1 and 'target=make(' not in text,'one actual Tensor, not equal-valued duplicates')
 need('row["same_parent"]=x is target' in text and 'held["input"] is held["target"]' in text and 'tensors["input"].grad is tensors["target"].grad' in text,'actual input and both gradient alias observations')
 need(text.count('torch.nn.functional.mse_loss(')==1 and text.count('loss.backward(seed,retain_graph=cycle["retain_graph"])')==1,'ordinary MSE and original backward call')
 need('.as_strided(source["shape"],source["strides"],source["storage_offset"]).detach()' in text,'actual fixture geometry')
 need('"timeout_seconds":1200' in files['run.py'].decode() and 'process.execute(command,directory,1200,' in files['run.py'].decode(),'original worker timeout')
 need('fcntl.flock(lock,fcntl.LOCK_EX)' in files['run.py'].decode(),'same original lock call')
 index=json.loads(files['source-index.json'])
 need(set(files)==set(index['files'])|{'source-index.json'} and len(files)==29,'complete flat supplemental package')
 for name,want in index['files'].items():
  need(pin(files[name])==want,'entire indexed source '+name)
  if name.endswith('.py'):ast.parse(files[name],filename=name)
 return dict(**counts,files=len(files),whole_new_file_inverses=3,whole_original_reference_inverses=old_result['full_file_inverses'],original192_unchanged=True,
  original_eleven_predicates_unchanged=True,original_custody_lock_and_worker_timeout_unchanged=True,original_twelve_field_observer_unchanged=True,
  original_comparison_policy_unchanged=True,actual_same_parent_assertions_present=True)
def reindex(files):
 result=dict(files);index=json.loads(result['source-index.json'])
 for name in index['files']:index['files'][name]=pin(result[name])
 result['source-index.json']=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode();return result
def negatives(files):
 controls=[
  ('duplicate_tensor','driver.py',b'x=make(spec["input"]);target=x;',b'x=make(spec["input"]);target=make(spec["target"]);'),
  ('clone_instead_of_shared','driver.py',b'target=x;',b'target=x.clone();'),
  ('wrong_loss','driver.py',b'torch.nn.functional.mse_loss(',b'torch.nn.functional.l1_loss('),
  ('derived_gradient_identity','driver.py',b'tensors["input"].grad is tensors["target"].grad',b'True'),
  ('changed_worker_timeout','run.py',b'"timeout_seconds":1200',b'"timeout_seconds":2400'),
  ('weakened_nan_policy','cases.json',b'"exact_nan_bits": true',b'"exact_nan_bits": false'),
  ('weakened_zero_policy','cases.json',b'"exact_zero_bits": true',b'"exact_zero_bits": false'),
  ('not_shared_recipe','cases.json',b'"same_parent": true',b'"same_parent": false'),
  ('missing_repeated_backward','cases.json',b'"expected_cycles": 2',b'"expected_cycles": 1'),
  ('rewritten_version_observation','observer.py',b'version=t._version',b'version=0'),
  ('lost_storage_observation','observer.py',b'storage_bytes=t.untyped_storage().nbytes()',b'storage_bytes=t.numel()*4'),
 ]
 rejected=[]
 for name,filename,before,after in controls:
  bad=dict(files);need(bad[filename].count(before)>0,'control reaches complete source '+name);bad[filename]=bad[filename].replace(before,after,1);bad=reindex(bad)
  try:check(bad)
  except (ValueError,KeyError,AssertionError):rejected.append(name)
  else:raise ValueError('accepted mutated supplemental source '+name)
 return rejected
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source checker')
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path);a=ap.parse_args()
 files={p.name:p.read_bytes() for p in HERE.iterdir()};r=check(files);rejected=negatives(files);need(len(rejected)==11,'all source controls rejected')
 r.update(schema='heptatorch.mse-same-parent.reference-source-admission.v1',status='PASS_COMPLETE_SAME_PARENT_REFERENCE_SOURCE_ONLY',
  source_index=pin(files['source-index.json']),negative_controls_rejected=rejected,Torch_executed=False,native_executed=False,numerical_qualification=False)
 raw=json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n'
 if a.output:
  with a.output.open('x') as f:f.write(raw)
 print(raw,end='')
if __name__=='__main__':main()
