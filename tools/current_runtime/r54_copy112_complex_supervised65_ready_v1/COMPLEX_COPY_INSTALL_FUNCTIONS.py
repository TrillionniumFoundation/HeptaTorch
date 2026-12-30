def decode_payload(q):
 need(set(q)=={'schema','root','package','resources'},'closed copy112 original65 installation request')
 need(q['schema']=='r54.copy112-complex-logical-not.supervised65-create-only-installation.v1'and q['root']==OUTPUT_ROOT,'fixed independent copy112 original65 controls root')
 need(q['resources']==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19),'original installation resources')
 envelope=q['package'];need(set(envelope)=={'compressed','decoded','data_base64'},'closed complete payload')
 compressed=base64.b64decode(envelope['data_base64'],validate=True)
 need(base64.b64encode(compressed).decode()==envelope['data_base64']and pin(compressed)==envelope['compressed']and len(compressed)<=1048576,'full bounded canonical compressed payload')
 z=zlib.decompressobj();raw=z.decompress(compressed,16<<20);need(not z.unconsumed_tail,'original16MiB decoded bound');raw+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==envelope['decoded'],'one complete zlib stream and exact EOF')
 need(raw.decode().encode()==raw,'full UTF8 payload');data=json.loads(raw);need(enc(data)==raw,'canonical complete JSON without duplicate keys')
 need(set(data)=={'schema','files'}and data['schema']=='r54.copy112-complex-logical-not.supervised65-exact-controls.v1'and set(data['files'])==set(EXACT_FILES)and len(data['files'])==27,'all27 closed control and actual-evidence files')
 files={}
 for name,entry in data['files'].items():
  n=pathlib.PurePosixPath(name);need(str(n)==name and not n.is_absolute()and '..'not in n.parts and '\\'not in name,'canonical relative member')
  need(set(entry)=={'bytes','sha256','whole_utf8'},'complete control record');b=entry['whole_utf8'].encode()
  need(pin(b)=={k:entry[k]for k in('bytes','sha256')}=={k:EXACT_FILES[name][k]for k in('bytes','sha256')},'whole exact control '+name)
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==EXACT_FILES[name]['git_blob'],'complete Git blob '+name);files[name]=b
 return files

def check_control_relations(files):
 request=json.loads(files['REQUEST.ready.json']);launch=json.loads(files['LAUNCH.ready.json'])
 need(request['ready']is True and request['schema']=='r54.copy112-complex-logical-not.complete110.supervised-original65-request.v1'and request['resource']==dict(timeout_seconds=600,memory_max_bytes=4<<30),'whole original65 ready and resources')
 need(request['output']==str(Path(OUTPUT_ROOT).with_name(Path(OUTPUT_ROOT).name.replace('-controls-','-actual-',1)))and request['qualification']is None and request['full_SOURCE_admission']is None,'fresh separate65 output without qualification')
 need(launch['args']==['-I','-S','-B',OUTPUT_ROOT+'/SUPERVISED_ORIGINAL65.py']and launch['stdin'].encode()==files['REQUEST.ready.json']and launch['timeout_seconds']==600 and launch['memory_max_bytes']==4<<30 and launch['nice']==0 and launch['env']=={}and launch['host']=='ai395'and launch['executable']=='/usr/bin/python3','whole original65 launch')
 need(launch['idempotency_key']=='r54-copy112-complex-logical-not-supervised-original65-v1'and launch['cwd']=='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1','one fresh cold identity and original working directory')
 need('cpu_quota_percent'not in launch and 'cpu_quota'not in launch,'original no-quota declaration')
 original=files['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'];current=files['SUPERVISED_ORIGINAL65.py'];inv=json.loads(files['COMPLETE_CONTROLLER_INVERSE.json'])
 need(pin(original)==dict(bytes=19396,sha256='fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b')and inv['before']==pin(original)and inv['after']==pin(current)and len(inv['edits'])==71,'all71 complete original controller edits')
 value=original
 for e in inv['edits']:
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(pin(value)==e['input']and value.count(a)==1 and value[at:at+len(a)]==a,'whole original controller edit');value=value[:at]+b+value[at+len(a):];need(pin(value)==e['output'],'complete controller intermediate')
 need(value==current,'entire derived controller')
 for e in reversed(inv['edits']):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(value[at:at+len(b)]==b,'exact reverse controller range');value=value[:at]+a+value[at+len(b):]
 need(value==original,'whole original19396 restored')
 need(len(inv['preserved_blocks'])==3,'all3 original computational blocks')
 for block in inv['preserved_blocks']:
  b=block['whole_utf8'].encode();need(original.count(b)==current.count(b)==1 and pin(b)==block['identity'],'complete original block unchanged')
 for inv_name,before_name,after_name in [('SOURCE_BINDING_WHOLE_INVERSE.json','PARENT_SOURCE_BINDING.py','COMPLEX_COPY_SOURCE_BINDING.py'),('SUPERVISED65_COMPLEX_COPY_WHOLE_INVERSE.json','PARENT_SUPERVISED_ORIGINAL65.py','SUPERVISED_ORIGINAL65.py')]:
  a,b=inverse_whole(json.loads(files[inv_name]));need(a==files[before_name]and b==files[after_name],'both entire installed inverse endpoints')
 need(files['COMPLEX_COPY_SOURCE_BINDING.py'].startswith(files['PARENT_SOURCE_BINDING.py'])and pin(files['PARENT_SOURCE_BINDING.py'])==dict(bytes=51618,sha256='f82aafc0abb95ac74bb38fb216d5cc9d573654650d8cd7e0c2d9818a79b165b1'),'complete original four-parent verifier byte prefix retained')
 need(pin(files['TOOL_AUTHORITY.py'])==dict(bytes=33024,sha256='fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422'),'entire current linker and startup authority unchanged')
 parent_inv=json.loads(files['PARENT_COMPLETE_CONTROLLER_INVERSE.json'])
 need(parent_inv['before']==pin(original)and parent_inv['after']==pin(files['PARENT_SUPERVISED_ORIGINAL65.py'])and len(parent_inv['edits'])==61 and parent_inv['edits']==inv['edits'][:61],'entire original61 controller edit records retained')
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');syntax[name]=pin(b)
 scope={'__name__':'_complete_copy112_source_binding','__file__':OUTPUT_ROOT+'/COMPLEX_COPY_SOURCE_BINDING.py'}
 exec(compile(files['COMPLEX_COPY_SOURCE_BINDING.py'],scope['__file__'],'exec',dont_inherit=True,optimize=0),scope)
 need(type(scope['COMPLEX_COPY_FROZEN'])is dict and {k:request[k]for k in scope['COMPLEX_COPY_FROZEN']}==scope['COMPLEX_COPY_FROZEN'],'entire current source and genuine execution fixed request')
 for key,name in [('source_binding','COMPLEX_COPY_SOURCE_BINDING.py'),('tool_authority_module','TOOL_AUTHORITY.py'),('materializer','MATERIALIZE_COMPLEX_COPY_SOURCE110.py'),('materializer_packet','COMPLEX_COPY_MATERIALIZER_PACKET.json'),('composition_inverse','COMPOSITION_WHOLE_INVERSE.json'),('controller_adaptation','COMPLETE_CONTROLLER_INVERSE.json'),('original_controller','ORIGINAL_PAGE_CURSOR_SUPERVISED65.py')]:
  need(request[key]==dict(path=OUTPUT_ROOT+'/'+name,**pin(files[name])),'exact physical installed binding '+key)
 return request,syntax,scope

def payload(q):
 files=decode_payload(q);request,syntax,source_scope=check_control_relations(files)
 def take(row):
  prefix=OUTPUT_ROOT+'/'
  if row['path'].startswith(prefix):
   name=row['path'][len(prefix):];need(name in files and pin(files[name])=={k:row[k]for k in('bytes','sha256')},'exact pending installed row');return files[name]
  return read(row['path'],row)
 scope={'__name__':'_complete_actual_tool_authority','__file__':OUTPUT_ROOT+'/TOOL_AUTHORITY.py'}
 exec(compile(files['TOOL_AUTHORITY.py'],scope['__file__'],'exec',dont_inherit=True,optimize=0),scope)
 authority=scope['verify'](take,request['tool_authority']);need(request['linker']==authority['candidate'],'real candidate linker path and identity')
 need(all(k not in request for k in('previous_page_stack','prior_build','prior_native')),'new source cannot inherit old object/native equality')
 need({k:request[k]for k in scope['FRESH_STARTUP_FROZEN']}==scope['FRESH_STARTUP_FROZEN'],'whole fixed actual header-source model inputs')
 for k in scope['FRESH_STARTUP_FROZEN']:take(request[k])
 index_raw=take(request['source_index']);need(index_raw==files['SOURCE_INDEX.actual.json'],'whole real current index equals bound actual copy')
 index=json.loads(index_raw);origin=json.loads(take(request['origin_index']));mapping=json.loads(take(request['member_path_map']))
 prior=json.loads(take(source_scope['COPY112_FROZEN']['source_index']));need(len(index)==len(origin)==len(prior)==16,'all original complete index fields')
 need(index['limits']==origin['limits']==prior['limits']==request['limits']and len(request['limits'])==14,'complete original limit set')
 need({k:index[k]for k in request['expected_source_counts']}==request['expected_source_counts']==dict(functions=4470,blocks=44425,instructions=211740,external_calls=26562,unit_count=64),'complete current population')
 complete=[];flat_files={}
 for g,d,count in [('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)]:
  need(len(index[g])==count and index[g]==origin[g]and set(index[g])==set(prior[g]),'complete current and prior110 member lists')
  for name,e in sorted(index[g].items()):
   b=take(e);old=take(prior[g][name]);complete.append(dict(group=g,name=name,before=prior[g][name],after=e,whole_equal=b==old));flat_files[d+'/'+name]=pin(b)
 D={'__name__':'_exact_copy112_derivation_for_metadata','__file__':request['materializer']['path']};exec(compile(files['MATERIALIZE_COMPLEX_COPY_SOURCE110.py'],D['__file__'],'exec',dont_inherit=True,optimize=0),D)
 expected_changes=sorted(('source82',n.removeprefix('source82/'))for n in D['FROZEN']['changed_members'])
 need([(r['group'],r['name'])for r in complete if not r['whole_equal']]==expected_changes and len(expected_changes)==3,'exactly three changed source members;107 whole-byte equal')
 flat=json.loads(files['COMPOSITION_INDEX.json']);need(flat['files']==flat_files and flat['source_relation']==request['complete_source_custody']and flat['limits']==request['limits']and len(flat_files)==110,'all110 genuine flat composition members')
 need(pin(files['COMPLEX_COPY_MATERIALIZER_PACKET.json'])==D['PACKET_PIN'],'full original materializer packet')
 need(take(request['composition_index'])==files['COMPOSITION_INDEX.json'],'entire actual source composition equals installed review copy')
 old_flat=take(source_scope['COPY112_FROZEN']['composition_index']);need(json.loads(files['COMPOSITION_WHOLE_INVERSE.json'])==D['metadata_inverse'](old_flat,files['COMPOSITION_INDEX.json']),'whole110 flat data inverse')
 actual_raw=take(request['source_preparation_report']);handoff_raw=take(request['source_preparation_handoff'])
 need(actual_raw==files['SOURCE_REPORT.actual.json']and handoff_raw==files['SOURCE_HANDOFF.actual.json'],'whole genuine source report and handoff match bound copies')
 actual=json.loads(actual_raw);handoff=json.loads(handoff_raw);proof=json.loads(files['FROZEN_SOURCE_PREPARATION_PROOF.json'])
 actual_rows={n:dict(path=D['FROZEN']['output']+'/'+n,**e)for n,e in sorted(D['EXPECTED_OUTPUTS'].items())}
 source_scope['verify_actual_complex_copy_preparation'](actual,proof,actual_rows)
 need(actual['schema']=='r54.copy112-complex-logical-not.complete110-materialization-proof.v1'and actual['status']=='PASS_COMPLETE110_SOURCE_PREPARATION_ONLY'and actual['source_members']==110 and actual['changed_members']==3 and actual['unchanged_members']==107,'exact genuine copy112 preparation scope')
 need(actual['source_index']==request['source_index']and actual['origin_index']==request['origin_index']and actual['member_path_map']==request['member_path_map']and actual['derivation']==request['complete_source_custody'],'whole actual current endpoints')
 need(set(actual['output_rows'])==set(D['EXPECTED_OUTPUTS'])and len(actual['output_rows'])==121,'complete actual source output population')
 for name,e in actual['output_rows'].items():need(pin(take(e))==D['EXPECTED_OUTPUTS'][name],'all121 original output byte identities')
 need(handoff==dict(schema='r54.copy112-complex-logical-not.complete110-materialization-handoff.v1',status=actual['status'],report=request['source_preparation_report'],source_index=request['source_index'],continuation=actual['unbound_continuation'],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None),'entire actual handoff')
 execution=source_scope['verify_complex_copy_execution'](take,request,actual,files['MATERIALIZE_COMPLEX_COPY_SOURCE110.py'],files['COMPLEX_COPY_MATERIALIZER_PACKET.json'])
 need(execution['job_id']==request['actual_source_job'],'genuine actual source job identity')
 source=index['source82'];original_builder=take(source['tools/current_runtime/build.py']);original_inspector=take(source['tools/stack_budget/inspect_stack.py'])
 derived,builder_relation=scope['builder_relation'](take,request,original_builder,original_inspector)
 need(derived==take(request['derived_builder']),'physical executed builder same complete bytes at original authority-fixed path')
 source_fact=dict(schema='r54.copy112-complex-logical-not.installation-source-identity.v1',current_index=request['source_index'],prior_index=source_scope['COPY112_FROZEN']['source_index'],complete110_relations=complete,all121_actual_preparation_outputs_read=True,all345_original_actual_input_records_validated=True,genuine_materialization_execution=execution,changed_source_files=3,unchanged_source_and_client_files=107,all28_client_files_equal=True,complete_five_source_derivation_deferred_to_original65=True,native_execution=False,qualification=None)
 return files,syntax,authority,builder_relation,source_fact
