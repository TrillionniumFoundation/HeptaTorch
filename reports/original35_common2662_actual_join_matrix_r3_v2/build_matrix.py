"""Freeze actual whole-run evidence and each shared-reference obligation separately."""
import ast,copy,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def read(name):return json.loads((D/name).read_bytes())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def terminal(record,success=True):
    s=record['status'];assert s['state']==('succeeded' if success else 'failed') and s['exit_code']==(0 if success else 1)
    assert s['output_complete'] and s['output_durable'] and s['terminal_publication_confirmed'] and not s['timed_out']
    chunks=record.get('chunks',[record.get('streams')])
    for channel in ('stdout','stderr'):
        offset=0
        for chunk in chunks:
            row=chunk[channel];raw=bytes.fromhex(row['bytes_hex'])
            assert row['offset']==offset and row['next_offset']==offset+len(raw) and raw.decode()==row['text'];offset=row['next_offset']
        assert row['eof'] and offset==row['size']==s['log_bytes'][channel]['stored']==s['log_bytes'][channel]['seen']
        assert s['log_synced'][channel] and not s['log_truncated'][channel] and s['log_errors'][channel] is None
    return s
def summary(row):
    return {k:row[k] for k in ('path','bytes','sha256','mode','summary')}
def same_image(row):
    s=row['summary'];assert s['status'].startswith('PASS') and s['source_sha256']==SOURCE and s['native_sha256']==IMAGE
    return s
old=read('predecessor/matrix.json');contract=read('predecessor/fixed-original35-contract.json')
coordinator=(D/'predecessor/original-coordinator.py').read_bytes()
assert identity(coordinator)==dict(bytes=120839,sha256='ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618')
groups=next(ast.literal_eval(n.value) for n in ast.parse(coordinator).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='GROUPS' for t in n.targets))
assert list(groups)==[r['name'] for r in contract['groups']] and len(groups)==35 and sum(r['cases'] for r in contract['groups'])==16365
assert old['cases_total']==16365 and old['source_sha256']==SOURCE and old['native_sha256']==IMAGE
new=read('actual-new-reports-observation.json')['observations'];neg=read('actual-negation-reports-observation.json')
boundary=read('observation-boundary.json');controllers=read('actual-new-complete-controllers.json')
for value in controllers.values():terminal(value)
for value in boundary['failed_actual_suites'].values():terminal(value,False)
for value in boundary['source_only_preflight'].values():terminal(value)
assert all(v['state']=='running' for v in boundary['arithmetic_active'].values())
archive=read('base-live-physical-producer-map.json')
assert archive['status']=='PASS_ALL_GIT_BYTES_AND_EVERY_COMPLETE_ORIGINAL_PHYSICAL_FILE' and archive['verification']['complete_files']==45851 and archive['verification']['complete_bytes']==255079541
assert archive['verification']['all_original_file_censuses_unchanged'] and archive['verification']['restore_exit']==0
assert archive['verification']['restore_stderr']['bytes']==0 and len(archive['files'])==13
shared=copy.deepcopy(old['shared_actual_reference_relations'])
shared['actual188'].update(status='BOTH_SUCCESSOR_SOURCE_PREFLIGHTS_PASS_COMPLETE1124_JOIN_PREFLIGHTS_ACTIVE',joined_complete=False,
    real_saved_pure_report=dict(path='/data/heptatorch-26f138-f64-view-unified2662-v1/preflight/f64_view/execution-v1/pure/report.json',bytes=10194655,sha256='3e424535d5d498bd03c95fbd4f58f7f587110de3bb5326e43a699a24643d1671'),
    prior_F64_v3_and_public192_v2_actual_missing_saved_proof_path_failures_preserved=True)
shared['actual2541'].update(status='F64_V5_SOURCE_SELECTED_SAME_ACTUAL2541_PUBLIC_NATIVE_PURE_SUITE_ACTIVE',joined_complete=False)
shared['actual405'].update(status='WIDE405_NATIVE_PURE_PASS_F64_V5_SOURCE_SAME_REFERENCE_COMPLETE_ORIGINAL_READER_PRECHECK_PASS_NATIVE_NOT_EXECUTED',joined_complete=False,
    original_F64_v3_old405_reference_unchanged=True)
same776='3a275f87b0e4c50df2599153aa4e0d9b02e35242db79ab22dd1342c1e86582d3'
for family,count in [('half_neg',371),('wide_neg',405)]:
    n=neg[family]
    for kind in ('native','pure','suite'):assert same_image(n[kind])['cases']==count
    assert n['suite']['details']['native_report']=={k:n['native'][k] for k in ('bytes','sha256')}
    assert n['suite']['details']['pure_report']=={k:n['pure'][k] for k in ('bytes','sha256')}
    assert n['suite']['summary']['numerical_qualification'] and n['suite']['summary']['shared_actual_ReLU776_and_unary15_unchanged']
    assert n['native']['summary']['typed_relu_reference_sha256']==same776 and n['suite']['details']['counts']['typed_relu_reference_sha256']==same776
shared['actual776'].update(status='ALL_THREE_STANDALONE_NATIVE_AND_PURE_READERS_ACCEPT_IDENTICAL_ACTUAL776',joined_complete=True,
    actual35_group_coordinator_executed=False,original_unary15_shared_binding_preserved=True)
assert shared['actual776']['sha256']==same776
half=new['half_shared'];assert half['summary']['complete_cases']==2885 and half['summary']['native_executed'] is False and half['summary']['private_environment_whole_before_after_equal']
for family,key in [('half_mul','actual312'),('half_neg','actual371'),('half_addsub','actual1006'),('half_div','actual1196')]:
    ref=boundary['half_shared_reference_rows'][family]
    assert ref['status']=='PASS_COMPLETE_ACTUAL_REFERENCE_AND_UNCHANGED_READER' and ref['process']['exit_code']==0 and ref['process']['stdout_EOF'] and ref['process']['stderr_EOF'] and ref['process']['stderr_bytes']==0
    shared[key].update(status='ACTUAL_COMPLETE_REFERENCE_AND_ORIGINAL_READER_PASS_SHARED_NATIVE_CONSUMERS_NOT_ALL_EXECUTED',joined_complete=False,
        report=ref['reference']+'/report.json',**ref['report'],actual_pid=ref['process']['pid'],actual_argv=ref['process']['argv'],whole_reader_report=ref['complete_original_reader_report'])
assert shared['actual371']['sha256']==neg['half_neg']['native']['summary']['reference_sha256']
shared['actual5088'].update(status='OWN_COMPLETE_REFERENCE_REUSED_CURRENT_SUITE_ACTIVE',joined_complete=False)
rows=[]
for previous in old['groups']:
    row=copy.deepcopy(previous);name=row['name'];row['all35_joined']=False
    if name=='current35':
        pure=new['current35_pure'];assert same_image(pure)['cases']==35 and pure['summary']['all_complete_inputs_unchanged'] and pure['summary']['all_original_records_unchanged']
        row.pop('active_pure',None);row.update(status='WHOLE_NATIVE_35_AND_ORIGINAL_CONTROLS_AND_INDEPENDENT_RECORDED_REPLAY_PASS',pure_evidence=summary(pure),pure_counts=pure['small_objects']['counts'],pure_controller=controllers[name+'_pure']['status'],physical_publication_acceptance='COMPLETE_ARCHIVE_RUNNING_NOT_YET_INDEPENDENTLY_ACCEPTED',
            whole_unrecorded_heap_bytes_reconstructed=False,original_backward_graph_retention_OPEN_preserved=True)
    elif name=='base270':
        x=new[name];s=same_image(x);assert s['cases']==270 and s['frames']==284 and s['oracle_provenance_checks']==11 and s['refusal_pairs']==14
        assert x['small_objects']['failures']==[] and x['small_objects']['changed_inputs']==[]
        for process in x['small_objects']['executions'].values():assert process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF'] and process['stderr_bytes']==0 and not process['forced_cleanup'] and process['terminated_process_groups']==[]
        row.update(status='WHOLE_NATIVE_TORCH_AND_ORIGINAL_STRICT_READER_PASS',evidence=summary(x),controller=controllers[name]['status'],physical_publication_acceptance='PRODUCER_ALL45851_GIT_RESTORE_PASS_ROOT_ACCEPTANCE_NOT_OBSERVED',native_executed=True,fresh_Torch_executed=True)
    elif name=='live32':
        x=new[name];s=same_image(x);counts=x['small_objects']['counts'];assert counts['native_children']==32 and counts['frames']==2132 and counts['current_full_owner_checks']==counts['historical_full_owner_checks']==4264 and counts['entire_relative_offset_owner_bytes_equal']==2958269568
        assert s['fresh_native_execution'] and not s['fresh_Torch_execution'] and not s['historical_native_qualification_transferred']
        row.update(status='WHOLE_FRESH_NATIVE_AND_COMPLETE_HISTORICAL_OWNER_REPLAY_PASS',evidence=summary(x),counts=counts,controller=controllers[name]['status'],physical_publication_acceptance='PRODUCER_ALL45851_GIT_RESTORE_PASS_ROOT_ACCEPTANCE_NOT_OBSERVED',
            fresh_Torch_executed=False,entire21806_historical_reference_files_restored_and_rechecked=True,old_external_build_and_Torch_binary_rechecked=False)
    elif name in neg:
        row.update(status='STANDALONE_NATIVE_AND_INDEPENDENT_PURE_PASS',evidence=dict(family=name,reports={k:summary(v) for k,v in neg[name].items()}),counts=neg[name]['suite']['details']['counts'],controller=controllers[name]['status'],physical_publication_acceptance='COMPLETE_ARCHIVE_RUNNING_NOT_YET_INDEPENDENTLY_ACCEPTED')
    elif name in ('f64_48','public_f64_logical192'):
        failed='f6448_v3' if name=='f64_48' else 'public192_v2'
        row.update(status='PRIOR_CURRENT_SUITE_FAIL_SUCCESSOR_SOURCE_PASS_FULL_JOIN_PREFLIGHT_ACTIVE',controller=boundary['failed_actual_suites'][failed]['status'],failed_run=boundary['failed_whole_physical_census'][failed],successor_source_preflight=boundary['source_only_preflight'][name]['status'],successor_root=boundary['source_roots'][name],successor_native_executed=False)
    elif name in ('half_mul','half_addsub','half_div'):
        row.update(status='COMPLETE_SOURCE_PREFLIGHT_AND_ACTUAL_SHARED_REFERENCE_PASS_NATIVE_NOT_OBSERVED',source_preflight=boundary['source_only_preflight']['half2514']['status'],shared_actual_cohort=summary(half),native_executed=False)
    elif name in boundary['arithmetic_active']:
        row.update(status='CURRENT_ACTUAL_SUITE_ACTIVE',controller=boundary['arithmetic_active'][name])
    row['shared_reference_requirements']=[k for k,v in shared.items() if name in v['consumers']]
    rows.append(row)
totals={}
for row in rows:
    total=totals.setdefault(row['status'],dict(groups=0,cases=0));total['groups']+=1;total['cases']+=row['cases']
assert sum(v['groups'] for v in totals.values())==35 and sum(v['cases'] for v in totals.values())==16365
assert totals['STANDALONE_NATIVE_AND_INDEPENDENT_PURE_PASS']==dict(groups=8,cases=3969)
assert totals['CURRENT_IMAGE_GATE_NOT_OBSERVED']==dict(groups=17,cases=1676)
assert totals['CURRENT_ACTUAL_SUITE_ACTIVE']==dict(groups=2,cases=7629)
assert totals['COMPLETE_SOURCE_PREFLIGHT_AND_ACTUAL_SHARED_REFERENCE_PASS_NATIVE_NOT_OBSERVED']==dict(groups=3,cases=2514)
assert totals['PRIOR_CURRENT_SUITE_FAIL_SUCCESSOR_SOURCE_PASS_FULL_JOIN_PREFLIGHT_ACTIVE']==dict(groups=2,cases=240)
files={p.relative_to(D).as_posix():identity(p.read_bytes()) for p in sorted(D.rglob('*')) if p.is_file() and p.name not in ('matrix.json','stage-payload.json','stage-payload.xz.b64')}
matrix=dict(schema='heptatorch.original35.common2662.actual-join-matrix.r3.v2',status='HOLD_FULL35_ACTUAL_COORDINATOR_JOIN_NOT_EXECUTED',observed_at_utc=boundary['observed_at_utc'],source_sha256=SOURCE,native_sha256=IMAGE,original_coordinator=identity(coordinator),predecessor_matrix=identity((D/'predecessor/matrix.json').read_bytes()),groups=rows,groups_total=35,cases_total=16365,totals=totals,
    standalone_actual_completed_groups=11,standalone_actual_completed_cases=4306,completed_groups_have_explicit_distinct_reader_scopes=True,all_complete_physical_publications_accepted=False,shared_actual_reference_relations=shared,source_observations=files,
    outside_denominator=['mandatory_f64_view1124','AD597','rounding_and_math','unary15_extra','current35_two_additional_corruption_controls'],all35_qualified=False,all35_actual_coordinator_executed=False,full_pytorch_rewrite_complete=False,default_runtime_promoted=False,full_project_status='HOLD')
(D/'matrix.json').write_bytes(encoded(matrix));print(json.dumps(dict(status=matrix['status'],totals=totals,matrix=identity((D/'matrix.json').read_bytes()))))
