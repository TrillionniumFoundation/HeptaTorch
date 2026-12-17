#!/usr/bin/env python3
"""Bind completed retained lifecycle/resource gates to every original file and exact2478 build."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
B=Path('/data/heptatorch-26f138-recovery/native_gap')
D=B/'retained2478-gates-draft-v1'
C=B/'retained2478-candidate01'
E=B/'retained1908-reference-v1/actual-reference-v1/reference'
def need(value,message):
 if not value:raise ValueError(message)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(module);return module
reader=load(D/'source/tests/rankn_strided_retain_grad_v1/replay.py','retained_control_qualification_original_reader')
native=reader.native
def file(path):return dict(path=str(path),**native.identity(Path(path)))
def document(path):return json.loads(path.read_bytes())
def validate_process(receipt,code):
 status,streams=receipt['status'],receipt['streams']
 need(status['exit_code']==code and status['output_complete'] is True and status['output_durable'] is True
      and status['terminal_publication_confirmed'] is True and not status['timed_out']
      and not status['cancelled'] and streams['job_id']==status['job_id'], 'actual durable terminal process identity')
 for name in ('stdout','stderr'):
  value=streams[name];raw=bytes.fromhex(value['bytes_hex'])
  need(value['offset']==0 and value['eof'] is True and len(raw)==value['next_offset']==value['size']
       and value['text'].encode()==raw and status['log_bytes'][name]['stored']==len(raw)
       and status['log_synced'][name] is True and status['log_errors'][name] is None
       and not status['log_truncated'][name], 'entire untruncated original process stream and EOF')
 if code==0:need(streams['stderr']['size']==0,'successful process has no hidden stderr')
 return dict(job=status['job_id'],exit_code=code,stdout_EOF=True,stderr_EOF=True,
  output_complete=True,output_durable=True,terminal_publication_confirmed=True,
  streams={name:dict(bytes=streams[name]['size'],sha256=hashlib.sha256(bytes.fromhex(streams[name]['bytes_hex'])).hexdigest())
           for name in ('stdout','stderr')})
def exact_counts(report,expected):
 for key,value in expected.items():need(report[key]==value,'exact complete observed denominator '+key)
 for key in ('frames','owner_observations','rollback_frames'):
  need(sum(row[key] for row in report['sessions'])==report[key],'complete sum of all original '+key)
def inventory_check(root,pure):
 values=reader.inventory(root)
 need(values==pure['original_inventory'] and len(values)==pure['complete_original_files']
      and sum(v['bytes'] for v in values.values())==pure['complete_original_bytes'],
      'every original file, exact population and every byte still equal complete pure reader')
 return dict(root=str(root),files=len(values),bytes=sum(v['bytes'] for v in values.values()),
  full_census_sha256=hashlib.sha256(json.dumps(values,sort_keys=True,separators=(',',':')).encode()).hexdigest())
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
      'isolated unoptimized final control/resource binding')
 output=D/'controls-resources-qualification-v1';output.mkdir(exist_ok=False)
 receipts_path=B/'retained2478-control-resource-processes-v1.json'
 receipts=document(receipts_path)
 process={name:validate_process(row,1 if name in ('failed_control_pure_v1','failed_resource_pure_v1') else 0)
          for name,row in receipts['processes'].items()}
 need(set(process)=={'original_control_native_v1','failed_control_pure_v1','control_native_v2',
   'control_pure_v2','resource_native_v1','failed_resource_pure_v1','resource_pure_v2'},'all original successful and failed process records')
 need('not \'Payload\'' in receipts['processes']['failed_control_pure_v1']['streams']['stderr']['text'],
      'preserved first protocol-module identity reader failure')
 need("has no attribute 'attempt'" in receipts['processes']['failed_resource_pure_v1']['streams']['stderr']['text'],
      'preserved first missing original attempted-frame reader failure')
 build=native.bind(C/'paired-v1/native-first/heptatorch',C/'paired-v1/report.json')
 need(build['source_sha256']=='bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7'
      and build['native_sha256']=='6dc0901546bd53d49c0fba0d8b36f417f8e3f289bffdf3fee3685564b031b83d','only exact2478 native/source')
 recipes=native.cases.cases();actual,reference=native.reader.read(E,recipes)
 need(len(recipes)==len(actual)==1908,'complete immutable actual1908 retained reference')
 control_root=D/'controls12-native-v2';control_path=control_root/'report.json'
 pure_path=D/'controls12-pure-v2/report.json';control,pure=document(control_path),document(pure_path)
 need(control['status']=='PASS_RETAINED_NATIVE12_HANDLE_LIFETIME_AND_ENDPOINT_CONTROLS'
      and pure['status']=='PASS_COMPLETE_RETAINED12_HANDLE_LIFETIME_RAW_REPLAY','both original complete lifecycle gates successful')
 controls=dict(cases=12,held_gradient_cases=8,private_intermediate_cases=4,old_endpoint_refusals=64,
  public_held_gradients=32,backwards=48,frames=456,owner_observations=572,rollback_frames=172)
 exact_counts(control,controls);exact_counts(pure,controls)
 need(control['results']==pure['results'] and control['population_sha256']==pure['population_sha256']
      and control['all_owners_reclaimed'] is pure['all_owners_reclaimed'] is True,
      'entire lifecycle observations reconstruct with full reclamation')
 need(pure['complete_owner_bytes_read']==sum(s['complete_owner_bytes_read'] for s in pure['sessions'])==399841728,
      'all complete lifecycle Owner bytes read')
 control_inventory=inventory_check(control_root,pure)
 inverses=[document(D/name/'source-inverse.json') for name in ('controls12-native-v2','controls12-pure-v2')]
 need(inverses[0]==inverses[1] and inverses[0]['complete_original_inverse']
      and inverses[0]['all_native_lifetime_and_numerical_predicates_unchanged'],
      'both complete protocol-module identity source inverses')
 resource_root=D/'resources4-native-v1';resource_path=resource_root/'report.json'
 resource_pure_path=D/'resources4-pure-v2.json';resource,read=document(resource_path),document(resource_pure_path)
 need(resource['status']=='PASS_NATIVE_RETAINED2478_FOUR_RESOURCE_RECOVERIES'
      and read['status']=='PASS_COMPLETE_RETAINED2478_RESOURCE_OWNER_MAPPING_AND_ACTUAL_GRADIENT_READBACK'
      and resource['failures']==[],'all four native allocation refusals and complete readback successful')
 resource_counts=dict(frames=158,owner_observations=155,rollback_frames=13,
  actual_allocation_refusals=4,identical_request_recoveries=4,transaction_entry_controls=1,
  bounded_transaction_backward_cases=3,existing_gradient_replacement_cases=1)
 exact_counts(resource,resource_counts)
 for key in ('frames','owner_observations','rollback_frames'):
  need(read[key]==resource[key] and read[key]==sum(s[key] for s in read['sessions']),
       'all original resource-frame population reproduced')
 need(read['allocation_refusals']==read['identical_request_recoveries']==4
      and all(case['all_owners_reclaimed'] and case['actual_error']==3 and case['whole_owner_and_pointer_rollback']
              and case['whole_kernel_mapping_rollback'] for case in resource['cases']),
      'all four literal status3 complete Owner and kernel mapping rollbacks and reclamation')
 need(resource['cases'][2]['existing_gradients_before_refusal'] is not None
      and resource['cases'][3]['shared_version']['all_four_native_tensors_share_one_version'],
      'replacement of all existing gradients and actual shared-Version mutation are observed')
 resource_inventory=inventory_check(resource_root,read)
 for report in (control,pure,resource):
  need(report['build']==report['post_execution_build']==build and report['reference']==reference,
       'same exact image, every paired product and entire actual reference for each gate')
 need(read['build']==build and read['reference']==reference,'same image and reference in complete resource replay')
 for report in (control,resource):
  need(all(native.identity(Path(p))==pin for p,pin in report['sources'].items()),'every complete actual producer remains unchanged')
 resource_inverse=document(D/'resources4-pure-v2-source-inverse.json')
 need(resource_inverse['complete_original_resource_reader_inverse']
      and resource_inverse['complete_original_attempt_class_unchanged']
      and resource_inverse['original_numerical_and_resource_predicates_changed'] is False,
      'complete original attempt and resource reader predicates unchanged')
 need(resource_inverse['successful_complete_reader_output']==file(resource_pure_path),
      'new attempted-frame wrapper binds the entire completed original reader output')
 resource_sources=D/'source/tests/rankn_strided_retain_grad_resources_v1'
 need(native.identity(resource_sources/'read_v2.py')==resource_inverse['wrapper']
      and native.identity(resource_sources/'basis-read.py')==read['complete_reader_basis']
      and native.identity(resource_sources/'read-edits.json')==read['complete_reader_edits']
      and file(resource_sources/'read.py')==resource_inverse['original_wrapper'],
      'all complete appended and historical resource reader bytes remain bound')
 post=native.bind(C/'paired-v1/native-first/heptatorch',C/'paired-v1/report.json')
 need(post==build and native.reader.read(E,recipes)[1]==reference,'complete build and reference unchanged after final binding')
 result=dict(schema='heptatorch.retained2478.lifecycle-and-resources.qualification.v1',
  status='PASS_COMPLETE_RETAINED2478_LIFECYCLE12_AND_RESOURCE4_QUALIFICATION',
  source_sha256=build['source_sha256'],native_sha256=build['native_sha256'],
  build_report=build['build_report'],complete_build_recheck_sha256=hashlib.sha256(
      json.dumps(build['complete_build_recheck'],sort_keys=True,separators=(',',':')).encode()).hexdigest(),
  whole_build_before_after_equal=True,actual_reference_population=1908,actual_reference_population_sha256=native.cases.digest(recipes),
  actual_reference_reexecuted=False,processes=process,process_originals=file(receipts_path),
  lifecycle=dict(**controls,population_sha256=control['population_sha256'],native_report=file(control_path),
   pure_report=file(pure_path),original_inventory=control_inventory,complete_owner_bytes_read=pure['complete_owner_bytes_read'],
   source_inverse=inverses[0],all_owners_reclaimed=True,additional_Torch_numerical_population=False),
  resources=dict(**resource_counts,native_report=file(resource_path),pure_report=file(resource_pure_path),
   original_inventory=resource_inventory,complete_owner_bytes_read=read['complete_owner_bytes_read'],
   complete_kernel_process_files=read['complete_kernel_process_files'],complete_mapping_observations=read['complete_mapping_observations'],
   resource_source_inverse=resource['resource_derivation']['whole_resource_inverse'],
   attempted_reader_source_inverse=resource_inverse,compiled_allocation_contract=resource['allocation_contract'],
   internal_specific_allocation_instruction_qualified=False,all_owners_reclaimed=True),
  preserved_failures=[dict(path=str(D/'controls12-pure-v1'),cause='duplicate protocol module Payload identity',native_math_failure=False),
   dict(path=str(D/'resources4-pure-v1.json'),output_created=False,cause='resource Replay lacked original attempt method',native_math_failure=False)],
  all_original_frozen_sources_and_evidence_unchanged=True,full1908_and_inherited4984_qualification_transferred=False,
  full_pytorch_rewrite_complete=False,producer=file(Path(__file__).resolve()))
 with (output/'qualification.json').open('x') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
 print(json.dumps({k:result[k] for k in ('status','source_sha256','native_sha256')},sort_keys=True),flush=True)
if __name__=='__main__':main()
