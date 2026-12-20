#!/usr/bin/env python3
"""Verify every retained history-v2 execution and control record."""
import argparse,gzip,hashlib,json,stat
from pathlib import Path
GOLD={
 'proof.json':dict(bytes=1299282,sha256='f1267d5ce7b457eb96789c18daca8abba44db4ed44e53ec2a6b1d4779cba4fc1'),
 'original-controls/report.json':dict(bytes=12366,sha256='b09dc4f82c603a0f686c264fa290f20be2f95ea025078cdbfcc7bb5316c280ac'),
 'new-controls/report.json':dict(bytes=11555,sha256='3db0cff83aba68446117953752d7b60faff975f863439af2bd00681374f8f1da'),
 'layout-controls/report.json':dict(bytes=15132,sha256='0f3826a5f620026a6bb3cdbdf5530040c9623a848d430e75be660962b8be54d5')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();t=p.lstat()
 assert(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 return b
def js(p):return json.loads(read(p))
def assertion_flags(value):
 for name in('native_executed','Torch_executed','source33_admitted','whole_original35_qualified','default_runtime_promoted','global_memory_induction_complete'):
  if name in value:assert value[name]is False,name

def controls(out):
 original=js(out/'original-controls/report.json');new=js(out/'new-controls/report.json');layout=js(out/'layout-controls/report.json')
 assert original['controls']==18 and new['controls']==16 and layout['controls']==26
 assert original['source_hash_failure_used_as_semantic_rejection']is False
 assert new['source_hash_failure_used_as_semantic_rejection']is False
 for i,row in enumerate(original['complete_rows']):
  d=out/'original-controls'/('%02d-'%i+row['label'])
  assert js(d/'report.json')==row
  assert pin(read(d/'original.hepta'))==row['original']
  assert pin(read(d/'mutated.hepta'))==row['mutated']and row['original']!=row['mutated']
  assert row['expected_rejection']in row['observed_rejection']
  assert row['semantic_mutation_rejected']is True and row['source_identity_gate_intentionally_not_used']is True
 for i,row in enumerate(new['complete_rows']):
  d=out/'new-controls'/('%02d-'%i+row['case']if i<12 else row['case'])
  assert js(d/'report.json')==row
  suffix='hepta'if i<12 else'py'
  assert pin(read(d/('original.'+suffix)))==row['original']
  assert pin(read(d/('mutated.'+suffix)))==row['mutated']and row['original']!=row['mutated']
  assert any(x in row['observed_rejection']for x in row['expected_rejections'])
  assert row['semantic_rejection']is True and row['source_hash_gate_not_used']is True
  if i>=12:assert row['complete_mutated_module_actually_imported']is True
 accepted=rejected=0;owner_bytes=0
 for i,row in enumerate(layout['complete_rows']):
  d=out/'layout-controls'/('%02d-'%i+row['case']);assert js(d/'report.json')==row
  value=row['input'];assert row['all_expected_outcomes_met']is True and row['native_executed']is False
  if value['kind']=='owner':
   raw=read(d/'complete-owner.bin.gz');assert pin(raw)==value['compressed'];whole=gzip.decompress(raw)
   assert pin(whole)==value['owner'];owner_bytes+=len(whole)
  else:assert value['kind']=='model'and pin(read(d/'declared-layout.json'))==value['layout']
  if row['expected']=='PASS':
   assert row['observed']=='PASS';assert pin(read(d/'admission.json'))==value['admission'];admit=js(d/'admission.json')
   assert admit['status']=='PASS_CONDITIONAL_RESOLVED_PHYSICAL_LAYOUT'and admit['allocation_ownership_and_initialized_objects_proved']is False
   accepted+=1
  else:assert row['expected']in row['observed'];rejected+=1
 assert(accepted,rejected)==(8,18)and(layout['accepted'],layout['rejected'])==(accepted,rejected)
 assert layout['old_shifted_base_count_counterexample_retained_as_rejection']is True
 return dict(semantic_original=18,semantic_new_hia=12,semantic_new_models=4,layout_cases=26,layout_accepted=8,layout_rejected=18,complete_fixture_owner_bytes=owner_bytes)

def execution(base,actual_name,control_name):
 out=base/actual_name;control=base/control_name;report=js(out/'report.json')
 assert report['status']=='PASS_CONDITIONAL_HISTORY_RELEASE_V2_WITH_EXPLICIT_LAYOUT'
 assert report['all_input_physical_identities_bytes_modes_unchanged']is True
 assert(report['complete_hia_bodies'],report['rebind_segments'],report['rebind_blocks'],report['actual_control_count'],report['source_files'])==(15,3,27,60,66)
 assertion_flags(report)
 assert report['old_v1_claim_requalified']is False and report['raw_v1_custody_incomplete']is True
 for path,want in GOLD.items():assert pin(read(out/path))==want
 assert read(out/'inputs-before.json')==read(out/'inputs-after.json')
 before=js(out/'inputs-before.json');assert len(before)==66 and len({r['path']for r in before})==66
 assert all(len(r['physical'])==7 and r['physical'][3]==1 and r['physical'][4]==r['bytes']for r in before)
 proof=js(out/'proof.json');assert proof['v1_multi_array_stability_claim_withdrawn']is True and proof['old_v1_raw_custody_incomplete']is True
 for field in('caller_layout_premises_discharged','hold_release_imports_composed','global_kind_invariant_proved','general_address_isolation_proved'):assert proof[field]is False
 assert proof['discharged_local_effect_contracts']==[]
 assertion_flags(proof)
 term=js(control/'terminal.json');request=js(control/'request.json')
 assert term['exit_code']==0 and term['timeout']is False and term['exception']is None
 assert term['stdout_EOF']and term['stderr_EOF']and term['stderr']['bytes']==0
 for stream in('stdout','stderr'):assert pin(read(control/stream))==term[stream]
 assert request['timeout_seconds']==300 and request['cwd']=='/'
 assert request['argv'][1:4]==['-I','-S','-B']and request['argv'][-2:]==['--phase','full']
 assert pin(read(base/'supervise.py'))==request['executed_supervisor']
 stdout=json.loads(read(control/'stdout'));assert stdout==report
 source=out/'executed-sources'
 for p in sorted(source.rglob('*')):
  if p.is_dir():continue
  assert read(p)==read(base/p.relative_to(source))
 counts=controls(out)
 return dict(actual=actual_name,control=control_name,report=pin(read(out/'report.json')),terminal=pin(read(control/'terminal.json')),proof=GOLD['proof.json'],input_count=66,control_verification=counts,actual_elapsed_seconds=term['elapsed_seconds'],historical_physical_identity_only=True)

def verify(root):
 root=Path(root).absolute()
 a=execution(root/'history-v2','actual-v1','actual-v1-control')
 b=execution(root/'independent-v2/repository','independent-full-v1','independent-full-v1-control')
 independent=js(root/'independent-v2/independent-review.json')
 assert independent['status']=='PASS_ALL_FROZEN_SOURCES_AND_FOUR_WHOLE_REPORTS'and independent['gold_reports']==GOLD
 assert independent['original_files_unchanged']==275 and independent['all_60_controls_reexecuted']is True
 for row in js(root/'independent-v2/copy.json')['rows']:
  p=root/'history-v2'/row['relative'];q=root/'independent-v2/repository'/row['relative']
  assert read(p)==read(q)and pin(read(p))=={k:row[k]for k in('bytes','sha256')}
  assert stat.S_IMODE(p.stat().st_mode)==stat.S_IMODE(q.stat().st_mode)==row['mode']
 loss=js(root/'history-v2/retained-history/reset-custody.json')
 assert loss['complete_raw_custody_retained']is False and loss['archive_or_parts_published_to_git']is False
 assert loss['new_execution_may_replace_lost_original_qualification']is False
 assert loss['archive']==dict(bytes=4586904,sha256='e6dd0bb9c01ea6847496626f75d0403d7f736aa186acb834a2c4838e83c4f45d')
 for name in('run_proof.py','PROOF.md','source/history_release_effects.py','source/physical_layout_v2.py','source/history_release_v1.py','source/ssa_paths.py'):
  assert read(root/'history-v2'/name)==read(root/'independent-v2/repository'/name)
 return dict(schema='heptatorch.history-release-v2.complete-record-verification.v1',status='PASS_ALL_COMPLETE_PRESERVED_HISTORY_V2_RECORDS',executions=[a,b],gold_reports=GOLD,actual_controls_replayed_in_original_runs=120,old_v1_raw_custody_incomplete=True,old_v1_claim_requalified=False,source33_admitted=False,whole_original35_qualified=False,default_runtime_promoted=False,global_memory_induction_complete=False,native_executed=False,Torch_executed=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--originals',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 result=verify(a.originals);raw=enc(result)
 with a.output.open('xb')as f:f.write(raw)
 print(json.dumps({'status':result['status'],'verification':pin(raw)},sort_keys=True))
if __name__=='__main__':main()

