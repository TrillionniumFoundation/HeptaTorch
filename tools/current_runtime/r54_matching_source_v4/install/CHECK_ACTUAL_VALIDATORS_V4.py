"""Run new pure gates on complete actual files, with original no-effects guard."""
import copy,hashlib,importlib.util,json,pathlib,types
W=pathlib.Path(__file__).absolute().parent
s=importlib.util.spec_from_file_location('prepare_v4',W/'PREPARE_INSTALLER_V4.py');P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
need,pin,enc=P.need,P.pin,P.enc
def mod(name,b):
 m=types.ModuleType(name);exec(compile(b,name,'exec'),m.__dict__);return m
def main():
 source,oldraw,oldq,q,files,bundle,table=P.build();new=(W/'prepared/MATERIALIZE_SOURCE27.v4.py').read_bytes();M=mod('_exact_new_installer',new)
 guard=pathlib.Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/ORIGINAL_NO_EFFECTS.py').read_bytes();need(pin(guard)==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'complete original NoEffects authority');G=mod('_original_noeffects',guard)
 oldpre_raw=json.loads((P.R/'originals/PRELOAD_EXECUTION_ARGS.actual_payload.json').read_bytes())['stdin'].encode();oldpre=json.loads(oldpre_raw)
 for e in oldpre['files']:table[e['row']['path']]=e['utf8'].encode()
 for n,e in oldq['latest_attempt']['controls'].items():table[e['path']]=(P.R/'original-stage-v2'/n).read_bytes()
 for role,n in [('report','LATEST_REPORT.json'),('handoff','LATEST_HANDOFF.json')]:table[oldq['latest_attempt']['files'][role]['path']]=(P.R/'originals'/n).read_bytes()
 for role,n in [('actual','ACTUAL.json'),('wait4','WAIT4.json'),('stdout','stdout.log'),('stderr','stderr.log')]:table[oldq['latest_attempt']['query_child'][role]['path']]=(P.R/'originals'/('QUERY_CHILD_'+n)).read_bytes()
 table[oldq['actual_preload']['report']['path']]=(P.R/'originals/ACTUAL_PRELOAD_V3_REPORT.json').read_bytes();table[oldq['actual_preload']['request']['path']]=oldpre_raw
 bypath={r['path']:r for r in q['fixed_inputs']};need(all(p in bypath and pin(b)==P.ident(bypath[p])for p,b in table.items()),'every actual local cached byte equals a complete fixed row')
 with G.NoEffects()as g:
  core=M.install_validate_core_failure(q,table);current=M.install_validate_current_preload(q,table);prior=M.install_validate_actual_preload(oldq,table);latest=M.install_validate_latest_failure(q,table)
 need(not g.events and not g.stdout.getvalue()and not g.stderr.getvalue(),'all four pure actual validators produce no effects')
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
 ]:reject(name,M.install_validate_current_preload,row,change)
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
 report=dict(schema='r54.matching.source-v4.actual-receipts-pure-gates.v1',status='PASS_FOUR_FULL_ACTUAL_VALIDATORS_AND36_REFUSALS',controller=pin(new),whole_actual_local_input_count=len(table),whole_actual_local_input_bytes=sum(len(b)for b in table.values()),whole_actual_local_rows=[bypath[p]for p in sorted(table)],positive=dict(core_failure=core,current_preload=current,previous_preload=prior,previous_Query_failure=latest),refusals=controls,NoEffects_original_guard=pin(guard),original124_or_more_cached_bytes_replaced_by_stubs=False,full524_fixed_input_derive_executed=False,H_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
 print(json.dumps(P.save('LOCAL_FOUR_ACTUAL_VALIDATORS_AND36_REFUSALS.json',enc(report)),sort_keys=True))
if __name__=='__main__':main()
