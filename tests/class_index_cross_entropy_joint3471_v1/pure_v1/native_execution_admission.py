"""Read the exact complete successful native observation and every original resource/process gate."""
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def admit(C,bind,pin,need):
    root=Path(C['native_root']);source=root/'source';native=root/'native'
    request=json.loads(bind(HERE/'native-exact-request.json'));P=json.loads(request['stdin'])
    need(P['root']==str(root) and request['host']=='desktop' and request['executable']=='/usr/bin/python3' and request['cwd']=='/tmp' and request['timeout_seconds']==3900 and request['memory_max_bytes']==4<<30,'exact original actual native outer execution identity and budget')
    need(request['args'][:4]==['-I','-S','-B','-u'] and request['idempotency_key']==C['native_key'],'original isolated native bootstrap request')
    bind(root/'bootstrap.py',pin(P['bootstrap'].encode()))
    source_rows={}
    for name,row in P['files'].items():
        path=source/name;raw=bind(path,row['pin']);source_rows[str(path)]=pin(raw)
        if 'content' in row:need(raw==row['content'].encode(),'entire originally transported native source')
        else:need(bind(Path(row['source_path']),row['pin'])==raw,'entire immutable source transport provenance')
    need(len(source_rows)==66 and {p.name for p in source.iterdir()}==set(P['files']),'all and only66 full executing source files')
    index=json.loads(bind(source/'source-index.json'))
    need(set(index['files'])|{'source-index.json'}==set(P['files']),'entire native source index population')
    for name,wanted in index['files'].items():need(wanted==P['files'][name]['pin'],'whole native manifest and original exact request agree')
    checker=module(source/'source_check.py','ce_pure_complete_actual_native_source_check')
    fresh=checker.verify(source)
    source_proof_raw=bind(root/'source-preflight.json');source_proof=json.loads(source_proof_raw)
    need(fresh==source_proof==json.loads(bind(native/'source-preflight.json')) and len(source_proof['corruption_controls'])==13 and len(source_proof['graph_retention_controls']['negative_controls'])==12,'all original whole source inverses and thirteen source/twelve physical Owner controls reexecuted')
    need(source_proof['deterministic_original_watched_iterations']==3 and source_proof['whole_original_driver_inverse'] is True,'three original watched iterations use sorted names with the whole original driver inverse')
    bind(source/'driver.py',dict(bytes=12850,sha256='14d7de2fee8e56e96007a5ffe510f711260a0b0b252c0ed2777dbc5e832023bf'))
    bind(source/'basis-driver-v4.py',dict(bytes=12826,sha256='fd1f16e0c5e563f1dc8067760273e3c948295f5841dda4fa81211420e1c7bce1'))
    need(source_proof['whole_original_paired_reader_inverse'] is True and len(source_proof['joint_source_corruption_controls'])==6 and source_proof['private_source_bridge_controls']['complete_proof']['current_closure_count']==124 and source_proof['private_source_bridge_controls']['complete_proof']['original_return_closure_count']==109 and len(source_proof['private_source_bridge_controls']['negative_controls'])==6,'complete current paired source and unchanged original private-return closure')
    paired=module(source/'paired_admission.py','ce_pure_complete_actual_paired_admission')
    config=json.loads(bind(source/'config.json'))
    need(config['source']==C['source'] and config['native']==C['native'] and config['pair']==C['pair'] and config['full_case_count']==203 and config['full_rejection_count']==12 and config['no_reference_values_consumed_by_native_observer'],'entire actual producer config and original population')
    outer_raw=bind(root/'report.json',C['native_outer']);outer=json.loads(outer_raw)
    need(outer['status']=='PASS_COMPLETE_203_NATIVE_AND_12_ROLLBACK_OBSERVATION_ONLY' and outer['schema']=='heptatorch.class-index-ce.resource-native-observation.v1' and outer['native_application_executed'] is True and outer['Torch_executed'] is False and outer['numerical_qualification_granted'] is False and outer['independent_fourteen_field_comparison_completed'] is False and outer['whole_original_resource_and_process_contract_preserved'] is True,'complete actual successful native observation without prior numerical qualification')
    need(outer['source_preflight']==pin(source_proof_raw),'exact native source proof consumed')
    source_argv=['/usr/bin/python3','-I','-S','-B','-u',str(source/'source_check.py'),'--report',str(root/'source-preflight.json')]
    source_intent=dict(argv=source_argv,cwd=str(root),timeout_seconds=300)
    need(json.loads(bind(root/'source-request.json'))==source_intent,'full original300s source intent')
    sr=outer['source_process'];paired._process(sr,need,'actual native source gate',pid=True)
    need(sr['argv']==source_argv and sr['timeout_seconds']==300 and sr==json.loads(bind(root/'source-process/terminal.json'))==json.loads(bind(root/'source-process/runner.json')),'complete actual source process receipts')
    for channel in ('stdout','stderr'):bind(root/'source-process'/('runner.'+channel),dict(bytes=sr[channel+'_bytes'],sha256=sr[channel+'_sha256']))
    sampler=root/'sampler-repository';rpath=sampler/'tools/ci/common2699_original_groups_v1/resource.py'
    bind(rpath,paired.RESOURCE);bind(sampler/'tests/current_runtime_process.py',paired.SUPERVISOR)
    resources=module(rpath,'ce_pure_complete_actual_native_resources')
    limits=dict(schema='heptatorch.class-index-ce.native-observation-resource.v1',startup_disk_bytes=8<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=4<<30,stop_before_group_bytes=3584<<20,sample_interval_seconds=2,timeout_seconds=3600)
    start=json.loads(bind(root/'resource-start.json'));need(start['profile']==limits and resources.violation(start['actual'],limits,startup=True) is None,'every actual original startup resource predicate')
    argv=['/usr/bin/python3','-I','-S','-B','-u',str(source/'run.py'),'--output',str(native)]
    need(json.loads(bind(root/'native-request.json'))==dict(argv=argv,cwd=str(sampler),timeout_seconds=3600,profile=limits),'entire original worker request and budget')
    receipt=outer['process'];paired._process(receipt,need,'actual complete203 plus12 native worker',pid=True)
    need(receipt['argv']==argv and receipt['timeout_seconds']==3600 and receipt==json.loads(bind(root/'control/terminal.json'))==json.loads(bind(root/'control/runner.json')),'entire actual native worker receipts')
    for channel in ('stdout','stderr'):bind(root/'control'/('runner.'+channel),dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']))
    sampled_raw=bind(root/'control/resource-report.json',outer['resources']);sampled=json.loads(sampled_raw)
    derived,inverse=resources.derived_process()
    need(bind(root/'control/complete-process-derived.py')==derived and json.loads(bind(root/'control/complete-process-inverse.json'))==inverse==sampled['complete_original_process_inverse'],'whole original exact PID, two EOF and cleanup process derivation')
    need(sampled['profile']==limits and sampled['sample_count']>0 and sampled['final_resource_violation'] is None and sampled['actual_process_resource_violation'] is None and resources.violation(sampled['initial'],limits) is None and resources.violation(sampled['final'],limits) is None and resources.violation(outer['final_resource'],limits) is None,'all original sampled actual resource gates')
    need(sampled['minima']['disk_free_bytes']>=limits['disk_reserve_bytes'] and sampled['minima']['memory_available_bytes']>=limits['memory_reserve_bytes'] and max(sampled['peaks']['group_logical_bytes'],sampled['peaks']['group_allocated_bytes'])<limits['stop_before_group_bytes'],'entire original sample minima and peak limits')
    authority=json.loads(bind(HERE/'native-authority.json'))
    need(authority['job_id']==C['native_job'] and authority['state']=='succeeded' and authority['exit_code']==0 and authority['audit_recorded'] and all(authority[k] for k in ('output_complete','output_durable','terminal_publication_confirmed')) and not any(authority.get(k) for k in ('cancelled','timed_out','automatic_retry')),'actual immutable supervisor terminal authority')
    streams=json.loads(bind(HERE/'native-complete-streams.json'))
    need(streams['job_id']==C['native_job'],'same actual native supervisor streams')
    for channel in ('stdout','stderr'):
        row=streams[channel];raw=bytes.fromhex(row['bytes_hex'])
        need(row['eof'] is True and row['offset']==0 and row['next_offset']==row['size']==len(raw) and raw.decode()==row['text'] and authority['log_bytes'][channel]['seen']==authority['log_bytes'][channel]['stored']==len(raw) and authority['log_synced'][channel] is True and authority['log_truncated'][channel] is False and authority['log_errors'][channel] is None,'complete original nontruncated durable supervisor stream')
    report_raw=bind(native/'report.json',C['native_report']);report=json.loads(report_raw)
    summary=json.loads(bind(native/'summary.json',C['native_summary']))
    need(outer['native_report']==pin(report_raw) and outer['native_summary']==summary and report['status']=='PASS_COMPLETE_NATIVE_OBSERVATION_ONLY' and report['cases']==203 and report['rejection_cases']==12 and report['failed_cases']==report['failed_rejections']==[],'all actual203 native cases and12 complete Owner rollback cases succeeded')
    need(report['source']==C['source'] and report['native']==C['native'] and report['pair']==C['pair'] and report['native_executed'] is True and report['Torch_executed'] is False and report['complete_source_inputs']==source_rows,'same actual image and entire physical observer source population')
    need(report['whole_original_physical_Owner_frame_and_lifetime_checks'] is True and all(report[k] is False for k in ('independent_pure_replay_completed','independent_fixed_Torch_fourteen_field_join','host_expected_numeric_values_computed','parent_numerical_qualification_transferred','full_pytorch_rewrite_complete')),'original complete observation-only scope')
    prior_raw=bind(native/'paired-before.json',report['complete_paired_before']);after_raw=bind(native/'paired-after.json',report['complete_paired_after'])
    need(prior_raw==after_raw,'entire original before and after paired proof bytes')
    prior=json.loads(prior_raw)
    current=paired.admit(Path(config['paired']),C['native'],bind,pin,need,expected_pair=C['pair'])
    need(current==prior,'all current source, original process streams and both97-product inventories equal both actual native before/after records')
    source_raw=bind(Path(config['aggregate']),C['source'])
    ownership=module(source/'ownership_source.py','ce_pure_original_public_ownership').verify(source_raw)
    protocol=module(source/'protocol_contract.py','ce_pure_complete_graph_protocol').verify(source_raw)
    need(ownership==json.loads(bind(native/'original-public-ownership-source.json')) and protocol==json.loads(bind(native/'complete-source-protocol-contract.json')),'all original public ownership and complete pre-backward protocol source proofs')
    bind(Path(config['binary']),C['native'])
    return report,dict(schema='heptatorch.class-index-ce.pure-complete-native-admission.v1',status='PASS_COMPLETE_ACTUAL_NATIVE_SOURCE_RESOURCE_PROCESS_AND_PAIR',
        actual_original_job=C['native_job'],outer=pin(outer_raw),native_report=pin(report_raw),source_preflight=pin(source_proof_raw),complete_resources=sampled,source_process=sr,native_process=receipt,
        complete_paired_current=current,complete_original_paired_before_after=pin(prior_raw),complete_original_source_inputs=source_rows,
        all66_native_sources_and13_source_corruptions_reexecuted=True,all12_physical_Owner_corruptions_reexecuted=True,
        deterministic_original_watched_iterations=3,whole_original_driver_inverse=True,
        native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
