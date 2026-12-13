from pathlib import Path
import collections,hashlib,json
ROOT=Path('/workspace/scratch/96be4b2d4f31/root_selected_native43_reports_v1')
SOURCE='a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08'
NATIVE='d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c'
BUILD='1e162e9670cac5e1fd228959e5483ae89d49f693f432892602bdc7d2b8b28f78'
def need(v,m):
 if not v:raise AssertionError(m)
def read(name,size,pin):
 raw=(ROOT/name).read_bytes();need(len(raw)==size and hashlib.sha256(raw).hexdigest()==pin,'whole report identity '+name)
 return json.loads(raw),dict(bytes=len(raw),sha256=pin,git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
l,lp=read('live32-report.json',7459194,'11d0691c1d8869f39b3d202b9a8dea838787e60d69f2b87b81022ab394fdefcb')
g,gp=read('generator11-report.json',5785619,'74e2d6b1b834b1981432cbf5adb3bfd1393fb915a6d6ebc94ea731d43b255002')
for x in (l,g):
 need(x['source_sha256']==SOURCE and x['native_sha256']==NATIVE and x['native_executed']is True,'actual source/native')
 need(x['all_inputs_unchanged']is True and x['full_pytorch_rewrite_complete']is False,'finite exact unchanged-input scope')
need(l['status']=='PASS'and l['cases']==l['expected_cases']==32 and l['frames']==2132,'live32 exact denominator')
need(l['actual_build_sha256']==BUILD and l['functions']==1445 and l['units']==28,'actual live32 cold build')
need(l['failures']==[]and l['changed_inputs']==[]and l['old_pass_transferred']is False,'original live32 failures empty')
need(l['original_comparison_source_unchanged']is True and l['Torch_executed']is True and l['oracle_provenance_checks']==11,'original actual live comparator')
readback=l['readback']
for k,v in dict(cases=32,frames=2132,native_sessions=32,native_exit_zero_count=32,native_EOF_count=64,
 owner_snapshots=4264,serialized_state_bytes=1137600,exact_binary32_words=17455,
 oracle_provenance_checks=11,original_partial_backward_prefixes=4,original_uniform_refusals=1).items():need(readback[k]==v,'live32 whole readback '+k)
need(readback['actual_Torch_reference']is True and readback['full_private_allocation_transition_ledger_claimed']is False,'live32 reference scope')
e=l['execution'];need(e['started']and e['exit_code']==0 and e['stdout_EOF']and e['stderr_EOF']and e['stderr_bytes']==0,'actual live32 original child terminal')
need(e['cleanup_errors']==[]and e['running_descendants_after_cleanup']==[]and not e['forced_cleanup'],'original live32 complete cleanup')
need(len(l['inputs'])==21574,'all original live32 input bindings')
need(l['live_reference_stderr_admission']['native_stderr_rule_unchanged']is True and l['live_reference_stderr_admission']['stderr_bytes']==0,'full unchanged stderr rule')
need(g['status']=='PASS_SELECTED_GROUP_ONLY'and g['selected_group']=='native11'and set(g['groups'])=={'native11'}and g['cases']==11,'only selected original11')
need(g['build_sha256']==BUILD and g['error']is None and not g['Torch_executed'],'Generator selected original native scope')
for k in ('historical_runtime_PASS_transferred','production_rng_or_owner_in_python','source_or_expected_numerical_values_modified',
 'full_private_tensor_allocation_transition_ledger_claimed','generator_tensor_handle_interoperability_claimed'):need(g[k]is False,'no unclaimed Generator scope '+k)
need(set(g['inputs'])==set(g['input_checks_after_execution'])and len(g['inputs'])==747 and all(v is True for v in g['input_checks_after_execution'].values()),'all747 final whole inputs')
n=g['groups']['native11'];need(n['status']=='PASS'and n['error']is None and n['native_executed']is True and n['Torch_executed']is False,'actual native11')
for k,v in dict(cases=11,frames=1715,exact_output_values=121611,full_rng_state_checks=471,full_pool_failure_rollbacks=72).items():need(n[k]==v,'original native11 exact count '+k)
children=n['native_children'];need(len(children)==5 and len({x['pid']for x in children})==5,'five distinct actual native children')
statuses=collections.Counter();families=collections.Counter();frames=0;owners=0
for child in children:
 need(child['started']is True and child['initialization_error']is None,'original child initialized')
 need(child['expected_image_sha256']==child['proc_exe_sha256']==NATIVE,'actual per-child mapped image')
 need(child['frames_completed']==len(child['frames']),'all child frames complete')
 for i,f in enumerate(child['frames']):
  need(f['index']==i and f['original_call_returned']is True and f['early_stdout_EOF']is False and f['error']is None,'every complete native frame')
  need(f['generator_reply_bound_to_full_physical_owner']is True,'every native reply Owner binding')
  statuses[str(f['actual_status'])]+=1;frames+=1
  for side in ('owner_before','owner_after'):
   o=f[side];need(o['passed']is True and o['error']is None,'every full original Owner witness')
   need(all(k in o for k in ('control_raw','raw','decoded','verification')),'complete physical Owner identity rows')
   families[o['family']]+=1;owners+=1
 need(len(child['communications'])==1 and len(child['close_calls'])==1,'each original complete terminal witness')
 c=child['communications'][0];need(c['exit_code']==0 and c['error']is None and c['stdout_EOF']and c['stderr_EOF']and c['stdout_bytes']==0 and c['stderr_bytes']==0,'both terminal EOF and actual exit')
 c=child['close_calls'][0];need(c['error']is None and c['returned']is True and c['failed_argument']is False,'original close succeeded')
need(frames==1715 and owners==3430,'every Generator frame/Owner pair')
refs=n['independent_reference_processes'];need(len(refs)==98 and [x['index']for x in refs]==list(range(98)),'whole98 independent reference processes')
for p in refs:need(p['error']is None and p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['production_runtime']is False,'every independent reference completed')
a=g['source_adaptations'];need(a['all_inputs_unchanged']is True and a['original11_and59_expected_values_refusals_assertions_unchanged']is True and a['original_historical_reports_or_PASS_transferred']is False,'original numerical assertions preserved')
q=a['files']['qualify.py'];need(q['whole_file_inverse_exact']is True and q['comparisons_expectations_or_case_bodies_changed']is False and q['reference_compiler_private_TMPDIR_only']is True and q['derived_sha256']=='55b5607db471720e939c73705d05f4755a7f5285ba25d823fc964fd85094387c','exact minimal TMPDIR repair')
result=dict(schema='heptatorch.root.selected-native43-complete-report-validation.v1',status='PASS_COMPLETE_SELECTED_LIVE32_AND_GENERATOR11_REPORTS',
 source_sha256=SOURCE,native_sha256=NATIVE,build_sha256=BUILD,
 live32=dict(report=lp,readback=readback,input_bindings=21574,original_child_exit=0,original_compared_report=l['original_report']),
 generator11=dict(report=gp,cases=11,frames=frames,Owner_observations=owners,Owner_families=dict(families),frame_status_counts=dict(statuses),
  exact_values=121611,full_rng_state_checks=471,full_pool_failure_rollbacks=72,native_children=5,independent_reference_processes=98,complete_input_rechecks=747),
 native_reexecuted_by_root=False,reference_reexecuted_by_root=False,original35_failure_preserved=True,
 original24_59_37_not_rerun=True,full_original131_PASS_claimed=False,full_original35_PASS_claimed=False,
 default800_changed=False,full_contract_qualification_added=False,all_main_physical_report_bytes_verified=True,
 underlying_trace_byte_replay_not_performed_by_this_checker=True)
print(json.dumps(result,sort_keys=True,indent=2))
