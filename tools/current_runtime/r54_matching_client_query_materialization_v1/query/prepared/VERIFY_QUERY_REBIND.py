"""Pure complete endpoint/inverse checks; no model, SOURCE or native execution."""
import ast,copy,hashlib,json,pathlib,resource,signal,tarfile,time,types
HERE=pathlib.Path(__file__).parent
BASE=pathlib.Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
P=HERE/'prepared'
ARCHIVE=pathlib.Path('/workspace/scratch/d5c0a953b5f8/type54-static/SOURCE.tar.xz')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(name,value):
 raw=enc(value);p=HERE/name
 with p.open('xb')as f:f.write(raw)
 need(p.read_bytes()==raw,'complete local result readback');return dict(path=str(p),**pin(raw))
def module(name,path):
 raw=path.read_bytes();ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path)
 exec(compile(raw,str(path),'exec'),m.__dict__);return m,raw
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(120)
 start=time.monotonic();cpu=time.process_time()
 Q,raw=module('_current_query_checked',P/'query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py')
 T,traw=module('_current_query_task_checked',P/'query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py')
 prepare,prepare_raw=module('_query_preparer',HERE/'PREPARE_QUERY_REBIND.py')
 contract=json.loads((P/'PRODUCER_CONTRACT.json').read_bytes());readset=json.loads((P/'COMPLETE_READ_SET.json').read_bytes())
 original=(BASE/'original-stage/PAGE_CURSOR_QUERY_INTEGRATION.py').read_bytes()
 original_task=(BASE/'original-stage/PAGE_CURSOR_QUERY_GROUP_TASK.py').read_bytes()
 oldk=json.loads(ast.literal_eval(next(n for n in ast.parse(original).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='K').value.args[0]))
 need(Q.K['unit']==contract['unit']and contract['resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648),'original SOURCE180/2GiB and explicit unit')
 inverse_results=[]
 for name,old,new in [('INTEGRATION',original,raw),('TASK',original_task,traw)]:
  for prefix in('WHOLE_','MATCHING_'):
   n=prefix+name+('_INVERSE.json'if prefix=='WHOLE_'else'_WHOLE_INVERSE.json')
   iv=json.loads((P/n).read_bytes());prepare.replay(iv,expected_after=new,expected_before=old if prefix=='MATCHING_'else None)
   inverse_results.append(dict(name=n,steps=len(iv['edits']),before=ident(iv['before']),after=ident(iv['after']),whole_forward_and_reverse=True))
 iv=json.loads((P/'WHOLE_MODEL_INVERSE.json').read_bytes());prepare.replay(iv,expected_after=(P/'query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py').read_bytes())
 inverse_results.append(dict(name='WHOLE_MODEL_INVERSE.json',steps=len(iv['edits']),before=ident(iv['before']),after=ident(iv['after']),whole_forward_and_reverse=True))
 def function(data,name):
  n=next(n for n in ast.parse(data).body if isinstance(n,ast.FunctionDef)and n.name==name)
  return b''.join(data.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 need(function(raw,'original_endpoint').split(b'\n',2)[2]==function(original,'endpoint').split(b'\n',1)[1],'entire original endpoint predicate body')
 preserve=['factory_binding_negatives','full_inverse','reconstruct_reference_owner','owner_relation','program_relation','binding_negatives','run_whole_model']
 need(all(function(original,n)==function(raw,n)for n in preserve),'all seven whole source/model/Owner functions unchanged')
 need(Q.MATCHING_SOURCE_LINEAGE==T.MATCHING_SOURCE_LINEAGE==contract['matching_source_lineage'],'complete producer/consumer lineage')
 archive_raw=ARCHIVE.read_bytes()
 need(pin(archive_raw)==dict(bytes=2585348,sha256='4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9'),'complete actual110 archive')
 old_source=json.loads((BASE/'ORIGINAL_canonical_index.json').read_bytes());old_origin=json.loads((BASE/'ORIGINAL_origin_index.json').read_bytes())
 old_groups={g:{}for g,_ in Q.GROUPS};table={};seen=[]
 with tarfile.open(ARCHIVE,'r:xz')as t:
  members=t.getmembers();need(len(members)==110 and all(m.isfile()for m in members),'all110 regular archive members')
  names={m.name for m in members};need(len(names)==110,'all110 unique archive members')
  for g,n in Q.GROUPS:
   directory='canonical-client14'if g=='canonical_client14'else g
   need(len(old_source[g])==n and old_source[g]==old_origin[g],'original110 roles')
   for name,r in old_source[g].items():
    member=directory+'/'+name;need(member in names,'complete named original member')
    b=t.extractfile(member).read();need(pin(b)==ident(r),'entire original110 bytes: '+member)
    old_groups[g][name]=b;table[r['path']]=b;seen.append(dict(group=g,name=name,**pin(b)))
 for k,local in [('source_index',BASE/'ORIGINAL_canonical_index.json'),('original_index',BASE/'ORIGINAL_origin_index.json'),
  ('member_path_map',BASE/'ORIGINAL_member_map.json'),('current_parent_index',HERE/'inputs/prior_parent.json'),('current_composition',HERE/'inputs/prior_composition.json')]:
  b=local.read_bytes();need(pin(b)==ident(Q.PRIOR_ENDPOINT_K[k]),'whole prior metadata');table[Q.PRIOR_ENDPOINT_K[k]['path']]=b
 names={'source_index':'SOURCE_INDEX.prepared.json','original_index':'ORIGIN_SOURCE_INDEX.prepared.json','member_path_map':'MEMBER_PATH_MAP.prepared.json',
  'current_composition':'COMPLETE110_DERIVATION.json','matching_patch_inverse':'CLIENT_PATCH_WHOLE_INVERSE.json','matching_patch_manifest':'MATCHING_CLIENT_CANDIDATE.json'}
 for k,n in names.items():
  b=(BASE/'expected'/n).read_bytes();need(pin(b)==ident(Q.K[k]),'whole current metadata');table[Q.K[k]['path']]=b
 patch=json.loads(table[Q.K['matching_patch_inverse']['path']]);groups={g:dict(x)for g,x in old_groups.items()}
 groups['client14']['heptatorch/_tensor.py']=patch['candidate_utf8'].encode();new_source=json.loads(table[Q.K['source_index']['path']])
 for g,_ in Q.GROUPS:
  for name,r in new_source[g].items():
   b=groups[g][name];need(pin(b)==ident(r),'entire current110 bytes');table[r['path']]=b
 catalog={r['path']:r for r in readset['endpoint_complete_reads']}
 need(len(catalog)==len(table)==231 and set(catalog)==set(table),'all231 finite inputs, no directory authority')
 for path,b in table.items():need(pin(b)==ident(catalog[path]),'complete catalog bytes')
 calls=[]
 def read(path,expected=None):
  path=str(path);need(path in table,'read outside fixed finite catalog');b=table[path]
  if expected is not None:need(pin(b)==ident(expected),'immutable expected read identity')
  calls.append(dict(path=path,**pin(b)));return b
 def forbidden(*a,**k):raise AssertionError('model/profile/native prohibited in pure control')
 Q.profile=forbidden;Q.run_whole_model=forbidden;Q.module=forbidden
 endpoint={k:Q.K[k]for k in('source_index','original_index','member_path_map')}
 result=Q.endpoint(endpoint,groups,read)
 need(len(calls)==231 and {r['path']for r in calls}==set(catalog),'actual complete231-call production endpoint')
 need(result[:3]==tuple(json.loads(table[Q.K[k]['path']])for k in('source_index','original_index','member_path_map')),'complete production endpoint objects')
 need(len(result[3])==110 and all(result[3][(g,n)]['after']==new_source[g][n]for g,_ in Q.GROUPS for n in new_source[g]),'all110 returned exact members')
 positive_calls=copy.deepcopy(calls);positive_result=dict(source=result[0],origin=result[1],member_map=result[2],source_lineage=Q.MATCHING_SOURCE_LINEAGE)
 fixedK=copy.deepcopy(Q.K);fixed_table=dict(table);controls=[]
 def reject(name,action,fragment):
  nonlocal table,calls
  Q.K=copy.deepcopy(fixedK);table=dict(fixed_table);calls=[]
  test_groups={g:dict(x)for g,x in groups.items()};test_endpoint=copy.deepcopy({k:Q.K[k]for k in('source_index','original_index','member_path_map')})
  try:
   action(test_groups,test_endpoint);Q.endpoint(test_endpoint,test_groups,read)
  except AssertionError as error:
   need(fragment in str(error),'specific actual rejection: '+name+' / '+str(error))
   controls.append(dict(name=name,rejected=True,error=str(error),expected_fragment=fragment,reads_before_rejection=len(calls)))
  else:raise AssertionError('admitted negative '+name)
  finally:Q.K=copy.deepcopy(fixedK);table=dict(fixed_table)
 def mutable_world():return {k:json.loads(table[Q.K[k]['path']])for k in names}
 def rebind_world(w,ep):
  # Only isolated metadata fixtures are rebound; production constants are restored.
  for k in('matching_patch_inverse','matching_patch_manifest'):
   p=Q.K[k]['path'];b=enc(w[k]);Q.K[k]=dict(path=p,**pin(b));table[p]=b
  c=w['current_composition'];c['patch_inverse']=Q.K['matching_patch_inverse'];c['patch_manifest']=Q.K['matching_patch_manifest']
  p=Q.K['current_composition']['path'];b=enc(c);Q.K['current_composition']=dict(path=p,**pin(b));table[p]=b
  for k in('original_index','source_index'):
   w[k]['composition']=Q.K['current_composition']
   if k=='source_index':w[k]['original_index']=Q.K['original_index']
   p=Q.K[k]['path'];b=enc(w[k]);Q.K[k]=dict(path=p,**pin(b));table[p]=b
  m=w['member_path_map'];m['source_index']=Q.K['source_index'];m['origin_index']=Q.K['original_index'];m['whole_derivation']=Q.K['current_composition']
  p=Q.K['member_path_map']['path'];b=enc(m);Q.K['member_path_map']=dict(path=p,**pin(b));table[p]=b
  ep.update({k:Q.K[k]for k in ep})
 def meta(mutate):
  def action(g,ep):
   w=mutable_world();mutate(w);rebind_world(w,ep)
  return action
 reject('wrong_endpoint_identity',lambda g,e:e['source_index'].update(path=e['source_index']['path']+'.copy'),'exact matching canonical')
 reject('extra_role',lambda g,e:g.update(extra={}),'complete matching physical roles')
 reject('missing_matching_member',lambda g,e:g['client14'].pop('heptatorch/_native.py'),'whole physical group: client14')
 reject('old_matching_tensor',lambda g,e:g['client14'].__setitem__('heptatorch/_tensor.py',patch['original_utf8'].encode()),'entire matching client source endpoints')
 for label,g,n in [('source82','source82','tools/current_runtime/build.py'),('canonical','canonical_client14','heptatorch/_native.py'),('other_matching','client14','heptatorch/_native.py')]:
  reject('changed_'+label,lambda gs,e,g=g,n=n:gs[g].__setitem__(n,gs[g][n]+b'\n'),'complete original/local/current identity')
 reject('wrong_source_schema',meta(lambda w:w['source_index'].__setitem__('schema','old')),'complete matching canonical16 and origin16 schemas')
 reject('wrong_origin_parent',meta(lambda w:w['original_index'].__setitem__('parent_index',oldk['original_index'])),'complete matching current-to-prior canonical lineage')
 reject('changed_hia_shape',meta(lambda w:w['source_index'].__setitem__('functions',4471)),'matching complete4470 counts')
 reject('increased_original_limit',meta(lambda w:w['source_index']['limits'].__setitem__('functions',257)),'matching complete4470 counts')
 reject('qualification_transferred',meta(lambda w:w['source_index'].__setitem__('qualification',True)),'unqualified matching physical source inputs')
 reject('false_all110_normalization',meta(lambda w:w['member_path_map'].__setitem__('normalization_preserves_all110_member_bytes',True)),'explicit one-client change')
 reject('wrong_unchanged109',meta(lambda w:w['member_path_map'].__setitem__('unchanged_members',108)),'explicit one-client change')
 reject('wrong_changed_one',meta(lambda w:w['member_path_map'].__setitem__('changed_members',2)),'explicit one-client change')
 reject('wrong_prior_map',meta(lambda w:w['member_path_map']['original_member_map'].__setitem__('sha256','0'*64)),'complete matching map endpoint and prior identity')
 reject('wrong_composition_prior',meta(lambda w:w['current_composition']['original_endpoint'].__setitem__('source_index',oldk['original_index'])),'whole matching derivation')
 reject('composition_claims_native_read',meta(lambda w:w['current_composition'].__setitem__('native_target_whole_read',True)),'matching derivation exact scope')
 reject('composition_claims_SOURCE',meta(lambda w:w['current_composition'].__setitem__('full_SOURCE_admission',True)),'matching derivation exact scope')
 reject('composition_members_differ',meta(lambda w:w['current_composition']['members'].pop()),'whole110 exact matching derivation/map membership')
 def duplicate(w):
  for k in('member_path_map','current_composition'):w[k]['members'][1]=copy.deepcopy(w[k]['members'][0])
 reject('duplicate_member',meta(duplicate),'unique whole110 matching map')
 def wrong_equal(w):
  for k in('member_path_map','current_composition'):w[k]['members'][0]['byte_equal']=False
 reject('false_member_byte_equality',meta(wrong_equal),'whole matching before/after byte equality')
 def bad_after(w):
  for k in('member_path_map','current_composition'):w[k]['members'][0]['after']['path']+='x'
 reject('wrong_after_row',meta(bad_after),'whole matching member path/row relation')
 reject('wrong_patch_schema',meta(lambda w:w['matching_patch_inverse'].__setitem__('schema','other')),'complete matching client inverse schema')
 reject('missing_edit',meta(lambda w:w['matching_patch_inverse']['ordered_whole_source_steps'].pop()),'all four complete matching client edits')
 reject('wrong_edit_ordinal',meta(lambda w:w['matching_patch_inverse']['ordered_whole_source_steps'][0].__setitem__('ordinal',2)),'all four complete matching client edits')
 reject('wrong_edit_input',meta(lambda w:w['matching_patch_inverse']['ordered_whole_source_steps'][1]['input'].__setitem__('sha256','0'*64)),'whole matching client edit input')
 reject('wrong_edit_output',meta(lambda w:w['matching_patch_inverse']['ordered_whole_source_steps'][1]['output'].__setitem__('sha256','0'*64)),'whole matching client edit output')
 reject('wrong_edit_before',meta(lambda w:w['matching_patch_inverse']['ordered_whole_source_steps'][0].__setitem__('before','missing-before')),'one complete occurrence')
 reject('wrong_edit_after',meta(lambda w:w['matching_patch_inverse']['ordered_whole_source_steps'][0].__setitem__('after','wrong-after')),'whole matching client edit output')
 reject('wrong_original_client',meta(lambda w:w['matching_patch_inverse'].__setitem__('original_utf8',w['matching_patch_inverse']['original_utf8']+'\n')),'entire matching client source endpoints')
 reject('wrong_candidate_client',meta(lambda w:w['matching_patch_inverse'].__setitem__('candidate_utf8',w['matching_patch_inverse']['candidate_utf8']+'\n')),'entire matching client source endpoints')
 reject('manifest_claims_native',meta(lambda w:w['matching_patch_manifest'].__setitem__('native_execution',True)),'matching client manifest remains input-only')
 reject('manifest_missing_file',meta(lambda w:w['matching_patch_manifest']['candidate_files'].pop()),'all fourteen matching client manifest files')
 reject('manifest_reduces_3043',meta(lambda w:w['matching_patch_manifest'].__setitem__('original_3043_cases_per_client',3042)),'original client population and native budget metadata retained')
 reject('manifest_increases_budget',meta(lambda w:w['matching_patch_manifest'].__setitem__('original_native_limit_seconds',1201)),'original client population and native budget metadata retained')
 Q.K=copy.deepcopy(fixedK);table=dict(fixed_table);calls=[]
 final=Q.endpoint(endpoint,groups,read)
 need(final==result and calls==positive_calls,'entire positive result/read sequence unchanged after all controls')
 for r in contract['all26_control_rows']:
  name=r['path'].removeprefix(contract['query_root']+'/');need(pin((P/name).read_bytes())==ident(r),'all26 complete final reads')
 need(len(controls)==36 and len({r['name']for r in controls})==36,'all36 pure negative controls')
 fact=write('COMPLETE_ENDPOINT_FACT.json',positive_result)
 checks=dict(schema='r54.matching-inspection.query-local-pure-controls.v1',status='PASS_PURE_ENDPOINT_AND_COMPLETE_INVERSES_ONLY',
  integration=pin(raw),task=pin(traw),preparer=pin(prepare_raw),checker=pin(pathlib.Path(__file__).read_bytes()),
  source_archive=pin(archive_raw),all110_original_members=seen,all231_complete_endpoint_reads=positive_calls,
  complete_endpoint_fact=fact,source_lineage=Q.MATCHING_SOURCE_LINEAGE,inverses=inverse_results,
  original_endpoint_body_unchanged=True,seven_complete_functions_unchanged=True,
  controls=controls,negative_controls=36,original22_assets_retained=True,final26_reads=True,
  all_original_models_and_negatives_not_executed=True,all_original_model_entrypoints_retained=True,
  original_SOURCE_budget=contract['resource'],H_process_started=False,SOURCE_executed=False,model_executed=False,native_executed=False,
  current_SOURCE_admission=None,query_model_qualification=None,
  elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  verification_budget=dict(cpu_seconds=60,alarm_seconds=120,memory_max_bytes=536870912))
 r=write('LOCAL_PURE_ACTUAL.json',checks);signal.alarm(0)
 print(json.dumps(dict(status=checks['status'],negative_controls=36,endpoint_reads=231,report=r,elapsed_seconds=checks['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
