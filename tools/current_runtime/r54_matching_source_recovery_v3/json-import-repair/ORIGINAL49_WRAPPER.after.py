import copy,json
from pathlib import Path
def checks(M,packet,table,files,bundle,G,exact_locks,need,pin,enc):
 q=packet['request'];calls=[]
 def read(r):calls.append(r);return table[r['path']]
 negative=[]
 def refuse(name,call):
  calls.clear()
  with G.NoEffects()as guard:
   try:call()
   except (ValueError,AssertionError,KeyError,TypeError)as error:message=str(error)
   else:raise AssertionError('accepted '+name)
  need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','rejected without filesystem/process effects')
  negative.append(dict(name=name,rejected=True,error=message,whole_reads=len(calls),effects=0))
 for name,change in [('unbound',lambda x:x['request'].__setitem__('ready',False)),('increased_CPU',lambda x:x['request']['resource'].__setitem__('cpu_seconds',16)),('increased_SOURCE_budget',lambda x:x['request']['SOURCE_resource'].__setitem__('timeout_seconds',181)),('increased_outer_budget',lambda x:x['request']['outer_resource'].__setitem__('timeout_seconds',421)),('removed_fixed_input',lambda x:x['request']['fixed_inputs'].pop())]:
  wrong=copy.deepcopy(packet);change(wrong);refuse('frozen_'+name,lambda wrong=wrong:M.derive_install(read,wrong))
  if name!='removed_fixed_input':
   saved=M.INSTALL_SPEC_PIN;M.INSTALL_SPEC_PIN=pin(enc(wrong['request']))
   try:refuse('semantic_'+name,lambda wrong=wrong:M.derive_install(read,wrong))
   finally:M.INSTALL_SPEC_PIN=saved
 for name,path in [('truncated_first_part',q['bundle_parts'][0]['path']),('changed_original_physical',q['original_physical_gate']['path']),('changed_original_SOURCE',q['original_stage']['SOURCE_CURRENT.py']['path']),('changed_current_tensor',q['current_endpoint']['source_index']['path'].rsplit('/',1)[0]+'/candidate/client14/heptatorch/_tensor.py'),('changed_actual_Client',q['actual_reports']['client_report']['path']),('changed_actual_Query',q['actual_reports']['query_report']['path']),('changed_failed_START',q['prior_attempt']['files']['start_raw']['path'])]:
  saved=table[path];table[path]=saved[:-1]if name=='truncated_first_part'else saved+b'\n'
  try:refuse(name,lambda:M.derive_install(read,packet))
  finally:table[path]=saved
 for e in exact_locks:
  path=e['path'];saved=table[path];need(saved==b'','actual complete zero-byte lock fixture')
  table[path]=b'x'
  try:refuse('nonempty_exact_lock_'+Path(path).name,lambda:M.derive_install(read,packet))
  finally:table[path]=saved
  del table[path]
  try:refuse('missing_exact_lock_'+Path(path).name,lambda:M.derive_install(read,packet))
  finally:table[path]=saved
 cached={p:table[p]for p in q['cache_paths']}
 for name,role,field,value in [('Client_not_PASS','client_report','status','FAIL'),('Client_false_SOURCE_qualification','client_report','full_SOURCE_admission','PASS'),('Query_not_PASS','query_report','status','FAIL'),('Query_model_execution_relabel','query_report','model_executed',True),('source110_false_native_claim','source110_report','source_compiler_linker_native_executed',True)]:
  wrong=dict(cached);p=q['actual_reports'][role]['path'];doc=json.loads(wrong[p]);doc[field]=value;wrong[p]=enc(doc);refuse(name,lambda wrong=wrong:M.install_validate_actual(q,files,wrong))
 mutations=[('prior_false_PASS','report',lambda d:d.__setitem__('status','PASS')),('prior_different_error','report',lambda d:d['error'].__setitem__('message','other')),('prior_inherited_qualification','report',lambda d:d.__setitem__('full_SOURCE_admission','PASS')),('prior_rounded_integer','start_raw',lambda d:d['job'].__setitem__('request_fingerprint',13567916257789810000)),('prior_timeout','status_raw',lambda d:d.__setitem__('timed_out',True)),('prior_partial_stream','streams_raw',lambda d:d['stdout'].__setitem__('eof',False))]
 for name,role,change in mutations:
  wrong=dict(cached);p=q['prior_attempt']['files'][role]['path'];doc=json.loads(wrong[p]);change(doc);wrong[p]=enc(doc);refuse(name,lambda wrong=wrong:M.install_validate_prior_failure(q,wrong))
 need(type(bundle)is dict,'whole bundle supplied by exact positive derivation')
 for name in ['stage/RUN_SOURCE_CURRENT.py.inverse.json','physical/PHYSICAL_GATE_WHOLE_INVERSE.json']:
  v=json.loads(bundle['proofs'][name]);bad=copy.deepcopy(v)
  if 'offset'in bad['edits'][0]:bad['edits'][0]['offset']+=1
  else:bad['edits'][0]['after_utf8']+='\n'
  refuse('altered_whole_inverse_'+name,lambda bad=bad,v=v:M.install_inverse(bad,v['before']['whole_utf8'].encode(),v['after']['whole_utf8'].encode()))
 return negative
