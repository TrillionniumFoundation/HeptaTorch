"""Validate complete actual observation transport, population, entities and inverse."""
import base64,copy,hashlib,json,pathlib,stat,zlib
ROOT=pathlib.Path(__file__).resolve().parent
A=ROOT/'actual-entity-observation'
V4=pathlib.Path('/workspace/heptatorch-source147-profile-repair-v4')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 status=json.loads((A/'H_STATUS_01.raw.json').read_bytes());streams=json.loads((A/'H_STREAMS_01.raw.json').read_bytes());start=json.loads((A/'H_START.raw.json').read_bytes());launch=json.loads((A/'LAUNCH.json').read_bytes())
 assert status['job_id']==streams['job_id']==start['job']['id']=='1a2cb49dc4b-13a23-2b8a'
 assert status['state']=='succeeded'and status['exit_code']==0 and status['timed_out']is status['cancelled']is False
 for k in ['output_complete','output_durable','terminal_publication_confirmed']:assert status[k]is True
 for name,n in [('stdout',1646),('stderr',0)]:
  s=streams[name];assert s['offset']==0 and s['next_offset']==s['size']==n and s['eof']is True and bytes.fromhex(s['bytes_hex'])==s['text'].encode()
  assert status['log_bytes'][name]==dict(seen=n,stored=n)and status['log_synced'][name]is True and status['log_truncated'][name]is False and status['log_errors'][name]is None
 printed=json.loads(streams['stdout']['text']);assert printed['observed_historical_copy_event']is False and printed['full_SOURCE_admission']is None
 source=(ROOT/'REOBSERVE_ALL1046_MODEL300_ENTITIES.py').read_bytes();installed=json.loads((A/'H_READ_CONTROLLER.raw.json').read_bytes())['files'][0]
 assert installed['text'].encode()==source and pin(source)==dict(bytes=installed['size'],sha256=installed['sha256'])
 assert launch['args']==['-I','-S','-B',installed['path'],pin(source)['sha256']]and start['job']['args']==launch['args']and launch['timeout_seconds']==120 and launch['memory_max_bytes']==268435456
 values={}
 for kind in ['compressed','custody','whole_inverse','configuration']:
  info=json.loads((A/('H_BEFORE_'+kind+'.raw.json')).read_bytes());assert info==json.loads((A/('H_AFTER_'+kind+'.raw.json')).read_bytes())
  assert printed[kind]==dict(path=info['path'],bytes=info['size'],sha256=info['sha256'])
  offset=0;chunks=[]
  for p in sorted(A.glob('H_PAGE_'+kind+'_*.raw.json')):
   j=json.loads(p.read_bytes());b=base64.b64decode(j['data_base64'],validate=True)
   assert j['path']==info['path']and j['version']==info['version']and j['size']==info['size']and j['offset']==offset and j['chunk_sha256']==pin(b)['sha256']
   offset+=len(b);assert j['next_offset']==offset and j['eof']==(offset==info['size']);chunks.append(b)
  b=b''.join(chunks);assert pin(b)==dict(bytes=info['size'],sha256=info['sha256']);values[kind]=b
 z=zlib.decompressobj();rb=z.decompress(values['compressed'],printed['report']['bytes']+1)
 assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(rb)=={k:printed['report'][k]for k in ['bytes','sha256']}
 R=json.loads(rb);P=json.loads(values['whole_inverse']);C=json.loads(values['custody']);Q=json.loads(values['configuration'])
 assert R['status']==printed['status']=='PASS_ALL1046_CURRENT_FULL_READS_AND300_DESTINATION_OBSERVATIONS_ONLY'
 assert R['observation_kind']==P['observation_kind']=='CURRENT_ENTITY_FULL_READ_REBINDING'
 assert R['configuration']==P['new_configuration']==printed['configuration']and R['custody']==P['new_copy_custody']==Q['copy_custody']==printed['custody']and R['whole_inverse']==printed['whole_inverse']
 for k in ['observed_historical_copy_event','old_files_modified','source_model_or_compiler_executed']:assert R[k]is False
 assert R['historical_entity_change_cause']is P['historical_entity_change_cause']is None and P['observed_historical_copy_event']is False
 assert R['full_SOURCE_admission']is P['full_SOURCE_admission']is Q['full_SOURCE_admission']is C['full_SOURCE_admission']is None
 oldraw=P['old_copy_custody']['whole_utf8'].encode();assert oldraw==(V4/'actual-entity-diagnosis/ORIGINAL_COPY_CUSTODY.json').read_bytes()
 assert pin(oldraw)=={k:P['old_copy_custody'][k]for k in ['bytes','sha256']};O=json.loads(oldraw)
 oldqraw=P['old_configuration']['whole_utf8'].encode();assert pin(oldqraw)==dict(bytes=1605,sha256='bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1');oldq=json.loads(oldqraw)
 edits=P['metadata_changes'];assert len(edits)==1 and edits==R['changed_destination_entities']
 inverse=copy.deepcopy(C)
 for e in reversed(edits):
  assert e['json_path'][0]=='rows'and e['json_path'][2]=='actual_entity';i=e['json_path'][1]
  assert C['rows'][i]['logical']['path']==e['logical']and C['rows'][i]['source_route']=='existing_logical_alias'
  assert C['rows'][i]['actual_entity']==e['after']and O['rows'][i]['actual_entity']==e['before'];inverse['rows'][i]['actual_entity']=e['before']
 assert enc(inverse)==oldraw and P['whole_inverse_restored_original']is True
 iq=copy.deepcopy(Q);iq['copy_custody']=oldq['copy_custody'];assert iq==oldq and set(Q)==set(oldq)and P['configuration_changed_fields']==['copy_custody']and P['configuration_whole_inverse_restored_original']is True
 assert P['read_aliases_unchanged']==Q['aliases']==oldq['aliases']and P['source_custody_unchanged']==Q['origin_custody']==oldq['origin_custody']
 assert R['contract_existing_alias_route']=='existing_logical_alias'and R['old_custody_preserved']is True
 prior=json.loads((V4/'actual-entity-diagnosis/REPORT.json').read_bytes());prior_by={r['logical']['path']:r for r in prior['all1046_initial_reads']}
 first,final=R['initial_all1046_reads'],R['final_all1046_reads'];assert len(first)==len(final)==len(prior_by)==1046
 fields=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns','st_mode','st_nlink','st_uid','st_gid');assert R['nine_actual_entity_fields']==list(fields)
 by={r['logical']['path']:r for r in first};assert len(by)==1046 and len({r['actual']['path']for r in first})==1046
 for a,b in zip(first,final):
  p=a['logical']['path'];old=prior_by[p];e=a['actual_entity']
  assert a['logical']==old['logical']and a['actual']==old['actual']and e==old['observed_actual_entity']
  assert b==dict(logical=p,actual=a['actual']['path'],actual_entity=e,result=a['result'],whole_original_stable_read=True)
  assert a['whole_original_stable_read']is True and a['result']=={k:a['logical'][k]for k in ['bytes','sha256']}=={k:a['actual'][k]for k in ['bytes','sha256']}
  assert set(e)==set(fields)and all(type(e[k])is int and e[k]>=0 for k in fields)and stat.S_ISREG(e['st_mode'])and e['st_nlink']==1 and e['st_ino']>0 and e['st_size']==a['result']['bytes']
 assert sum(r['result']['bytes']for r in first)==R['complete_bytes_per_read']==249582537 and R['total_input_bytes_read']==499165074
 assert len(C['rows'])==R['original300_count']==300 and sum(r['logical']['bytes']for r in C['rows'])==R['original300_bytes']==97308752
 assert len({(r['actual_entity']['st_dev'],r['actual_entity']['st_ino'])for r in C['rows']})==300
 for r in C['rows']:
  a=by[r['logical']['path']];assert r['logical']==a['logical']and r['actual']==a['actual']and r['actual_entity']==a['actual_entity']
 assert R['unchanged_destination_entities']==299 and R['original276_predicates_preserved']is P['original276_predicates_unchanged']is True
 assert R['actual_complete_hierarchy_matches_aliases']is True and R['complete_directory_count']==169 and len(R['original_closed_scopes'])==10
 for s in R['original_closed_scopes']:assert s['expected_relative_files']==s['actual_relative_files']and len(s['expected_relative_files'])==s['expected_count']
 assert 0<R['cpu_ns']<30_000_000_000 and 0<R['elapsed_ns']<90_000_000_000 and 0<R['maxrss_kib']<262144
 for name,b in [('REPORT.json',rb),('REPORT.json.zlib',values['compressed']),('MODEL300_CURRENT_ENTITY_CUSTODY.json',values['custody']),('MODEL_ENTITY_BINDING.json',values['configuration']),('COMPLETE_ENTITY_REBINDING_INVERSE.json',values['whole_inverse'])]:
  p=A/name
  if p.exists():assert p.read_bytes()==b
  else:p.write_bytes(b)
 (A/'REPORT.json.zlib.envelope.json').write_bytes(enc(dict(schema='heptatorch.exact-binary-envelope.v1',original=pin(values['compressed']),decoded=pin(rb),encoding='base64',base64=base64.b64encode(values['compressed']).decode())))
 review=dict(schema='heptatorch.complete-actual-current-entity-observation-review.v1',status='PASS_COMPLETE_CURRENT_ENTITY_OBSERVATION_AND_ENTIRE_INVERSE',job_id=status['job_id'],whole_report=pin(rb),complete1046_initial_and_final_reads=True,total_input_bytes_read=499165074,original300_bytes=97308752,original276_predicates_preserved=True,unchanged_entities=299,changed_entities=edits,whole_original_custody_restored_by_inverse=True,only_configuration_field_changed='copy_custody',nine_actual_fields_preserved=True,observed_historical_copy_event=False,historical_entity_change_cause=None,full_SOURCE_admission=None,source_executed=False)
 (A/'COMPLETE_ENTITY_OBSERVATION_REVIEW.json').write_bytes(enc(review));print(json.dumps(dict(status=review['status'],report=pin(rb),cpu_ns=R['cpu_ns'],elapsed_ns=R['elapsed_ns'],maxrss_kib=R['maxrss_kib'],files=1046,predicates=276,changed_entities=1),sort_keys=True))
if __name__=='__main__':main()
