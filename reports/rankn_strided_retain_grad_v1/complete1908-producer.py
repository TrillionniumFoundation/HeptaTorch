#!/usr/bin/env python3
"""Join the complete retained1908 originals, custody, strict build and terminal processes."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

B=Path('/data/heptatorch-26f138-recovery/native_gap')
D=B/'retained2478-gates-draft-v1'
C=B/'retained2478-candidate01'
O=B/'retained1908-baseline2436-v2'
E=B/'retained1908-reference-v1/actual-reference-v1'
OUTPUT=D/'qualification1908-v1'
POPULATION='26d340c3e9f638449eb959a088cafb7f0fa5a856d2d915c5ad5e88f5218e6542'
SOURCE='bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7'
IMAGE='6dc0901546bd53d49c0fba0d8b36f417f8e3f289bffdf3fee3685564b031b83d'
EXPECTED=dict(cases_attempted=1908,cases_completed=1908,full_agreements=1908,actual_mismatches=0,capture_failures=0,
 view_constructions=4248,retention_calls=11880,retention_success=11880,retention_refusals=0,
 backward_calls=7632,backward_success=7632,backward_refusals=0,mutation_calls=930,gradient_clear_calls=1908,
 complete_frame_rollback_attempts=26598,stale_refusals=24498)

def need(value,rule):
 if not value:raise ValueError(rule)

def raw(path):
 path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary whole original')
 value=path.read_bytes();after=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(before)==fields(after) and len(value)==before.st_size,'complete stable original bytes through EOF')
 return value

def identity(path):
 value=raw(path);return dict(bytes=len(value),sha256=hashlib.sha256(value).hexdigest())

def pin(path):return dict(path=str(path),**identity(path))

def document(path):return json.loads(raw(path))

def main():
 need(not OUTPUT.exists(),'independent final qualification without replacement')
 path=D/'source/tests/rankn_strided_retain_grad_v1/replay.py'
 need(identity(path)['sha256']=='4d0f7445f9df581eb4a61c9e62986bb228fb3c2e136c4ad29098195537b16ef9','entire frozen actual pure producer')
 spec=importlib.util.spec_from_file_location('complete_retained1908_qualification_reader',path)
 replay=importlib.util.module_from_spec(spec);spec.loader.exec_module(replay);native=replay.native
 build=native.bind(C/'paired-v1/native-first/heptatorch',C/'paired-v1/report.json')
 need(build['source_sha256']==SOURCE and build['native_sha256']==IMAGE,'only exact complete2478 image')
 recipes=native.cases.cases();observed,reference=native.reader.read(E/'reference',recipes)
 need(len(recipes)==len(observed)==1908 and native.cases.digest(recipes)==POPULATION,'entire unchanged actual population')
 files={
  'native':D/'native1908-v1/report.json','pure':D/'pure1908-v1/report.json','negative':D/'negative1908-v1/report.json',
  'old_native':O/'native-v1/report.json','old_pure':O/'pure-v1/report.json',
  'actual_reference':E/'reference/report.json','actual_custody':E/'report.json',
  'actual_pure_reference':E/'reference-reader.json',
  'control_resources':D/'controls-resources-qualification-v1/qualification.json',
  'processes':B/'retained2478-complete1908-processes-v1.json',
 }
 docs={k:document(p) for k,p in files.items()};pins={k:pin(p) for k,p in files.items()}
 n,p,negative,old,oldpure=(docs[k] for k in ('native','pure','negative','old_native','old_pure'))
 need(n['status']=='PASS_NATIVE1908_RETAINED_NONLEAF_GRADIENT_DIFFERENTIAL'
  and p['status']=='PASS_COMPLETE_NATIVE1908_RETAINED_RAW_READBACK'
  and negative['status']=='PASS_RETAINED1908_CHANGED_NONLEAF_CASE_AND_COUNT_REJECTED','all original native/pure/negative reports pass')
 need(n['counts']==p['counts']==EXPECTED and n['failures']==[] and n['native_executed'] is True
  and n['retained_nonleaf_gradients_qualified'] is True and n['host_tensor_arithmetic'] is False
  and n['actual_torch_executed_this_run'] is False,'complete actual first-order1908 differential without a host oracle')
 need(n['population_sha256']==p['population_sha256']==POPULATION
  and n['population_coverage']==native.cases.coverage(recipes),'exact complete original coverage')
 need(n['build']==n['post_execution_build']==p['build']==negative['build']==build
  and n['reference']==p['reference']==negative['reference']==reference,'same complete build and actual reference before/after every gate')
 need(len(n['sessions'])==len(p['sessions'])==1908 and [s['directory'] for s in n['sessions']]==['case-%04d'%i for i in range(1908)],
  'all and only1908 original native children')
 for key,expected in [('frames',167340),('owner_observations',259014),('rollback_frames',51096)]:
  need(n[key]==p[key]==sum(s[key] for s in n['sessions'])==sum(s[key] for s in p['sessions'])==expected,'all '+key+' independently reconstructed')
 need(all(s['exit_code']==0 and s['stdout_EOF'] is True and s['stderr_EOF'] is True for s in n['sessions']),
  'every native child terminated without truncated streams')
 need(p['complete_original_files']==len(p['original_inventory'])==171483
  and p['complete_owner_bytes_read']==sum(s['complete_owner_bytes_read'] for s in p['sessions'])==181184183136,
  'every original file and complete logical Owner byte was read by the original pure reader')
 need(identity(D/'native1908-v1/cases.jsonl.gz')==n['complete_cases']
  and p['original_report']==negative['original_native_report']==identity(files['native']),
  'complete compressed native case container and original report bind every reader')
 need(p['original_inventory']==negative['original_inventory'] and negative['original_evidence_unchanged'] is True
  and negative['comparator_source_changed'] is False and negative['native_executed'] is False,
  'negative controls bind the same full original evidence and unchanged comparator')
 expected_changes={'changed-case-observation':['cases.jsonl.gz','report.json'],'changed-report-count':['report.json']}
 need(len(negative['controls'])==2 and {v['control'] for v in negative['controls']}==set(expected_changes),'exact two original private-copy controls')
 controls=[]
 for control in negative['controls']:
  label=control['control'];private=control['private_inventory'];original=negative['original_inventory']
  changed=sorted(name for name in original if private[name]!=original[name])
  need(set(private)==set(original) and changed==control['changed_files']==expected_changes[label]
   and control['unchanged_files']==171483-len(changed),'every private file is bound; only the declared files changed')
  need(control['status']=='PASS_CHANGED_EVIDENCE_REJECTED' and control['exit_code']==1
   and control['stdout_EOF'] is True and control['stderr_EOF'] is True,'both original readers rejected at the declared predicate')
  directory=D/'negative1908-v1'/label
  need(identity(directory/'stdout.bin')==control['stdout'] and identity(directory/'stderr.bin')==control['stderr']
   and control['expected_reason'] in raw(directory/'stderr.bin').decode()
   and not (directory/'rejected-reader-output/report.json').exists(),'actual complete rejected reader streams and no successful report')
  controls.append({k:control[k] for k in ('control','status','changed_files','unchanged_files','exit_code','expected_reason','stdout','stderr')})
 for name,pin0 in n['sources'].items():
  current=native.ROOT/name;saved=D/'native1908-v1/producer'/name
  need(identity(current)==identity(saved)==pin0 and raw(current)==raw(saved),'all original current and saved native producers remain equal')
 for report in (p,negative):
  need(all(identity(path)==value for path,value in report['reader_sources'].items()),'every whole original pure/negative source remains unchanged')
 need(old['status']=='OPEN_OLD2436_RETAINED_GRADIENT_DIFFERENTIAL'
  and oldpure['status']=='PASS_COMPLETE_OLD2436_RETAINED_BASELINE_RAW_READBACK'
  and old['counts']==oldpure['counts'] and old['failures']==[],'old actual failure baseline is completely preserved and independently read')
 need(old['counts']['cases_completed']==1908 and old['counts']['full_agreements']==0
  and old['counts']['actual_mismatches']==103890 and old['counts']['retention_refusals']==11880
  and old['counts']['backward_success']==7632 and old['counts']['capture_failures']==0,'all original old-image differences remain visible')
 need(old['reference']==oldpure['reference']==reference and old['population_sha256']==POPULATION
  and old['build']['native_sha256']=='702c14c063f75f6a00c39a1417637b0bab36e3e44aafdcfb0608fcde424e2c21'
  and old['build']['source_sha256']=='3ab2ff79f720e0b5d1db364939b6c4ddd791e42ab50277c1584dd1b9ba1b65a7',
  'same exact actual population on the immutable old2436 image')
 need(oldpure['complete_original_files']==109630 and oldpure['complete_owner_bytes_read']==179547110496,
  'all original failed-baseline Owner bytes independently read')
 for key,expected in [('frames',132276),('owner_observations',256854),('rollback_frames',84192)]:
  need(old[key]==oldpure[key]==sum(s[key] for s in old['sessions'])==expected,'all old baseline '+key)
 actual,outer,actual_pure=(docs[k] for k in ('actual_reference','actual_custody','actual_pure_reference'))
 need(outer['status']=='PASS_COMPLETE1908_ACTUAL_RETAINED_NONLEAF_REFERENCE_AND_PRIVATE_CUSTODY'
  and outer['actual_torch_executed'] is True and outer['native_executed'] is False and outer['inputs_unchanged'] is True
  and outer['exclusive_lock']['held_across_all_stages'] is True,'actual independent Torch collection with complete private custody')
 need(actual['counts']==outer['actual_counts']==actual_pure['counts']==dict(success=1908,error=0,backward_success=7632,backward_error=0)
  and actual_pure==reference and actual_pure['population_sha256']==POPULATION,'full actual reference and complete actual pure-reader identity')
 need(raw(E/'environment-before.json')==raw(E/'environment-after.json') and document(E/'environment-before.json')==outer['private_environment']
  and raw(E/'inputs-before.json')==raw(E/'inputs-after.json'),'all private environment and complete producer inputs unchanged across collection')
 environment=outer['private_environment']
 need(environment['installation_files']==17482 and environment['wheel_members']==12567
  and environment['wheel']['sha256']=='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3',
  'the actual desktop private environment is independently identified, not confused with cloud17643')
 reference_processes=[]
 for label in ('environment-before','actual-reference','reference-reader','environment-after'):
  receipt=document(E/(label+'.process.json'))
  need(receipt['returncode']==0 and receipt['stdout_eof'] is True and receipt['stderr_eof'] is True
   and receipt['timed_out'] is False and receipt['cleanup_performed'] is False,'every actual reference subprocess really completed')
  need(identity(E/(label+'.stdout'))==receipt['stdout'] and identity(E/(label+'.stderr'))==receipt['stderr']
   and receipt['stderr']['bytes']==0,'all complete original private-reference process streams')
  reference_processes.append(dict(label=label,receipt=pin(E/(label+'.process.json')),returncode=0,stdout=receipt['stdout'],stderr=receipt['stderr']))
 process_docs=docs['processes'];need(set(process_docs['runs'])=={'native','pure','negative','old-native','old-pure'},'complete five terminal coordinator identities')
 process_summary={}
 for label,record in process_docs['runs'].items():
  status,streams=record['status'],record['streams']
  need(status['state']=='succeeded' and status['exit_code']==0 and status['timed_out'] is False
   and status['cancelled'] is False and status['output_complete'] is True and status['output_durable'] is True
   and status['terminal_publication_confirmed'] is True,'authoritative actual terminal completion for '+label)
  need(status['job_id']==streams['job_id'],'same durable native process identity')
  for stream_name in ('stdout','stderr'):
   stream=streams[stream_name];value=bytes.fromhex(stream['bytes_hex'])
   need(stream['offset']==0 and stream['eof'] is True and stream['next_offset']==stream['size']==len(value)
    and value==stream['text'].encode() and status['log_bytes'][stream_name]['seen']==len(value)
    and status['log_bytes'][stream_name]['stored']==len(value),'every actual terminal stream byte and EOF for '+label)
  need(streams['stderr']['size']==0,'zero original coordinator stderr')
  process_summary[label]=dict(job_id=status['job_id'],exit_code=0,both_EOF=True,stdout_bytes=streams['stdout']['size'],stderr_bytes=0)
 control=docs['control_resources']
 need(control['status']=='PASS_COMPLETE_RETAINED2478_LIFECYCLE12_AND_RESOURCE4_QUALIFICATION'
  and control['source_sha256']==SOURCE and control['native_sha256']==IMAGE
  and control['actual_reference_population_sha256']==POPULATION,'same-image completed lifecycle/resource qualification')
 for group in ('lifecycle','resources'):
  for which in ('native_report','pure_report'):
   binding=control[group][which];need(pin(binding['path'])==binding,'every original lifecycle/resource report unchanged')
 need(control['lifecycle']['cases']==12 and control['resources']['actual_allocation_refusals']==4
  and control['resources']['identical_request_recoveries']==4,'all declared lifetime and genuine OOM recovery controls')
 post=native.bind(C/'paired-v1/native-first/heptatorch',C/'paired-v1/report.json')
 need(post==build and native.reader.read(E/'reference',recipes)[1]==reference,'full source/products and actual reference stable after final join')
 need(all(pin(path)==pins[name] for name,path in files.items()),'all whole original reports unchanged after complete reading')
 OUTPUT.mkdir()
 (OUTPUT/'final-build-recheck.json').write_text(json.dumps(build,sort_keys=True,indent=2)+'\n')
 scope='Exact2478 first-order finite F32 chained as_strided retained nonleaf gradients, rank5..64, the complete frozen1908 population; no qualification transfer to2479 or2504.'
 result=dict(schema='heptatorch.retained2478.complete1908.qualification.v1',status='PASS_COMPLETE_RETAINED1908_ACTUAL_NATIVE_PURE_AND_NEGATIVE',
  scope=scope,source_sha256=SOURCE,native_sha256=IMAGE,population_sha256=POPULATION,
  counts=EXPECTED,population_coverage=n['population_coverage'],frames=n['frames'],owner_observations=n['owner_observations'],rollback_frames=n['rollback_frames'],
  all_1908_native_children_reclaimed=True,complete_original_files=p['complete_original_files'],
  complete_original_physical_bytes=p['complete_original_bytes'],complete_owner_bytes_read=p['complete_owner_bytes_read'],
  negative_controls=controls,all_original_reports=pins,terminal_processes=process_summary,actual_reference_processes=reference_processes,
  actual_reference=dict(cases=1908,backward_success=7632,reference=reference,private_environment=environment),
  old2436_failure_baseline=dict(status=old['status'],counts=old['counts'],complete_original_files=oldpure['complete_original_files'],
   complete_owner_bytes_read=oldpure['complete_owner_bytes_read'],frames=old['frames'],owner_observations=old['owner_observations'],rollback_frames=old['rollback_frames'],
   original_reports_preserved=True,raw_path=str(O/'native-v1'),pure_path=str(O/'pure-v1')),
  same_image_lifecycle_and_resources=dict(qualification=pins['control_resources'],lifecycle=control['lifecycle'],resources=control['resources']),
  final_build_recheck=pin(OUTPUT/'final-build-recheck.json'),whole_build_before_after_equal=True,
  preserved_reader_failures=control['preserved_failures'],frozen_sources_modified=False,reference_population_modified=False,
  native_reexecuted_by_aggregator=False,Torch_reexecuted_by_aggregator=False,host_tensor_arithmetic=False,
  complete_original_reports_read_by_aggregator=True,
  inherited4984_qualified_by_this_report=False,success_transferred_to_other_image=False,full_pytorch_rewrite_complete=False,
  producer=pin(Path(__file__).resolve()))
 (OUTPUT/'qualification.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ('status','counts','frames','owner_observations','rollback_frames','complete_original_files','complete_owner_bytes_read')},sort_keys=True),flush=True)

if __name__=='__main__':main()
