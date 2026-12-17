"""Freeze exact full controllers, complete report observations and finite reader scopes."""
import ast, copy, hashlib, json
from pathlib import Path
D=Path(__file__).resolve().parent
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def read(name):return json.loads((D/name).read_bytes())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def terminal(record,exit_code=0):
 s=record['status'];assert s['state']==('succeeded' if exit_code==0 else 'failed') and s['exit_code']==exit_code
 assert s['output_complete'] and s['output_durable'] and s['terminal_publication_confirmed'] and not s['timed_out']
 chunks=record.get('chunks',record.get('reads',[record.get('streams')]))
 for channel in ('stdout','stderr'):
  offset=0
  for chunk in chunks:
   row=chunk[channel];b=bytes.fromhex(row['bytes_hex']);assert row['offset']==offset and row['next_offset']==offset+len(b) and b.decode()==row['text'];offset=row['next_offset']
  assert row['eof'] and offset==row['size']==s['log_bytes'][channel]['stored']==s['log_bytes'][channel]['seen']
  assert s['log_synced'][channel] and not s['log_truncated'][channel] and s['log_errors'][channel] is None
 assert s['log_bytes']['stderr']['seen']==0
 return s
def same(row,passing=True):
 s=row['summary'];assert row['whole_original_file_read'] and s['source_sha256']==SOURCE and s['native_sha256']==IMAGE
 if passing:assert s['status'].startswith('PASS')
 return s
def evidence(row):
 return {k:row[k] for k in ('path','bytes','sha256','mode','summary','small_objects','large_objects')}
def simple(row):return {k:row[k] for k in ('path','bytes','sha256','mode','summary')}
def child(row):
 assert row['started'] and row['exit_code']==0 and row['stdout_EOF'] and row['stderr_EOF'] and row['stderr_bytes']==0
 assert not row['forced_cleanup'] and not row.get('timed_out') and not row.get('execution_error') and not row.get('error')
 assert not row['cleanup_errors'] and not row['running_descendants_after_cleanup'] and not row.get('terminated_process_groups')
old=read('predecessor-v2/matrix.json')
contract=read('predecessor-v2/predecessor/fixed-original35-contract.json')
coordinator=(D/'predecessor-v2/predecessor/original-coordinator.py').read_bytes()
assert pin(coordinator)==dict(bytes=120839,sha256='ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618')
groups=next(ast.literal_eval(n.value) for n in ast.parse(coordinator).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='GROUPS' for t in n.targets))
assert list(groups)==[r['name'] for r in contract['groups']]==[r['name'] for r in old['groups']]
assert len(groups)==35 and sum(r['cases'] for r in contract['groups'])==old['cases_total']==16365
assert old['source_sha256']==SOURCE and old['native_sha256']==IMAGE
complete=read('actual-complete-reports-observation.json');cat=read('actual-cat4-complete-reports.json')
assert complete['complete_report_files']==27 and complete['complete_original_report_bytes']==208916206
assert cat['complete_report_files']==3 and cat['complete_original_report_bytes']==1727570
assert complete['numerical_qualification_executed_by_this_observer'] is cat['numerical_qualification_executed_by_this_observer'] is False
latest=read('actual-hist51-sum17-complete-reports.json')
assert latest['complete_report_files']==10 and latest['complete_original_report_bytes']==54839133
reports={**complete['reports'],**cat['reports'],**latest['reports']};controllers=read('new-complete-controllers.json')
signbit=read('signbit-complete-controllers.json');cat_controllers=read('cat4-complete-controllers.json')
for c in controllers.values():terminal(c)
terminal(signbit['successor']);terminal(signbit['original'],1);terminal(cat_controllers['cat4']);terminal(cat_controllers['observer'])
terminal(read('generator-complete-source-preflight-controller.json'))
terminal(read('historical51-complete-actual-authority.json'));terminal(read('sum17-complete-actual-authority.json'))
terminal(read('hist51-sum17-complete-observer-controller.json'))
active=read('active-controller-boundary.json');generator=read('generator-actual-controller.json')
assert generator['status']['state']=='running'
for name in ['metadata10','asstrided16','bf16280','numeric485','sum32','logical147','resource7','half2514','half276','historical51','sum17']:
 assert active['active'][name]['state']=='running'
assert active['active']['half47_source_v4']['state']=='succeeded' and active['active']['half47_source_v4']['exit_code']==0
archives=read('root-publication-notices.json')
assert all(len(r['main_commit'])==40 for r in archives.values())
old_complete={'current35','base270','live32','half_neg','wide_neg','typed_relu','typed_index_select','indexed_f32','forward_nograd','join_forward','spatial_forward'}
assert len(old_complete)==old['standalone_actual_completed_groups']==11
assert sum(r['cases'] for r in old['groups'] if r['name'] in old_complete)==old['standalone_actual_completed_cases']==4306
shared=copy.deepcopy(old['shared_actual_reference_relations'])
v188=reports['public192/qualify']['small_objects']['view_successor'];f188=reports['f64_48/pure']['small_objects']['public_f64_view_successor']
assert v188['reference_sha256']==f188['reference_sha256']==shared['actual188']['sha256']
assert v188['reference_directory']==f188['reference_directory'] and v188['strict_reference_qualified'] and v188['complete_strict_parent_reader_reexecuted'] and f188['strict_reference_qualified']
shared['actual188'].update(status='BOTH_COMPLETE_CURRENT_CONSUMERS_REEXECUTE_IDENTICAL_ACTUAL188_AND_COMPLETE1124_PARENT_JOIN',joined_complete=True,
 complete_consumer_report_identities={n:simple(reports[n]) for n in ['public192/qualify','public192/pure','f64_48/pure']},actual35_group_coordinator_executed=False)
f2541=reports['f64_48/pure']['large_objects']['public_f64_arithmetic_successor']['scalars']
assert f2541['reference_sha256']==reports['public2541/native']['summary']['reference_sha256']==shared['actual2541']['sha256']
assert f2541['actual_Torch_reference_verified'] and not f2541['host_expected_values_computed']
shared['actual2541'].update(status='BOTH_COMPLETE_CURRENT_CONSUMERS_ACCEPT_IDENTICAL_ACTUAL2541',joined_complete=True,actual35_group_coordinator_executed=False)
f405=reports['f64_48/pure']['small_objects']['wide_neg_successor']
assert f405['reference_sha256']==f2541['prior_negation_reference_sha256']==shared['actual405']['sha256']
assert f405['actual_Torch_reference_verified'] and f405['every_original_snapshot_field_checked'] and not f405['host_expected_values_computed']
shared['actual405'].update(status='WIDE405_AND_F6448_COMPLETE_CURRENT_CONSUMERS_ACCEPT_IDENTICAL_FRESH405',joined_complete=True,actual35_group_coordinator_executed=False)
shared['actual5088'].update(status='COMPLETE_CURRENT_SAME5088_NATIVE_AND_PURE_ACCEPT_OWN_IDENTICAL_PRIOR_ACTUAL5088',joined_complete=True,
 sha256=reports['same5088/native']['summary']['reference_sha256'],report=reports['same5088/native']['summary']['reference_directory']+'/report.json',fresh_Torch_execution_by_current_suite=False,actual35_group_coordinator_executed=False)
for key in ['actual312','actual371','actual1006','actual1196']:
 shared[key].update(status='COMPLETE_ACTUAL_REFERENCE_EXISTS_CURRENT_CONSUMER_OUTER_SUITES_NOT_ALL_FINISHED',joined_complete=False)
shared['half_logical_reference'].update(status='HALF264_COMPLETE_PURE_PASS_HALF12_AND_COMMON_OUTER_PENDING',joined_complete=False,
 observed_half264_pure=simple(reports['half264/pure']),sha256=reports['half264/pure']['small_objects']['original_qualifier_result']['reference_sha256'])
rows=[]
for prior in old['groups']:
 r=copy.deepcopy(prior);name=r['name'];r['all35_joined']=False;r['whole_existing_group_scope_completed']=name in old_complete
 r['independent_full_Owner_semantic_replay_inferred']=False
 if name in ['public_f64_arithmetic','same_f64_arithmetic']:
  prefix='public2541' if name=='public_f64_arithmetic' else 'same5088';n,p,s=[reports[prefix+'/'+stage] for stage in ['native','pure','suite']]
  ns,ps,ss=same(n),same(p),same(s);assert ns['cases']==ss['cases']==r['cases'] and ss['numerical_qualification'] and ps['numerical_qualification_PASS']
  for key,x in [('native_report',n),('pure_report',p)]:assert s['small_objects'][key]=={k:x[k] for k in ['bytes','sha256']}
  assert ps['every_native_frame_has_both_Owner_endpoints'] is False and ss['fresh_actual_Torch_reference'] is False
  r.update(status='WHOLE_CURRENT_NATIVE_AND_INDEPENDENT_ORIGINAL_ARITHMETIC_PURE_PASS',whole_existing_group_scope_completed=True,
   evidence={stage:evidence(reports[prefix+'/'+stage]) for stage in ['suite','native','pure']},controller=controllers[prefix]['status'],fresh_Torch_executed=False,
   original_unknown_opcode=125,successor_unknown_opcode=18446744073709551615,original_nine_failures_reclassified=False,
   every_native_frame_has_both_Owner_endpoints=False,pure_scope=ps['pure_scope'])
 elif name=='original76':
  n,s,q=[reports['original76/'+stage] for stage in ['native','suite','strict']]
  ns,ss,qs=same(n),same(s),same(q);assert ss['cases']==r['cases']==76 and ss['frames']==82503 and ss['assertions']==481580
  assert qs['independent_full_Owner_semantic_replay'] is False and qs['all_retained_Owner_bytes_read'] and qs['original_numeric_and_Owner_predicates_executed_unchanged']
  for x in s['small_objects']['executions'].values():child(x)
  r.update(status='WHOLE_ORIGINAL76_NATIVE_AND_ORIGINAL_STRICT_RAW_CUSTODY_PASS',whole_existing_group_scope_completed=True,
   evidence={stage:evidence(reports['original76/'+stage]) for stage in ['suite','native','strict']},controller=controllers['original76']['status'],
   independent_full_Owner_semantic_replay=False,fresh_Torch_executed=False,retained_Owner_blobs=2589,retained_Owner_logical_bytes=1779888720)
 elif name=='public_f64_logical192':
  for stage in ['suite','native','qualify','pure']:same(reports['public192/'+stage])
  ns=reports['public192/native']['summary'];ps=reports['public192/pure']['summary'];qs=reports['public192/qualify']['summary']
  assert ns['cases']==ps['cases']==qs['cases']==192 and ns['frames']==qs['frames']==3731 and ns['checks']==8352
  assert ps['native_children']==196 and ps['complete_files_rechecked']==36534 and ps['complete_original_numerical_functions_reexecuted'] and ps['all_physical_requests_responses_and_owners_consumed']
  for x in reports['public192/suite']['small_objects'].values():child(x)
  r.update(status='WHOLE_PUBLIC192_NATIVE_AND_COMPLETE_ORIGINAL_PURE_PASS',whole_existing_group_scope_completed=True,
   evidence={stage:evidence(reports['public192/'+stage]) for stage in ['suite','native','qualify','pure']},controller=controllers['public192']['status'],
   fresh_Torch_executed=False,actual_public_Torch_reference_observations=200,outside_scope_Torch_observations=6,native_AD_structure_controls=1,
   whole_old_failure_retention=copy.deepcopy(prior),prior_failures_reclassified=False)
 elif name=='f64_48':
  for stage in ['suite','native','pure']:same(reports['f64_48/'+stage])
  s=reports['f64_48/suite'];ps=reports['f64_48/pure']['summary'];ss=s['summary']
  assert ps['cases']==ss['cases']==48 and ps['frames']==ss['frames']==3495 and ps['checks']==ss['checks']==18899
  assert ps['owner_blobs']==639 and ps['original_bound_inputs']==87631 and ps['original_strict55_failed_groups']==4 and ps['original_strict55_mismatches']==4008
  assert ss['historical_missing_reference_argv_reconstructed'] is False and ss['AD_factory_Torch_compatibility_claimed'] is False
  for key,x in [('original_native_report',reports['f64_48/native']),('pure_report',reports['f64_48/pure'])]:assert s['small_objects'][key]=={k:x[k] for k in ['bytes','sha256']}
  child(s['small_objects']['native_process']);child(s['small_objects']['pure_process'])
  r.update(status='WHOLE_F6448_NATIVE_AND_COMPLETE_ORIGINAL_PURE_PASS_WITH_EXPLICIT_SUCCESSORS',whole_existing_group_scope_completed=True,
   evidence={stage:evidence(reports['f64_48/'+stage]) for stage in ['suite','native','pure']},controller=controllers['f64_48']['status'],
   fresh_Torch_executed=False,whole_old_failure_retention=copy.deepcopy(prior),original_strict55_failed_groups=4,original_strict55_mismatches=4008,
   original_sqrt_groups_not_exposed=6,original_standalone_refusals_not_transferred=16,AD_factory_Torch_compatibility_claimed=False,
   original87_partition=dict(refusal57=57,numeric25=25,view2=2,alias2=2,native_only_AD_leaf1=1),historical_missing_reference_argv_reconstructed=False,
   physical_publication_acceptance='PRODUCER_FULL39_GIT_GET_RESTORE_AND_639_OWNER_DECODE_PASS_ROOT_RESTORE_PENDING',physical_archive_closed=False,
   producer_archive_map=dict(blob_sha='6e077de3726f5e45b9eb12f4614528f867089b7e',bytes=24699,sha256='a4d5c199e99ad0cc19a654beb838ab1fdca7635f476227207803f1f8d428138d',complete_files=1699,complete_bytes=363087234))
 elif name=='signbit':
  for stage in ['suite','native','pure']:same(reports['signbit97/u64max-successor/'+stage])
  good=reports['signbit97/u64max-successor/pure']['summary'];bad=reports['signbit97/original-opcodes/pure']['summary']
  assert good['cases']==97 and good['frames']==2347 and good['assertions']==8843 and good['numerical_qualification']
  assert bad['status']=='PASS_COMPLETE_PHYSICAL_REPLAY_WITH_ORIGINAL_FAILURES' and bad['numerical_qualification'] is False and bad['original_failure_reclassified'] is False
  assert reports['signbit97/original-opcodes/native']['summary']['status']=='FAIL'
  r.update(status='WHOLE_SIGNBIT97_U64MAX_SUCCESSOR_PASS_ORIGINAL_OPCODE_FAILURES_RETAINED',whole_existing_group_scope_completed=True,
   evidence={variant:{stage:evidence(reports['signbit97/'+variant+'/'+stage]) for stage in ['suite','native','pure']} for variant in ['u64max-successor','original-opcodes']},
   controller=signbit['successor']['status'],original_failed_controller=signbit['original']['status'],fresh_Torch_executed=True,
   original_failed_numerical_qualification=False,original_failure_reclassified=False,every_native_frame_has_both_Owner_endpoints=False,
   physical_archive_closed=False,physical_publication_acceptance='ROOT_PHYSICAL_V1_MISSING_REFERENCED_ADMISSION_SOURCE_FAIL_RETAINED_V2_PENDING')
 elif name=='cat4':
  for stage in ['suite','native','pure']:same(reports['cat4/'+stage])
  s=reports['cat4/suite'];p=reports['cat4/pure'];counts=s['small_objects']['original_qualifier_result']
  assert counts==p['small_objects']['original_qualifier_result'] and counts['cases']==counts['frames']==counts['native_sessions']==4
  assert counts['original_success_cases']==3 and counts['expanded_capacity_controls']==1 and counts['owner_observations']==8 and counts['owner_raw_bytes']==8038976
  assert counts['original_failure_reference_reclassified'] is False and p['summary']['every_frame_Owner_endpoints_captured']
  for key,x in [('original_report',reports['cat4/native']),('pure_report',p)]:assert s['small_objects'][key]=={k:x[k] for k in ['bytes','sha256']}
  assert s['summary']['whole_build_proofs_before_and_after_equal'] and p['summary']['all_original_files_and_modes_unchanged']
  r.update(status='WHOLE_ORIGINAL_CAT4_NATIVE_AND_COMPLETE_NUMERICAL_OWNER_PURE_PASS',whole_existing_group_scope_completed=True,
   evidence={stage:evidence(reports['cat4/'+stage]) for stage in ['suite','native','pure']},controller=cat_controllers['cat4']['status'],counts=counts,
   fresh_Torch_executed=False,every_native_frame_has_both_Owner_endpoints=True,original_failure_reference_reclassified=False,
   physical_archive_closed=False,physical_publication_acceptance='FULL_ORIGINAL84_NATIVE_FILES_PURE_READ_ARCHIVE_NOT_YET_PUBLISHED')
 elif name in ['sum32','logical147','resource7','asstrided16','metadata10','numeric_predicates','bf16_copy']:
  key={'numeric_predicates':'numeric485','bf16_copy':'bf16280'}.get(name,name)
  r.update(status='CURRENT_ACTUAL_NATIVE_AND_PURE_SUITE_ACTIVE',controller=active['active'][key],whole_existing_group_scope_completed=False)
  if name=='resource7':r.update(source_preflight_observations={k:evidence(reports['resource7/'+k]) for k in ['source-v3-failed','source-v4-pass']},original_source_failure_reclassified=False)
  if name=='numeric_predicates':r.update(original56_control_failure_retained=True,explicit_successor57_controls=True,original_numeric485_expected_values_modified=False)
 elif name=='generator131':
  r.update(status='FULL20_ORIGINAL131_SOURCE_PREFLIGHT_PASS_ACTUAL_COMPLETE131_SUITE_ACTIVE',controller=generator['status'],source_only_preflight=read('generator-complete-source-preflight-controller.json')['status'],
   complete_original_groups=dict(oracle24=24,native11=11,entry59=59,dispatch37=37),real_private_parent_and_separate_isolated_child_argv_required=True,whole_existing_group_scope_completed=False)
 elif name in ['half_mul','half_addsub','half_div']:
  r.update(status='ORIGINAL_NATIVE_GROUP_PASS_COMMON2514_INDEPENDENT_PURES_AND_FINAL_OUTER_ACTIVE',controller=active['active']['half2514'],whole_existing_group_scope_completed=False,
   native_pass_scope_origin='build_integration_r3 actual original group reports; the whole outer is still running')
  if name=='half_div':r['completed_partial_pure_evidence']=evidence(reports['half1196/pure'])
 elif name in ['half_logical264','half_transactions12']:
  r.update(status='COMMON276_ACTUAL_SUITE_ACTIVE_NO_WHOLE_OUTER_PROMOTION',controller=active['active']['half276'],whole_existing_group_scope_completed=False)
  if name=='half_logical264':r['completed_partial_pure_evidence']=evidence(reports['half264/pure'])
 elif name in ['bool27','integral24']:
  whole=reports['historical51/suite'];same(whole);w=reports[name+'/wrapper'];original=reports[name+'/original'];pure=reports[name+'/pure']
  ws=same(w);ns=same(original,False);ps=pure['summary'];g=whole['small_objects']['groups'][name]
  assert g['expected_cases']==g['original_cases']==ws['original_cases_passed']==ns['passed']==r['cases'] and ns['failed']==0
  assert ns['status']==ws['original_report_status']==ps['original_report_status']==g['original_status']=='FAIL'
  assert ws['original_dtype_failed']==4 and ws['original_comparisons_modified'] is False and ws['original_expected_refusals_modified'] is False
  assert ps['status']=='PASS_COMPLETE_ORIGINAL51_RESULT_CONTROL_WIRE_AND_PHYSICAL_CUSTODY' and ps['independent_full_Owner_semantic_replay'] is False
  assert whole['summary']['independent_full_Owner_semantic_replay'] is False and whole['summary']['original_FAIL_records_retained']
  for key,x in [('native_report',w),('original_report',original),('pure_report',pure)]:assert g[key]=={k:x[k] for k in ['bytes','sha256']}
  assert all(pure['small_objects']['transport'][k] for k in ['all_exit_zero','all_stderr_eof','all_stdout_eof','complete_owner_boundaries'])
  r.update(status='WHOLE_ORIGINAL_NUMERICAL_CASES_AND_EXPLICIT_CONTROL_SUCCESSOR_WITH_PURE_CUSTODY_PASS',whole_existing_group_scope_completed=True,
   controller=read('historical51-complete-actual-authority.json')['status'],evidence=dict(suite=evidence(whole),wrapper=evidence(w),original_failed_report=evidence(original),pure=evidence(pure)),
   counts=g,independent_full_Owner_semantic_replay=False,original_dtype_control_failures=4,original_dtype_control_failures_reclassified=False,
   original_all_controls_numerical_qualification=False,pure_scope=ps['scope'],fresh_Torch_executed=False,
   physical_archive_closed=False,physical_publication_acceptance='BUILD_AGENT_COMPLETE_PHYSICAL_ARCHIVE_IN_PROGRESS')
 elif name=='sum_f32_17':
  whole=reports['sum17/suite'];n=reports['sum17/native'];p=reports['sum17/pure'];original=reports['sum17/original']
  same(whole);same(n);os=same(original,False);ps=p['summary'];counts=whole['small_objects']['counts']
  assert counts==p['small_objects']['counts']==n['small_objects']['counts'] and counts['cases']==17 and counts['native_sessions']==33 and counts['frames']==8194
  assert os['status']=='FAIL' and os['passed']==17 and os['failed']==0 and ps['original_two_dtype_FAIL_records_retained']
  assert whole['summary']['original_two_dtype_FAIL_records_retained'] and ps['status']=='PASS_ORIGINAL_F32_QUALIFIER_AND_ALL_RAW_TRANSPORTS'
  for key,x in [('native_report',n),('pure_report',p)]:assert whole['small_objects'][key]=={k:x[k] for k in ['bytes','sha256']}
  assert p['small_objects']['original_qualifier']['all_numerical_Owner_control_and_denominator_predicates_unchanged'] and not p['small_objects']['process_launch_attempts']
  r.update(status='WHOLE_ORIGINAL_SUM17_AND_EXTRA_BOOL2_NATIVE_AND_ZERO_PROCESS_PURE_PASS',whole_existing_group_scope_completed=True,
   controller=read('sum17-complete-actual-authority.json')['status'],evidence={stage:evidence(reports['sum17/'+stage]) for stage in ['suite','native','pure','original']},counts=counts,
   original_dtype_control_failures_reclassified=False,original_dtype_control_failures=2,original_all_controls_numerical_qualification=False,
   original_full_transition_recomputed_claim_changed=False,extra_Bool2_in_fixed35_case_denominator=False,fresh_Torch_executed=False,
   physical_archive_closed=False,physical_publication_acceptance='BUILD_AGENT_COMPLETE_PHYSICAL_ARCHIVE_IN_PROGRESS')
 elif name=='half47':r.update(status='SUCCESSOR_SOURCE_PREFLIGHT_PASS_CURRENT_NATIVE_WHOLE_SUITE_NOT_OBSERVED',source_preflight_controller=active['active']['half47_source_v4'],whole_existing_group_scope_completed=False,prior_actual_sqrt_refusal_expectation_failure_reclassified=False)
 if name in archives:r.update(physical_archive_closed=True,physical_publication_acceptance='ROOT_CONFIRMED_ALL_GIT_ONLY_BYTES_MODES_AND_RECORDED_OWNER_DECODE',physical_publication=archives[name])
 r['shared_reference_requirements']=[k for k,v in shared.items() if name in v['consumers']]
 rows.append(r)
totals={}
for r in rows:
 x=totals.setdefault(r['status'],dict(groups=0,cases=0));x['groups']+=1;x['cases']+=r['cases']
done=[r for r in rows if r['whole_existing_group_scope_completed']]
assert len(done)==21 and sum(r['cases'] for r in done)==12420
assert len(rows)==35 and sum(r['cases'] for r in rows)==16365
files={p.relative_to(D).as_posix():pin(p.read_bytes()) for p in sorted(D.rglob('*')) if p.is_file() and p.name not in ['matrix.json','stage-payload.json','stage-payload.xz.b64','observation-projection.transport.b64']}
result=dict(schema='heptatorch.original35.common2662.actual-join-matrix.r3.v3',status='HOLD_FULL35_ACTUAL_COORDINATOR_JOIN_NOT_EXECUTED',
 source_sha256=SOURCE,native_sha256=IMAGE,original_coordinator=pin(coordinator),predecessor_matrix=pin((D/'predecessor-v2/matrix.json').read_bytes()),
 observed_at_utc=latest['observed_at_utc'],earlier_active_controller_observation_at_utc=active['observed_at_utc'],groups=rows,groups_total=35,cases_total=16365,totals=totals,
 standalone_actual_completed_groups=len(done),standalone_actual_completed_cases=sum(r['cases'] for r in done),remaining_groups=14,remaining_cases=3945,
 completed_groups_have_explicit_distinct_reader_scopes=True,independent_full_Owner_semantic_replay_universally_claimed=False,
 complete_original_reports_fully_read=40,complete_original_report_bytes=265482909,
 complete_report_observation_lossless_archive=read('lossless-observation-identities.json'),all_complete_physical_publications_accepted=False,
 shared_actual_reference_relations=shared,source_observations=files,
 outside_denominator=old['outside_denominator']+['Sum17_two_Bool_extensions','independent_common2696_build_CI469','typed217_220_or_clone2696_new_normal_calls'],
 all35_qualified=False,all35_actual_coordinator_executed=False,full_pytorch_rewrite_complete=False,default_runtime_promoted=False,full_project_status='HOLD')
(D/'matrix.json').write_bytes(enc(result))
print(json.dumps(dict(status=result['status'],completed_groups=len(done),completed_cases=sum(r['cases'] for r in done),totals=totals,matrix=pin((D/'matrix.json').read_bytes())),sort_keys=True))
