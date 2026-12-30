"""Recover exact SOURCE27 inputs and freeze a new installation envelope.
This producer never invokes SOURCE, a model, a compiler, or install_main.
"""
import ast,base64,copy,hashlib,json,os,resource,signal,sys,time,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pairs(rows):
 d={}
 for k,v in rows:
  need(k not in d,'unique JSON field');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def ident(v):return{k:v[k]for k in('bytes','sha256')}
def top(b):
 return{n.name:b''.join(b.splitlines(keepends=True)[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def module(name,b):
 m=types.ModuleType(name);m.__file__='<'+name+'>';exec(compile(b,m.__file__,'exec'),m.__dict__);return m
def whole(v):
 b=v['whole_utf8'].encode();need(pin(b)==ident(v),'complete original UTF8 identity');return b
def inverse(before,edits):
 b=before;steps=[]
 for old,new in edits:
  x,y=old.encode(),new.encode();need(b.count(x)==1,'unique complete source edit '+old[:100]);at=b.index(x);a=b[:at]+y+b[at+len(x):]
  steps.append(dict(offset=at,before_utf8=old,after_utf8=new,input=pin(b),output=pin(a)));b=a
 v=dict(schema='r54.matching-inspection.complete-source-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(b),whole_utf8=b.decode()),edits=steps)
 replay(v);return b,v
def replay(v):
 a,b=whole(v['before']),whole(v['after']);x=a
 for e in v['edits']:
  p=e['offset'];f=e['before_utf8'].encode();t=e['after_utf8'].encode()
  need(pin(x)==e['input']and x[p:p+len(f)]==f,'whole inverse forward span');x=x[:p]+t+x[p+len(f):];need(pin(x)==e['output'],'whole inverse forward hash')
 need(x==b,'whole inverse forward endpoint')
 for e in reversed(v['edits']):
  p=e['offset'];f=e['before_utf8'].encode();t=e['after_utf8'].encode()
  need(pin(x)==e['output']and x[p:p+len(t)]==t,'whole inverse reverse span');x=x[:p]+f+x[p+len(t):];need(pin(x)==e['input'],'whole inverse reverse hash')
 need(x==a,'whole original restored')
 return dict(before=pin(a),after=pin(b),steps=len(v['edits']))
def meta_inverse(a,b):
 x,y=parse(a),parse(b);return dict(schema='r54.matching-inspection.complete-metadata-inverse.v1',before=dict(**pin(a),whole_utf8=a.decode()),after=dict(**pin(b),whole_utf8=b.decode()),changed_fields=sorted(k for k in set(x)|set(y)if x.get(k)!=y.get(k)))
def latest_validator(old):
 body=top(old)['install_validate_prior_failure'].decode()
 original_phases="['all220_and28component_and163query_inputs_complete','all110_original_FP8_query_and_current_root_orders_and_inverses','complete_current110_canonical_origin_mapping_and_exact_function_union','complete110_fsync_readback','query_original_groups_child_started_same180s2GiB_cgroup','early_core_preparation_child_started_no_gate_authority']"
 phases=original_phases[:-1]+",'all64_current_original14_SSA_CFG','actual_parent_physical_gate_authorized_early_prepared_core','eight_original_projection_rejections_complete_core_projection_collected_later','original_model_records_reverified_at_exact_root_then_query_inverse_corner_no_model_replay']"
 addition=""" child=prior['query_child'];need(set(child)=={'actual','wait4','stdout','stderr'},'all four complete original Query child records')
 ca=parse(cached[child['actual']['path']]);cw=parse(cached[child['wait4']['path']]);co=cached[child['stdout']['path']];ce=cached[child['stderr']['path']]
 need(ca['status']=='FAIL_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP'and ca['exit_code']==cw['exit_code']==1,'genuine complete failed Query child')
 need(ca['error']['type']=='AssertionError'and ca['error']['message']=='unknown input path is not an owned output '+q['current_endpoint']['source_index']['path'].rsplit('/',1)[0]+'/candidate','exact rejected lexical candidate directory')
 need('Path(mapping["candidate"])'in ca['error']['traceback']and 'query_path'in ca['error']['traceback'],'original lexical Path failure retained')
 need(ca['outer_resource']==q['SOURCE_resource']and ca['original_callables_and_all_predicates_unchanged']is True,'original complete Query callables and180s2GiB')
 need(ca['compiler_executed']is False and ca['native_executed']is False,'failed child conveys no execution qualification')
 need(ca['controller']==prior['query_controller']and ca['pid']==cw['pid'],'exact original controller and waited child')
 need(cw['both_streams_EOF']is True and cw['cancelled_due_to_parent_failure']is False and cw['terminated_by_parent']is False,'actual failure was neither truncated nor parent cancellation')
 need(cw['stdout']==child['stdout']and cw['stderr']==child['stderr']and len(co)==325 and ce==b'','complete child streams and exact rows')
 cs=parse(co);need(cs==dict(actual=child['actual'],status=ca['status']),'whole child stdout links exact ACTUAL')
 cg=ca['initial_cgroup'];need(cg==cw['source_cgroup_at_launch']and cg['memory_max']=='2147483648\\n'and cg['path'].endswith('/'+prior['unit']),'actual original SOURCE cgroup and memory boundary')
 for m in(ca['initial_memory'],cw['memory_at_launch'],cw['memory_at_collection']):
  need(all(m['events'][k]==0 for k in('oom','oom_kill','oom_group_kill')),'actual lexical failure has no OOM event')
 need(ca['elapsed_ns']==296539559 and ca['cpu_ns']==296510911,'exact original child timing retained without extrapolation')
"""
 edits=[
 ('def install_validate_prior_failure(q,cached):','def install_validate_latest_failure(q,cached):'),
 ("prior=q['prior_attempt']","prior=q['latest_attempt']"),
 ("len(old)==26","len(old)==27"),
 ("all26 complete failed-stage control bytes retained","all27 complete failed-stage control bytes retained"),
 ("r['phase']=='original64_14_SSA_CFG_current110'","r['phase']=='completed query collection and model-independent inverse work'"),
 ("'three exact current4470 canonical endpoint rows'","'original three-group child complete exit0'"),
 (original_phases,phases),
 ("13567916257789809803","8106866740047388758"),
 (" return dict(job_id=job,status=expected",addition+" return dict(job_id=job,status=expected"),
 ("whole_failed_controls=prior['controls'],original_raw_MCP_text_read_verbatim=True","whole_failed_controls=prior['controls'],whole_query_child_files=child,query_child_failure_preserved=True,original_raw_MCP_text_read_verbatim=True"),
 ]
 return inverse(body.encode(),edits)
PRELOAD_VALIDATOR="""def install_validate_actual_preload(q,cached):
 p=q['actual_preload'];r=parse(cached[p['report']['path']]);x=parse(cached[p['request']['path']])
 need(r['status']=='PASS_FOURTEEN_EXACT_PRELOAD_INPUTS_ONLY'and r['file_count']==14 and r['complete_bytes']==955587,'actual complete fourteen-file preload')
 need(r['written_files']==p['files']and r['closed_names']==sorted(p['files'])and r['request']==p['request'],'exact preload request, directory closure and written identities')
 need(len(r['all14_complete_readbacks'])==14 and all(e['entire_bytes_read']is True and p['files'][e['name']]==e['row']for e in r['all14_complete_readbacks']),'all fourteen complete actual readbacks')
 need(r['atomic_directory_publish']is True and r['all_validation_before_creation']is True and r['all_original_MCP_utf8_bytes_preserved']is True,'actual atomic and lossless preload')
 need(r['materialization_resource']==q['resource']and r['directory']==p['directory'],'original installation resources and fixed preload namespace')
 need(all(r[k]is False for k in('SOURCE_executed','model_executed','native_executed'))and r['full_SOURCE_admission']is None,'preload has no SOURCE or native qualification')
 need(x['schema']=='r54.matching-inspection.source-retry-complete-preload.v3'and x['create_only']is True and x['expected_version']=='absent'and x['no_overwrite_or_delete']is True,'original create-only preload authority')
 need(x['file_count']==14 and x['complete_bytes']==955587 and x['closed_names']==r['closed_names']and x['directory']==p['directory'],'complete actual original preload request')
 need(x['bundle']['parts']==q['bundle_parts']and all(x['bundle'][k]==q['bundle_'+k]for k in('base64','compressed','decoded')),'exact unchanged whole SOURCE27 bundle')
 need(len(x['files'])==14 and {e['name']:e['row']for e in x['files']}==p['files'],'complete preload file roles')
 for e in x['files']:need(e['utf8'].encode()==cached[e['row']['path']]and pin(e['utf8'].encode())==ident(e['row']),'all original preload bytes and raw MCP preserved')
 return dict(report=p['report'],request=p['request'],whole_written_files=p['files'],complete_files=14,complete_bytes=955587,actual_atomic_publication=True,qualification_transferred=False)

"""

def derive_metadata(read,A):
 before_launch=whole(A['old_launch']);need(pin(before_launch)==dict(bytes=321673,sha256='c1f935b95b38c5803f1afda3180a61e2e53a9fd3a69bf9cb99611776e7eecc07'),'whole original successful launch')
 L=parse(before_launch);old=L['args'][-1].encode();original_packet=L['stdin'].encode();oldq=parse(original_packet)['request']
 need(pin(old)==dict(bytes=63214,sha256='70722416f13eec97d92309959111acd6792eebf2ca9ad26de7b73211dcda3635')and pin(enc(oldq))==dict(bytes=237133,sha256='8b8d841373fa374b70728fd185c271c97897b658c681de1b2d086e2b149404c5'),'whole original controller and request')
 parent=oldq['parent'];inputs=A['recovery_inputs'];data={}
 for name,e in inputs.items():
  b=read(e);need(pin(b)==ident(e),'whole recovery input '+name);data[name]=b
 pp=parse(data['preload_request']);pr=parse(data['preload_report']);qr=parse(data['query_report']);preload_rows={e['name']:e['row']for e in pp['files']}
 need(len(preload_rows)==14 and pp['directory']==parent+'/r54-matching-inspection-source-retry-inputs-v3','fixed genuine predecessor preload')
 part_data=[]
 for e in pp['bundle']['parts']:
  b=read(e);need(pin(b)==ident(e),'each complete fixed bundle part');part_data.append(b)
 joined=b''.join(part_data);need(pin(joined)==pp['bundle']['base64'],'complete recovered base64 bundle')
 packed=base64.b64decode(joined,validate=True);need(pin(packed)==pp['bundle']['compressed'],'complete recovered compressed bundle')
 d=zlib.decompressobj();raw=d.decompress(packed,pp['bundle']['decoded']['bytes']+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==pp['bundle']['decoded'],'bounded complete recovered bundle')
 need(pin(raw)==dict(bytes=3525910,sha256='5dcc3852f9ba12f8069c50b65f346dcb83521775b47588d2671e5f7ad1819061'),'exact previously frozen SOURCE27 input bytes')
 bundle=parse(raw);need(set(bundle)=={'stage','proofs','query_contract'}and len(bundle['stage'])==27 and len(bundle['proofs'])==18,'all original bundle roles')
 files={n:s.encode()for n,s in bundle['stage'].items()};contract=parse(bundle['query_contract'].encode())
 need(pin(bundle['query_contract'].encode())==dict(bytes=89649,sha256='657d4881440b1b3176a774b9d7ed10bd05fd202806258768d025034321424064'),'whole independent Query v3 contract')
 q=copy.deepcopy(oldq)
 for k in('actual_output','audit','proposal_output','stage','stage_name','staging','unit'):
  need(q[k].endswith('v2')or 'v2.'in q[k]or 'v2-'in q[k],'fixed original v2 namespace');q[k]=q[k].replace('source-actual-v2','source-actual-v3').replace('source-materialization-v2','source-materialization-v3').replace('source-proposal-v2','source-proposal-v3').replace('source-controls-v2','source-controls-v3').replace('source-v2','source-v3')
 q['query_root']=parent+'/r54-matching-inspection-query-source-controls-v3'
 q['actual_reports']['query_report']=inputs['query_report'];q['query_binding']=qr['asset_binding'];q['query_written']=qr['written_files'];q['query_contract']=pin(bundle['query_contract'].encode())
 need(q['query_binding']==dict(path=q['query_root']+'/QUERY_ASSET_UNIT_BINDING.json',bytes=17765,sha256='0abcdf2ed344f0c37270e7614a22695ce1efbaff6078a8519cf0b66568dea90d'),'exact actual v3 Query binding')
 q['bundle_parts']=pp['bundle']['parts']
 for k in('base64','compressed','decoded'):q['bundle_'+k]=pp['bundle'][k]
 q['output_pins']={n:pin(b)for n,b in files.items()};q['proof_pins']={n:pin(s.encode())for n,s in bundle['proofs'].items()}
 outer=copy.deepcopy(oldq['outer_args']);outer['args'][-1]=q['stage']+'/RUN_SOURCE_CURRENT.py';outer['cwd']=q['stage'];outer['idempotency_key']=outer['idempotency_key'].replace('source-v2','source-v3')
 q['outer_args']=outer;q['outer_launch']=dict(path=q['audit']+'/SOURCE_EXECUTION_ARGS.json',**pin(enc(outer)))
 q['actual_preload']=dict(report=inputs['preload_report'],request=inputs['preload_request'],files=preload_rows,directory=pp['directory'])
 copies=pp['failed_source_v2_original_MCP_copies']
 lastfiles=dict(report=inputs['latest_report'],handoff=inputs['latest_handoff'],start_raw=copies['START.raw.json'],status_raw=copies['STATUS.raw.json'],streams_raw=copies['STREAMS.raw.json'])
 controls={n:dict(path=oldq['stage']+'/'+n,**p)for n,p in oldq['output_pins'].items()}
 children={k:inputs['child_'+k]for k in('actual','wait4','stdout','stderr')}
 q['latest_attempt']=dict(stage=oldq['stage'],stage_name=oldq['stage_name'],unit=oldq['unit'],actual_output=oldq['actual_output'],proposal_output=oldq['proposal_output'],job_id='1a2c66a1a77-49c7-207cd',outer_args=oldq['outer_args'],outer_complete_bytes=dict(stdout=1001,stderr=0),controls=controls,files=lastfiles,query_child=children,query_controller=oldq['query_written']['query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py'],original_Git_blobs=A['latest_original_Git_blobs'],raw_MCP_copies_are_verbatim=True)
 additions=list(preload_rows.values())+list(q['query_written'].values())+[q['query_binding'],inputs['query_report']]+list(controls.values())+[inputs['preload_report'],inputs['preload_request'],inputs['latest_report'],inputs['latest_handoff']]+list(children.values())
 fixed={e['path']:e for e in oldq['fixed_inputs']}
 for e in additions:
  need(e['path']not in fixed or fixed[e['path']]==e,'one exact identity per fixed path');fixed[e['path']]=e
 q['fixed_inputs']=[fixed[p]for p in sorted(fixed)];q['fixed_input_count']=len(fixed);q['fixed_input_bytes']=sum(e['bytes']for e in fixed.values())
 need(q['fixed_input_count']==440 and q['fixed_input_bytes']==81631289,'all362 original plus78 complete current fixed inputs')
 q['cache_paths']=sorted(set(oldq['cache_paths'])|{e['path']for e in additions})
 q['closed_directories'][q['query_root']]=sorted([*q['query_written'],'QUERY_ASSET_UNIT_BINDING.json','MATERIALIZATION_REPORT.json'])
 q['closed_directories'][pp['directory']]=pp['closed_names']
 q['closed_directories'][pp['directory']+'-materialization']=['REPORT.json','REQUEST.original.json']
 q['closed_directories'][oldq['stage']]=sorted(oldq['output_pins'])
 need(len(q['closed_directories'])==10 and all(q['closed_directories'][k]==v for k,v in oldq['closed_directories'].items()),'all six original closures plus four exact current closures')
 request_raw=enc(q);packet_raw=enc(dict(request=q))
 newhelper,helper_inverse=latest_validator(old)
 call=" actual=install_validate_actual(q,files,cached);prior_failure=install_validate_prior_failure(q,cached)"
 edits=[
  ('def derive_install(read_row,packet):',newhelper.decode()+'\n\n'+PRELOAD_VALIDATOR+'def derive_install(read_row,packet):'),
  (call,call+";latest_failure=install_validate_latest_failure(q,cached);actual_preload=install_validate_actual_preload(q,cached)"),
  ("io['current_input_bytes']==157855999","io['current_input_bytes']==157858124"),
  ("prior_failure=prior_failure,whole_input_rows=reads","prior_failure=prior_failure,latest_failure=latest_failure,actual_preload=actual_preload,whole_input_rows=reads"),
  ("current_SOURCE_input_bytes=157855999","current_SOURCE_input_bytes=157858124"),
  ("INSTALL_SPEC_PIN="+repr(pin(enc(oldq))),"INSTALL_SPEC_PIN="+repr(pin(request_raw))),
  ("INSTALL_PACKET_PIN="+repr(pin(original_packet)),"INSTALL_PACKET_PIN="+repr(pin(packet_raw))),
 ]
 code,code_inverse=inverse(old,edits);prior_cumulative=parse(whole(A['old_cumulative_inverse']));replay(prior_cumulative)
 need(whole(prior_cumulative['after'])==old,'complete cumulative predecessor ending')
 cumulative=dict(schema=prior_cumulative['schema'],before=prior_cumulative['before'],after=code_inverse['after'],edits=prior_cumulative['edits']+code_inverse['edits']);replay(cumulative)
 before_functions,after_functions=top(old),top(code)
 need(set(after_functions)==set(before_functions)|{'install_validate_latest_failure','install_validate_actual_preload'},'only two additive validation functions')
 need(all(after_functions[n]==b for n,b in before_functions.items()if n!='derive_install'),'every complete original helper including install_main and all resource calls preserved')
 need(after_functions['install_validate_prior_failure']==before_functions['install_validate_prior_failure'],'original first failure predicates retained verbatim')
 M=module('_recovered_source_installer',code);need(M.INSTALL_SPEC_PIN==pin(request_raw)and M.INSTALL_PACKET_PIN==pin(packet_raw),'whole current request and packet pins')
 launch=copy.deepcopy(L);launch['args'][-1]=code.decode();launch['stdin']=packet_raw.decode();launch['idempotency_key']='r54-matching-inspection-source27-query-path-v3-recovered-original-resources'
 need({k:v for k,v in launch.items()if k not in('args','stdin','idempotency_key')}=={k:v for k,v in L.items()if k not in('args','stdin','idempotency_key')},'all original install process fields retained')
 outputs={
 'MATERIALIZE_SOURCE27.recovered_v3.py':code,
 'SOURCE_INSTALL_REQUEST.json':request_raw,
 'SOURCE_INSTALL_PACKET.json':packet_raw,
 'SOURCE_INSTALL_EXECUTION_ARGS.json':enc(launch),
 'SOURCE_EXECUTION_ARGS.json':enc(outer),
 'SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json':enc(code_inverse),
 'CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json':enc(cumulative),
 'SOURCE_INSTALL_REQUEST_WHOLE_METADATA_INVERSE.json':enc(meta_inverse(enc(oldq),request_raw)),
 'SOURCE_EXECUTION_ARGS_V2_V3_WHOLE_INVERSE.json':enc(meta_inverse(enc(oldq['outer_args']),enc(outer))),
 'LATEST_FAILURE_VALIDATOR.py.txt':newhelper,
 'LATEST_FAILURE_VALIDATOR_WHOLE_INVERSE.json':enc(helper_inverse),
 'ACTUAL_PRELOAD_VALIDATOR.py.txt':PRELOAD_VALIDATOR.encode(),
 'EXACT_TEN_LOCK_ROWS.json':enc([e for e in oldq['fixed_inputs']if Path(e['path']).name.startswith('.hepta-lock-')]),
 }
 launch_inverse=enc(meta_inverse(before_launch,enc(launch)));compressed=zlib.compress(launch_inverse,9)
 outputs['SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.zlib_base64.json']=enc(dict(schema='r54.matching-inspection.complete-launch-inverse-zlib.v1',compressed=pin(compressed),decoded=pin(launch_inverse),data_base64=base64.b64encode(compressed).decode()))
 return outputs,M,q,parse(packet_raw),files,bundle

def run_refusals(M,packet,table,files,bundle,G,original_check):
 need(pin(original_check)==dict(bytes=11366,sha256='d06c3bdf74fcb6ad8ebe25a7245840fc34db10c447c1dab8a79806442209600b'),'whole original49 refusal source')
 text=original_check.decode();start=text.index(' negative=[]\n');end=text.index(' whole=json.loads',start);body=text[start:end]
 old_lines=(" for e in json.loads((OUT/'EXACT_TEN_LOCK_ROWS.json').read_bytes()):"," bundle=json.loads((HERE/'SOURCE_INSTALL_BUNDLE.decoded.json').read_bytes())")
 adapted,body_inverse=inverse(body.encode(),[(old_lines[0],' for e in exact_locks:'),(old_lines[1]," need(type(bundle)is dict,'whole bundle supplied by exact positive derivation')")])
 header="""import copy,json
from pathlib import Path
def checks(M,packet,table,files,bundle,G,exact_locks,need,pin,enc):
 q=packet['request'];calls=[]
 def read(r):calls.append(r);return table[r['path']]
"""
 control=header.encode()+adapted+b' return negative\n';N=module('_original49_refusals',control)
 locks=[e for e in packet['request']['fixed_inputs']if Path(e['path']).name.startswith('.hepta-lock-')]
 negative=N.checks(M,packet,table,files,bundle,G,locks,need,pin,enc);need(len(negative)==49 and len(locks)==10,'all original49 refusal controls and ten exact locks')
 q=packet['request'];cached={p:table[p]for p in q['cache_paths']}
 added=[]
 def refusal(name,role,change,validator):
  wrong=dict(cached);p=role['path'];doc=parse(wrong[p]);change(doc);wrong[p]=enc(doc)
  with G.NoEffects()as guard:
   try:validator(q,wrong)
   except (ValueError,AssertionError,KeyError,TypeError)as e:message=str(e)
   else:raise ValueError('accepted '+name)
  need(not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue(),'new semantic refusal without effects');added.append(dict(name=name,rejected=True,error=message))
 lf=q['latest_attempt']['files'];ch=q['latest_attempt']['query_child']
 controls=[
 ('latest_false_PASS',lf['report'],lambda d:d.__setitem__('status','PASS')),
 ('latest_missing_physical_phase',lf['report'],lambda d:d['phases'].pop(6)),
 ('latest_false_qualification',lf['report'],lambda d:d.__setitem__('full_SOURCE_admission','PASS')),
 ('latest_rounded_integer',lf['start_raw'],lambda d:d['job'].__setitem__('request_fingerprint',8106866740047389000)),
 ('latest_timeout',lf['status_raw'],lambda d:d.__setitem__('timed_out',True)),
 ('latest_partial_stream',lf['streams_raw'],lambda d:d['stdout'].__setitem__('eof',False)),
 ('latest_child_other_error',ch['actual'],lambda d:d['error'].__setitem__('message','other')),
 ('latest_child_OOM',ch['wait4'],lambda d:d['memory_at_collection']['events'].__setitem__('oom',1)),
 ]
 for name,role,change in controls:refusal(name,role,change,M.install_validate_latest_failure)
 p=q['actual_preload']
 for name,role,change in[
 ('preload_false_PASS',p['report'],lambda d:d.__setitem__('status','FAIL')),
 ('preload_missing_member',p['report'],lambda d:d['closed_names'].pop()),
 ('preload_changed_budget',p['report'],lambda d:d['materialization_resource'].__setitem__('cpu_seconds',16)),
 ('preload_altered_raw_input',p['request'],lambda d:d['files'][-1].__setitem__('utf8',d['files'][-1]['utf8']+'\n')),
 ]:refusal(name,role,change,M.install_validate_actual_preload)
 need(len(added)==12,'all twelve new failure and preload refusals')
 return dict(original49=negative,additional12=added,all61_pass=True),control,body_inverse
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'isolated original recovery boundary')
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576 and pin(raw)==RECOVERY_PACKET_PIN,'entire exact recovery packet')
 A=parse(raw);L=parse(whole(A['old_launch']));O=module('_original_source_installer',L['args'][-1].encode());R=O.Reader()
 outputs,M,q,packet,expected,bundle=derive_metadata(R.read,A)
 table={}
 for e in q['fixed_inputs']:table[e['path']]=R.read(e)
 G=module('_original_noeffects',whole(A['original_noeffects']))
 need(pin(whole(A['original_noeffects']))==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'complete original NoEffects boundary')
 calls=[]
 def read(e):calls.append(e);return table[e['path']]
 with G.NoEffects()as guard:files,proof=M.derive_install(read,packet)
 need(not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue(),'complete pure derivation without effects')
 need(files==expected and calls==q['bundle_parts']+q['fixed_inputs']and len(calls)==448 and sum(e['bytes']for e in calls)==82576021,'all27 exact outputs and all448 ordered input reads')
 need(len(proof['whole_inverse_checks'])==21 and len(proof['AST'])==16 and proof['latest_failure']['previous_failure_preserved']is True,'all original inverses and two genuine failed histories')
 refusals,control,control_inverse=run_refusals(M,packet,table,files,bundle,G,whole(A['original_pure_check']))
 outputs['ORIGINAL49_REFUSALS.py']=control;outputs['ORIGINAL49_REFUSAL_BODY_WHOLE_INVERSE.json']=enc(control_inverse);outputs['COMPLETE61_REFUSALS.json']=enc(refusals)
 inventories={p:O.closed_tree(Path(p),names)for p,names in q['closed_directories'].items()}
 R.finish()
 need(all(O.closed_tree(Path(p),names)==inventories[p]for p,names in q['closed_directories'].items()),'all ten closed input directories unchanged')
 parent=O.ordinary(A['parent']);target=O.ordinary(A['output']);staging=O.ordinary(A['output']+'.staging')
 need(parent==Path(q['parent'])and target.parent==staging.parent==parent and target!=staging and not any(os.path.lexists(p)for p in(target,staging)),'fresh recovery-only output paths')
 need(not any(os.path.lexists(O.ordinary(q[k]))for k in('stage','staging','audit','actual_output','proposal_output')),'production installation and SOURCE outputs still absent')
 outputs['EXPECTED_INSTALL_PROOF.json']=enc(proof);outputs['RECOVERY_REQUEST.original.json']=raw
 report=dict(schema='r54.matching-inspection.source-installer-recovery.v3',status='PASS_RECOVERED_ORIGINAL_SOURCE27_INSTALLER_ONLY',complete_source_files=27,fixed_input_count=440,fixed_input_bytes=81631289,pure_ordered_reads=calls,pure_read_count=448,pure_read_bytes=82576021,whole_inverse_count=21,AST_count=16,original_refusals=49,additional_refusals=12,all_original_functions_except_derive_install_unchanged=True,install_main_unchanged=True,ten_closed_directories=inventories,whole_input_readback=R.records,output_rows={n:dict(path=str(target/n),**pin(b))for n,b in sorted(outputs.items())},expected_install_proof=pin(enc(proof)),materialization_resource=q['resource'],SOURCE_resource=q['SOURCE_resource'],outer_resource=q['outer_resource'],original_lost_filesystem_result_verified=False,production_install_executed=False,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 outputs['REPORT.json']=enc(report)
 staging.mkdir(mode=0o700);O.fsync_dir(parent);published=False
 try:
  for n,b in sorted(outputs.items()):O.write(staging,n,b)
  O.closed_tree(staging,outputs)
  for n,b in outputs.items():need((staging/n).read_bytes()==b,'entire recovered output before publication')
  O.publish(staging,target);published=True;O.closed_tree(target,outputs)
  for n,b in outputs.items():need((target/n).read_bytes()==b,'entire recovered output after publication')
  signal.alarm(0);print(json.dumps(dict(status=report['status'],report=dict(path=str(target/'REPORT.json'),**pin(outputs['REPORT.json'])),installer_launch=dict(path=str(target/'SOURCE_INSTALL_EXECUTION_ARGS.json'),**pin(outputs['SOURCE_INSTALL_EXECUTION_ARGS.json'])),output_files=len(outputs),production_install_executed=False,full_SOURCE_admission=None),sort_keys=True),flush=True)
 except BaseException:
  signal.alarm(0);raise
RECOVERY_PACKET_PIN={'bytes': 518954, 'sha256': 'c309dc7e3d2afad15d87fe8bbb89de9eb6e08a2ca54090f57990e181aa5cc76f'}
if __name__=='__main__':main()
