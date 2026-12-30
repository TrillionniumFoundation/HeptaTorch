"""Exercise the full SOURCE27 derivation, exact whole inverses and refusal gates."""
import ast,base64,copy,hashlib,json,os,resource,time,types,zlib
from pathlib import Path
HERE=Path(__file__).parent;OUT=HERE/'install-locks-v3';TOTAL=HERE.parent/'source-total'
INTEGRATION=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(name,b):
 m=types.ModuleType(name);m.__file__='<'+name+'>';exec(compile(b,m.__file__,'exec'),m.__dict__);return m
def top(b):return{n.name:b''.join(b.splitlines(keepends=True)[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def replay(v):
 before=v['before']['whole_utf8'].encode();after=v['after']['whole_utf8'].encode();value=before
 need(pin(before)=={k:v['before'][k]for k in('bytes','sha256')}and pin(after)=={k:v['after'][k]for k in('bytes','sha256')},'whole inverse endpoint identities')
 for e in v['edits']:
  at=e['offset'];x=e['before_utf8'].encode();y=e['after_utf8'].encode();need(pin(value)==e['input']and value[at:at+len(x)]==x,'entire forward input and span');value=value[:at]+y+value[at+len(x):];need(pin(value)==e['output'],'entire forward output')
 need(value==after,'complete candidate reconstructed')
 for e in reversed(v['edits']):
  at=e['offset'];x=e['before_utf8'].encode();y=e['after_utf8'].encode();need(pin(value)==e['output']and value[at:at+len(y)]==y,'entire reverse input and span');value=value[:at]+x+value[at+len(y):];need(pin(value)==e['input'],'entire reverse output')
 need(value==before,'complete predecessor restored');return dict(before=pin(before),after=pin(after),steps=len(v['edits']))
def main():
 started=time.monotonic();code=(OUT/'MATERIALIZE_SOURCE27_RETRY.v3.py').read_bytes();M=mod('_SOURCE27_installer',code);raw=(OUT/'SOURCE_INSTALL_PACKET.json').read_bytes();packet=json.loads(raw);q=packet['request']
 need(pin(raw)==M.INSTALL_PACKET_PIN and pin(enc(q))==M.INSTALL_SPEC_PIN,'entire frozen packet and request')
 F=mod('_SOURCE27_fixture', (HERE/'SOURCE27_LOCKS_LOCAL_INPUT_FIXTURE.py').read_bytes());F.HERE=HERE;table=F.build(q)
 guard_raw=(INTEGRATION.parent/'ORIGINAL_NO_EFFECTS.py').read_bytes();need(pin(guard_raw)==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'whole original NoEffects')
 G=mod('_original_noeffects',guard_raw);calls=[]
 def read(r):calls.append(r);return table[r['path']]
 with G.NoEffects()as guard:files,proof=M.derive_install(read,packet)
 need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','pure complete derive without effects')
 need(calls==q['bundle_parts']+q['fixed_inputs']and len(calls)==370 and sum(r['bytes']for r in calls)==78223686,'complete eight predecode reads plus362 fixed whole reads')
 need(proof['whole_input_rows']==q['fixed_inputs']and proof['ordered_whole_input_reads']==calls and proof['whole_reads']==370,'accurate complete input read accounting')
 need(len(files)==27 and all(files[n]==(HERE/'stage'/n).read_bytes()for n in files),'all27 exact controls')
 need(len(proof['whole_inverse_checks'])==21 and len(proof['AST'])==16 and proof['prior_failure']['previous_failure_preserved']is True,'all21 inverses16 AST and genuine prior failure')
 positive=dict(ordered_reads=len(calls),fixed_input_count=len(q['fixed_inputs']),fixed_input_bytes=q['fixed_input_bytes'],ordered_input_bytes=sum(r['bytes']for r in calls),complete_files=len(files),whole_inverse_checks=len(proof['whole_inverse_checks']),AST_count=len(proof['AST']),proof=pin(enc(proof)))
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
 for e in json.loads((OUT/'EXACT_TEN_LOCK_ROWS.json').read_bytes()):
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
 bundle=json.loads((HERE/'SOURCE_INSTALL_BUNDLE.decoded.json').read_bytes())
 for name in ['stage/RUN_SOURCE_CURRENT.py.inverse.json','physical/PHYSICAL_GATE_WHOLE_INVERSE.json']:
  v=json.loads(bundle['proofs'][name]);bad=copy.deepcopy(v)
  if 'offset'in bad['edits'][0]:bad['edits'][0]['offset']+=1
  else:bad['edits'][0]['after_utf8']+='\n'
  refuse('altered_whole_inverse_'+name,lambda bad=bad,v=v:M.install_inverse(bad,v['before']['whole_utf8'].encode(),v['after']['whole_utf8'].encode()))
 whole=json.loads((OUT/'CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json').read_bytes());direct=json.loads((OUT/'SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json').read_bytes());cumulative_result=replay(whole);direct_result=replay(direct)
 before=whole['before']['whole_utf8'].encode();need(before==(INTEGRATION/'MATERIALIZE_SOURCE110.v2.py').read_bytes()and whole['after']['whole_utf8'].encode()==code,'entire original39823 and current controller')
 original_top=top(before);new_top=top(code);need(all(new_top[n]==b for n,b in original_top.items()),'every original helper/function/class unchanged')
 prior_top=top(direct['before']['whole_utf8'].encode());need(new_top==prior_top,'every complete predecessor function and class byte-identical')
 need(code.count(b'closed_tree(Path(root),names)')==2,'both actual Path boundary repairs remain')
 args=json.loads((OUT/'SOURCE_INSTALL_EXECUTION_ARGS.json').read_bytes());need(args['args'][-1].encode()==code and args['stdin'].encode()==raw,'exact full H tool projection')
 outer_raw=(OUT/'SOURCE_EXECUTION_ARGS.json').read_bytes();need(json.loads(outer_raw)==q['outer_args']and pin(outer_raw)=={k:q['outer_launch'][k]for k in('bytes','sha256')},'whole outer execution projection')
 li=json.loads((OUT/'SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.zlib_base64.json').read_bytes());packed=base64.b64decode(li['data_base64'],validate=True);decoded=zlib.decompress(packed);need(pin(packed)==li['compressed']and pin(decoded)==li['decoded'],'complete compressed launch inverse');launch_inverse=json.loads(decoded)
 a,b=(json.loads(launch_inverse[k]['whole_utf8'])for k in('before','after'));need(b==args and {k:v for k,v in a.items()if k not in launch_inverse['changed_fields']}=={k:v for k,v in b.items()if k not in launch_inverse['changed_fields']},'all nonidentity launch fields and original resources unchanged')
 for n in ['SOURCE_EXECUTION_ARGS_WHOLE_INVERSE.json','SOURCE_EXECUTION_ARGS_V1_V2_WHOLE_INVERSE.json','SOURCE_INSTALL_REQUEST_WHOLE_METADATA_INVERSE.json']:
  v=json.loads((OUT/n).read_bytes());a,b=(json.loads(v[k]['whole_utf8'])for k in('before','after'));fields=v.get('changed_fields',v.get('changed_top_level_fields'));need(sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k))==sorted(fields),'complete metadata difference '+n)
 report=dict(schema='r54.matching-inspection.source27-install-complete-local-check.v2',status='PASS_COMPLETE362_REAL_INPUTS_AND_EXACT_TEN_LOCK_REFUSALS',candidate=pin(code),packet=pin(raw),positive=positive,negative_controls=negative,negative_count=len(negative),whole_direct_inverse=direct_result,whole_cumulative_inverse=cumulative_result,all_original_functions_preserved=sorted(original_top),original_resource=q['resource'],original_SOURCE_resource=q['SOURCE_resource'],original_outer_resource=q['outer_resource'],elapsed_seconds=time.monotonic()-started,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,H_executed=False,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 result=enc(report);p=OUT/'SOURCE_INSTALL_LOCAL_CHECK.json'
 with p.open('xb')as f:f.write(result);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==result,'whole local result');print(json.dumps(dict(path=str(p),**pin(result),positive=positive,refusals=len(negative)),sort_keys=True))
if __name__=='__main__':main()
