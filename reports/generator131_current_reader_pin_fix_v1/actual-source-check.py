import ast,hashlib,importlib.util,json,sys
from pathlib import Path
root=Path('/tmp/heptatorch-generator131-pin-fix-v1/HeptaTorch')
oldroot=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')
base=root.parent
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def blocks(b):
 t=b.decode();return {n.name:ast.get_source_segment(t,n) for n in ast.parse(t).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
rel='tests/triangle_write_views_generator131_ci_v1/ci_report.py'
old=(oldroot/rel).read_bytes();current=(root/rel).read_bytes();before=blocks(old);after=blocks(current)
assert set(after)-set(before)=={'json_bytes'}
assert {n for n in before if before[n]!=after[n]}=={'main_check'}
assert before['Reader']==after['Reader'] and before['private_check']==after['private_check']
helper='\n\n'+after['json_bytes']+'\n'
text=current.decode();assert text.count(helper)==1
new_call='need(json_bytes(reader.value(generated / "complete-source-inverses.json")) == json_bytes(source_inverse),'
old_call='need(reader.value(generated / "complete-source-inverses.json") == source_inverse,'
assert text.count(new_call)==1
assert text.replace(helper,'',1).replace(new_call,old_call,1).encode()==old
adapter=load(root/'tests/common2757_generator131_v1/ci_report.py','fixed_ci_adapter')
body,final_inverse=adapter.derive()
assert blocks(body)['json_bytes']==after['json_bytes'] and new_call in body.decode()
deriver=load(root/'tests/common2757_generator131_v1/derive.py','fixed_complete_deriver')
files,source_inverse=deriver.derive(root)
preflight=load(root/'tests/triangle_write_views_generator131_ci_v1/preflight.py','fixed_original_preflight')
package=base/'source-stage-v2/repository/tests/common2757_generator131_generated_v1'
reader=adapter.module()
serialized=json.loads((package/'complete-source-inverses.json').read_bytes())
expected=reader.json_bytes(source_inverse)
assert reader.json_bytes(serialized)==expected
controls={}
for name in ('changed-input-sha256','changed-boolean-to-integer','extra-proof-field'):
 changed=json.loads(json.dumps(serialized,allow_nan=False))
 if name=='changed-input-sha256':
  value=changed['source_sha256'];changed['source_sha256']=('0' if value[0]!='0' else '1')+value[1:]
 elif name=='changed-boolean-to-integer':
  assert changed['original_worker_entire_bytes_unchanged'] is True
  changed['original_worker_entire_bytes_unchanged']=1
 else:
  changed['unqualified_extra_field']=True
 controls[name]=reader.json_bytes(changed)!=expected
 assert controls[name]
controls=dict(complete_contract_sha256=hashlib.sha256(expected).hexdigest(),actual_serialized_and_regenerated_contracts_equal=True,integrity_controls=controls,whole_current_original_json_bytes_body_unchanged=True)
plan=json.loads((base/'build-plan.json').read_bytes());stage=json.loads((base/'source-stage-v2-report.json').read_bytes())
assert len(plan['stages'])==18 and stage['status']=='PASS_COMPLETE_ORIGINAL131_CI_SOURCE_RESTORATION_ONLY'
assert stage['all_inputs_unchanged'] and all(stage['all_inputs_unchanged'].values())
raw=(root/'tests/common2757_generator131_v1/ci_report.py').read_bytes()
old_adapter=raw.replace(b'ac83daae5da8a9609710b6d50ee19acf4a26c7d2ffbc5ee0d4326229c9fc55e0',b'e051efc02326d13e97397a8b30d809e54444f099c6df258b54eff24ba2e0149c',1)
assert identity(old_adapter)['git_blob']=='c57bde2d79c5b37c30fb60ffdccae8127116b760'
report=dict(schema='heptatorch.common2757.generator131.current-final-reader-source-fix.v1',
 status='PASS_EXACT_CURRENT_READER_SOURCE_INVERSE_AND_PREFLIGHT_ONLY',
 fixed_head='a0640ff3a32b41a2d350be52e16d725098c16e3f',
 old_original=identity(old),current_original=identity(current),adapter=identity(raw),
 single_adapter_pin_edit_inverts_to_published_blob=True,
 whole_current_original_inverts_to_legacy=True,
 original_added_functions=['json_bytes'],original_changed_functions=['main_check'],
 complete_Reader_body_unchanged=True,complete_private_check_body_unchanged=True,
 complete_json_bytes_helper_retained_unchanged=True,current_canonical_JSON_predicate_retained=True,
 complete_current_JSON_integrity_controls=controls,whole_original_reader_derivation=final_inverse,
 actual_source_stage=dict(status=stage['status'],complete_files=len(stage['source_census']['files']),
 complete_inputs=len(stage['inputs']),all_inputs_unchanged=True,
 raw_report=identity((base/'source-stage-v2-report.json').read_bytes())),
 actual_full_plan_stages=18,python=sys.version,native_executed=False,Torch_executed=False,
 full_Generator131_qualified=False,official_CI_qualified=False,original_failed_hosted_run=49978660829)
(base/'source-pin-fix-proof.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('status','adapter','actual_source_stage','actual_full_plan_stages','complete_current_JSON_integrity_controls','native_executed','Torch_executed','full_Generator131_qualified')},sort_keys=True))
