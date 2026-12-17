#!/usr/bin/env python3
"""Actual Python source inverses and strict warning-only refusal controls, without Torch."""
import argparse
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/'tests/unified3131_sgd_saved_v1'
sys.path.insert(0,str(HERE))
import warning_admission as warning

def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
 warning.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'whole isolated source check')
 args.output.mkdir(parents=True,exist_ok=False)
 derivation=json.loads((HERE/'warning-derivation.json').read_bytes());complete={}
 for name,item in derivation['full_wrapper_edits'].items():
  old=(OLD/name).read_bytes();new=(HERE/name).read_bytes()
  warning.need(identity(old)==item['original'] and identity(new)==item['effective'],'whole wrapper source pins')
  forward=old.decode()
  for before,after,count in item['edits']:
   warning.need(forward.count(before)==count and after not in forward,'whole forward source occurrence')
   forward=forward.replace(before,after)
  inverse=new.decode()
  for before,after,count in reversed(item['edits']):
   warning.need(inverse.count(after)==count,'whole inverse source occurrence');inverse=inverse.replace(after,before)
  warning.need(forward.encode()==new and inverse.encode()==old,'complete original wrapper restored byte for byte')
  compile(new,str(HERE/name),'exec',dont_inherit=True,optimize=0)
  complete[name]=dict(whole_original_bytes_restored=True,old=identity(old),new=identity(new))
 for name,pin in derivation['unchanged_sources'].items():
  warning.need((HERE/name).read_bytes()==(OLD/name).read_bytes() and identity((HERE/name).read_bytes())==pin,
               'all nineteen entire original execution files unchanged')
 # Both JSON locks invert by deleting only their explicitly additive entries.
 for name,field in [('inputs-lock.json','inherited_sources'),('source-lock.json','original_sources')]:
  oldraw=(OLD/name).read_bytes();old=json.loads(oldraw);new=json.loads((HERE/name).read_bytes());inverse=copy.deepcopy(new)
  for key,value in old[field].items():warning.need(new[field][key]==value,'all complete old source locks preserved')
  for key in set(new[field])-set(old[field]):del inverse[field][key]
  warning.need(inverse.pop('warning_successor_scope')==new['warning_successor_scope'],'one explicit new warning namespace')
  if name=='source-lock.json':
   warning.need(inverse['own_sources']==old['own_sources']+['warning_admission.py','warning-lock.json','warning-derivation.json','check_warning.py'],'complete additive execution-source census')
   inverse['own_sources']=old['own_sources']
  warning.need((json.dumps(inverse,indent=2)+chr(10)).encode()==oldraw,'entire original lock restored, with no deleted old input')
  complete[name]=dict(whole_original_bytes_restored=True,old=identity(oldraw),new=identity((HERE/name).read_bytes()))
 specification=warning.lock();cases=load(HERE/'cases.py','sgd_warning_source_cases');rows=cases.cases()
 sample=next(row for row in rows if row['recipe']['shape']==[0,1,3])
 e=specification['warning'];raw=bytes.fromhex(e['formatted_hex'])
 record=dict(case_id=sample['id'],action='backward0',message=e['message'],message_type_module='builtins',
  message_type_name='UserWarning',category_module='builtins',category_qualname='UserWarning',category_name='UserWarning',
  filename=e['filename'],lineno=e['lineno'],line=None,file_is_none=True,source_is_none=True,
  formatted=raw.decode(),formatted_bytes=len(raw),formatted_sha256=hashlib.sha256(raw).hexdigest(),formatted_hex=raw.hex())
 warning.validate_record(record,sample,'backward0',specification)
 event=dict(action='backward0',status='success',native_status=0,warnings=[record],after={
  key:dict(snapshot=dict(shape=[0,1,3],strides=[3,0,1],numel=0)) for key in ('leaf','leaf_gradient')})
 warning.validate_event(event,sample,specification)
 controls=[]
 def refusal(label,call):
  try:call()
  except ValueError as error:controls.append(dict(name=label,rejected=True,error=str(error)))
  else:raise ValueError('warning corruption accepted: '+label)
 for label,key,value in [
  ('wrong-message','message',e['message']+'x'),('wrong-category','category_qualname','RuntimeWarning'),
  ('wrong-location','lineno',1114),('wrong-file','filename',e['filename']+'.other'),
  ('unreported-source','source_is_none',False),('extra-byte','formatted',raw.decode()+'x'),
  ('changed-line-attribute','line',e['source_line'])]:
  changed=dict(record);changed[key]=value
  refusal(label,lambda changed=changed:warning.validate_record(changed,sample,'backward0',specification))
 changed=dict(record,unexpected='must not be projected')
 refusal('extra-warning-field',lambda:warning.validate_record(changed,sample,'backward0',specification))
 for label,field,value in [('wrong-shape','shape',[1,1,3]),('wrong-stride','strides',[3,1,1])]:
  changed_sample=copy.deepcopy(sample);changed_sample['recipe'][field]=value
  refusal(label,lambda changed_sample=changed_sample:warning.validate_record(record,changed_sample,'backward0',specification))
 changed_event=copy.deepcopy(event);changed_event['status']='error'
 refusal('warning-on-Saved-error',lambda:warning.validate_event(changed_event,sample,specification))
 changed_event=copy.deepcopy(event);changed_event['action']='sgd'
 refusal('warning-outside-backward',lambda:warning.validate_event(changed_event,sample,specification))
 item=specification['Torch_sources'][0];actual=(ROOT/item['repository_path']).read_bytes()
 refusal('changed-whole-Torch-source',lambda:warning.pinned(actual[:-1],item,'reject complete source mismatch'))
 reference=load(HERE/'reference.py','sgd_warning_whole_reference')
 import reader
 for module in (reference,reader):warning.need(module.DERIVATION['warning_admission']['whole_previous_effective_source_inverse'], 'whole effective body inverse actually executed')
 warning.need(reference.DERIVATION['whole_original_reference_inverse'] and reference.scope['DERIVATION']['entire_original_source_inverse'], 'both original complete Oracle layers')
 warning.need(reader.DERIVATION['whole_original_source_inverse'] and reader.scope['DERIVATION']['complete_original_source_inverse'], 'both original full reference custody layers')
 result=dict(schema='heptatorch.unified3131.sgd-saved.warning-source-check.v2',status='PASS_COMPLETE_SOURCE_INVERSES_AND_WARNING_REFUSALS',
  complete_wrapper_inverses=complete,unchanged_entire_execution_files=derivation['unchanged_sources'],
  effective_reference_inverse=reference.DERIVATION,effective_reader_inverse=reader.DERIVATION,
  controls=controls,control_count=len(controls),metadata_fixture_scope='Warning bytes and metadata only; not fabricated Torch observations or Owner qualification',
  original_strict_stderr_unchanged=True,original_TORCH_WARN_ONCE_not_reset=True,full56_unchanged=True,
  actual_Python_source_check=True,Torch_executed=False,native_executed=False,numerical_qualification=False)
 (args.output/'report.json').write_text(json.dumps(result,indent=2,sort_keys=True)+chr(10))
 print(json.dumps(dict(status=result['status'],controls=len(controls),whole_wrapper_inverses=len(complete))),flush=True)
if __name__=='__main__':main()
