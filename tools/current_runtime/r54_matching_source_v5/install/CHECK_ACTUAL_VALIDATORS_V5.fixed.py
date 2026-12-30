"""Run new pure gates on complete actual files, with original no-effects guard."""
import copy,hashlib,importlib.util,json,pathlib,types
W=pathlib.Path(__file__).absolute().parent
s=importlib.util.spec_from_file_location('prepare_v4',W/'PREPARE_INSTALLER_V5.fixed.py');P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
need,pin,enc=P.need,P.pin,P.enc
def mod(name,b):
 m=types.ModuleType(name);exec(compile(b,name,'exec'),m.__dict__);return m
def main():
 source,oldraw,oldq4,q,oldfiles,files,bundle,table,oldlaunch=P.build();new=(W/'installer-v2/MATERIALIZE_SOURCE27.v5.py').read_bytes();M=mod('_exact_new_installer',new)
 oldpath=pathlib.Path('/tmp/heptatorch-d5c0a953b5f8-source-v4-installer/PREPARE_INSTALLER_V4.py');spec=importlib.util.spec_from_file_location('actual_v4_fixed_input_producer',oldpath);Previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(Previous)
 _,_,oldq,check_q4,_,_,prior_table=Previous.build();need(check_q4==oldq4,'whole actual v4 authority agrees with its complete producer');R=Previous.R
 for path,b in prior_table.items():need(path not in table or table[path]==b,'one exact current and prior actual local byte identity');table[path]=b
 guard=pathlib.Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/ORIGINAL_NO_EFFECTS.py').read_bytes();need(pin(guard)==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'complete original NoEffects authority');G=mod('_original_noeffects',guard)
 oldpre_raw=json.loads((R/'originals/PRELOAD_EXECUTION_ARGS.actual_payload.json').read_bytes())['stdin'].encode();oldpre=json.loads(oldpre_raw)
 for e in oldpre['files']:table[e['row']['path']]=e['utf8'].encode()
 for n,e in oldq['latest_attempt']['controls'].items():table[e['path']]=(R/'original-stage-v2'/n).read_bytes()
 for role,n in [('report','LATEST_REPORT.json'),('handoff','LATEST_HANDOFF.json')]:table[oldq['latest_attempt']['files'][role]['path']]=(R/'originals'/n).read_bytes()
 for role,n in [('actual','ACTUAL.json'),('wait4','WAIT4.json'),('stdout','stdout.log'),('stderr','stderr.log')]:table[oldq['latest_attempt']['query_child'][role]['path']]=(R/'originals'/('QUERY_CHILD_'+n)).read_bytes()
 table[oldq['actual_preload']['report']['path']]=(R/'originals/ACTUAL_PRELOAD_V3_REPORT.json').read_bytes();table[oldq['actual_preload']['request']['path']]=oldpre_raw
 bypath={r['path']:r for r in q['fixed_inputs']};need(all(p in bypath and pin(b)==P.ident(bypath[p])for p,b in table.items()),'every actual local cached byte equals a complete fixed row')
 with G.NoEffects()as g:
  core=M.install_validate_core_failure(q,table);current=M.install_validate_v5_preload(q,table);prior=M.install_validate_actual_preload(oldq,table);latest=M.install_validate_latest_failure(q,table);previous_v4=M.install_validate_current_preload(oldq4,table);revision_failure=M.install_validate_revision_failure(q,table);revision_binding=M.install_validate_exact_revision_bindings(q,files,table)
 need(not g.events and not g.stdout.getvalue()and not g.stderr.getvalue(),'all seven pure actual validators produce no effects')
 controls=[]
 def reject(name,fn,role=None,change=None,alter_q=None):
  x=copy.deepcopy(q);t=dict(table)
  if role is not None:
   value=json.loads(t[role['path']]);change(value);t[role['path']]=enc(value)
  if alter_q is not None:alter_q(x)
  with G.NoEffects()as g:
   try:fn(x,t)
   except (ValueError,AssertionError,KeyError,TypeError)as error:kind=type(error).__name__;message=str(error)
   else:raise AssertionError('negative accepted '+name)
  need(not g.events and not g.stdout.getvalue()and not g.stderr.getvalue(),'refusal without process/file/output effects')
  controls.append(dict(name=name,rejected=True,error_type=kind,message=message))
 corefiles=q['core_attempt']['files'];child=q['core_attempt']['core_child']
 for name,row,change in [
  ('core_parent_false_PASS',corefiles['report'],lambda v:v.update(status='PASS')),
  ('core_missing_physical_phase',corefiles['report'],lambda v:v['phases'].pop(6)),
  ('core_missing_completed_Query',corefiles['report'],lambda v:v['phases'].pop()),
  ('core_false_qualification',corefiles['report'],lambda v:v.update(full_SOURCE_admission='PASS')),
  ('core_lost_actual_HIA_execution',corefiles['report'],lambda v:v.update(HIA_interpreter_executed=False)),
  ('core_lost_actual_model_execution',corefiles['report'],lambda v:v.update(model_replayed=False)),
  ('core_receipt_budget_changed',corefiles['receipt'],lambda v:v.update(timeout_seconds=181)),
  ('core_receipt_command_truncated',corefiles['receipt'],lambda v:v['command'].pop()),
  ('core_child_other_error',child['actual'],lambda v:v['error'].update(message='different error')),
  ('core_child_unauthorized',child['actual'],lambda v:v.update(model_gate_authorized=False)),
  ('core_child_original_callable_lost',child['actual'],lambda v:v.update(original_four_callables_unchanged=False)),
  ('core_child_actual_OOM',child['wait4'],lambda v:v['memory_at_collection']['events'].update(oom=1)),
  ('core_child_retained_descendant',child['wait4'],lambda v:v['live_descendants_after_cleanup'].append(999)),
  ('core_child_parent_cancelled',child['wait4'],lambda v:v.update(cancelled_due_to_parent_failure=True)),
 ]:reject(name,M.install_validate_core_failure,row,change)
 def raw_change(q,name,change):
  e=q['core_attempt']['raw_MCP'][name];v=json.loads(e['whole_utf8']);change(v);b=enc(v);e.update(pin(b),whole_utf8=b.decode(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
 reject('core_raw_rounded_unsafe_integer',M.install_validate_core_failure,alter_q=lambda v:raw_change(v,'start_raw',lambda x:x['job'].update(request_fingerprint=2354546965958315000)))
 reject('core_raw_partial_stream',M.install_validate_core_failure,alter_q=lambda v:raw_change(v,'streams_raw',lambda x:x['stdout'].update(eof=False)))
 reject('core_raw_timeout',M.install_validate_core_failure,alter_q=lambda v:raw_change(v,'status_raw',lambda x:x.update(timed_out=True)))
 pre=q['actual_preload']
 for name,row,change in [
  ('current_preload_false_PASS',pre['report'],lambda v:v.update(status='FAIL')),
  ('current_preload_missing_closed_member',pre['report'],lambda v:v['closed_names'].pop()),
  ('current_preload_changed_budget',pre['report'],lambda v:v['materialization_resource'].update(cpu_seconds=16)),
  ('current_preload_altered_raw_receipt',pre['request'],lambda v:v['files'][-1].update(utf8=v['files'][-1]['utf8']+'\n')),
  ('current_preload_incomplete_readback',pre['report'],lambda v:v['all14_complete_readbacks'].pop()),
  ('current_preload_wrong_schema',pre['request'],lambda v:v.update(schema='r54.matching-inspection.source-retry-complete-preload.v3')),
  ('current_preload_reordered_bundle',pre['request'],lambda v:v['bundle']['parts'].reverse()),
 ]:reject(name,M.install_validate_v5_preload,row,change)
 lf=q['latest_attempt']['files'];qc=q['latest_attempt']['query_child']
 for name,row,change in [
  ('previous_v2_false_PASS',lf['report'],lambda v:v.update(status='PASS')),
  ('previous_v2_missing_physical_phase',lf['report'],lambda v:v['phases'].pop(6)),
  ('previous_v2_false_qualification',lf['report'],lambda v:v.update(full_SOURCE_admission='PASS')),
  ('previous_v2_rounded_integer',lf['start_raw'],lambda v:v['job'].update(request_fingerprint=8106866740047389000)),
  ('previous_v2_timeout',lf['status_raw'],lambda v:v.update(timed_out=True)),
  ('previous_v2_partial_stream',lf['streams_raw'],lambda v:v['stdout'].update(eof=False)),
  ('previous_v2_other_child_error',qc['actual'],lambda v:v['error'].update(message='other')),
  ('previous_v2_child_OOM',qc['wait4'],lambda v:v['memory_at_collection']['events'].update(oom=1)),
 ]:reject(name,M.install_validate_latest_failure,row,change)
 for name,row,change in [
  ('previous_v3_preload_false_PASS',oldq['actual_preload']['report'],lambda v:v.update(status='FAIL')),
  ('previous_v3_preload_missing_member',oldq['actual_preload']['report'],lambda v:v['closed_names'].pop()),
  ('previous_v3_preload_changed_budget',oldq['actual_preload']['report'],lambda v:v['materialization_resource'].update(cpu_seconds=16)),
  ('previous_v3_preload_changed_raw',oldq['actual_preload']['request'],lambda v:v['files'][-1].update(utf8=v['files'][-1]['utf8']+'\n')),
 ]:reject(name,lambda _q,t:M.install_validate_actual_preload(oldq,t),row,change)
 need(len(controls)==36,'all24 added and12 previous semantic rejection checks')
 rf=q['revision_attempt']['files'];installed=q['revision_attempt']['install_report']
 for name,row,change in[
  ('revision_actual_false_PASS',rf['report'],lambda v:v.update(status='PASS')),
  ('revision_actual_other_error',rf['report'],lambda v:v['error'].update(message='other error')),
  ('revision_actual_false_HIA',rf['report'],lambda v:v.update(HIA_interpreter_executed=True)),
  ('revision_actual_false_model',rf['report'],lambda v:v.update(model_replayed=True)),
  ('revision_actual_qualification',rf['report'],lambda v:v.update(full_SOURCE_admission='PASS')),
  ('revision_actual_missing_phase',rf['report'],lambda v:v['phases'].pop()),
  ('revision_receipt_changed_budget',rf['receipt'],lambda v:v.update(timeout_seconds=181)),
  ('revision_receipt_partial_output',rf['receipt'],lambda v:v.update(output_complete=False)),
  ('v4_installation_missing_actual_read',installed,lambda v:v['runtime_input_readback'].pop()),
  ('v4_installation_changed_version',installed,lambda v:v['runtime_input_readback'][-1]['version'].update(st_ctime_ns=v['runtime_input_readback'][-1]['version']['st_ctime_ns']+1)),
  ('v4_installation_false_SOURCE',installed,lambda v:v.update(SOURCE_executed=True)),
  ('v4_installation_missing_inverse',installed,lambda v:v['whole_inverse_checks'].pop()),
  ('v4_installation_missing_output',installed,lambda v:v['output_rows'].pop('CURRENT_TARGET_INTEGRATION.py')),
  ('v4_installation_nonatomic',installed,lambda v:v.update(stage_atomic_publish_completed=False)),
  ('v4_installation_wrong_order',installed,lambda v:v['ordered_whole_input_reads'].reverse()),
 ]:reject(name,M.install_validate_revision_failure,row,change)
 def revision_raw_change(x,name,fn):
  item=x['revision_attempt']['raw_MCP'][name];v=json.loads(item['whole_utf8']);fn(v);raw=enc(v);item.update(pin(raw),whole_utf8=raw.decode(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
 reject('v4_original_integer_rounded',M.install_validate_revision_failure,alter_q=lambda v:revision_raw_change(v,'start_raw',lambda x:x['job'].update(request_fingerprint=18269621972674958000)))
 reject('v4_original_stream_not_EOF',M.install_validate_revision_failure,alter_q=lambda v:revision_raw_change(v,'streams_raw',lambda x:x['stdout'].update(eof=False)))
 reject('v4_missing_child_response_altered',M.install_validate_revision_failure,alter_q=lambda v:v['revision_attempt']['core_child_probe_raw'].update(whole_utf8='FileNotFoundError'))
 def reject_binding(name,change):
  changed=dict(files);change(changed)
  with G.NoEffects()as effects:
   try:M.install_validate_exact_revision_bindings(q,changed,table)
   except (ValueError,AssertionError,KeyError,TypeError)as error:kind=type(error).__name__;message=str(error)
   else:raise AssertionError('binding negative accepted '+name)
  need(not effects.events and not effects.stdout.getvalue()and not effects.stderr.getvalue(),'binding refusal has no effects');controls.append(dict(name=name,rejected=True,error_type=kind,message=message))
 reject_binding('actual_old_stale_helper_reused',lambda f:f.update({'CURRENT_TARGET_INTEGRATION.py':oldfiles['CURRENT_TARGET_INTEGRATION.py']}))
 def change_static(f):
  value=json.loads(f['CURRENT_STATIC_REQUEST.json']);value['matching_revision']['query_integration']['path']='/unbound/query.py';f['CURRENT_STATIC_REQUEST.json']=enc(value)
 reject_binding('wrong_complete_revision_Query_locator',change_static)
 def change_runner(f):
  original=pin(files['CURRENT_TARGET_INTEGRATION.py'])['sha256'].encode();need(f['RUN_SOURCE_CURRENT.py'].count(original)==1,'one runner helper pin preimage');f['RUN_SOURCE_CURRENT.py']=f['RUN_SOURCE_CURRENT.py'].replace(original,b'0'*64)
 reject_binding('wrong_runner_helper_pin',change_runner)
 need(len(controls)==57 and len({x['name']for x in controls})==57,'all original36 and new21 exact refusals')
 report=dict(schema='r54.matching.source-v5.actual-receipts-pure-gates.v1',status='PASS_SEVEN_FULL_ACTUAL_VALIDATORS_AND57_REFUSALS',controller=pin(new),whole_actual_local_input_count=len(table),whole_actual_local_input_bytes=sum(len(b)for b in table.values()),whole_actual_local_rows=[bypath[p]for p in sorted(table)],positive=dict(core_failure=core,current_preload=current,previous_preload=prior,previous_Query_failure=latest,previous_v4_preload=previous_v4,actual_v4_revision_failure=revision_failure,current_revision_binding=revision_binding),refusals=controls,NoEffects_original_guard=pin(guard),original124_or_more_cached_bytes_replaced_by_stubs=False,full605_fixed_input_derive_executed=False,H_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
 print(json.dumps(P.save('LOCAL_SEVEN_ACTUAL_VALIDATORS_AND57_REFUSALS.json',enc(report)),sort_keys=True))
if __name__=='__main__':main()
