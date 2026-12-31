"""Review actual terminal records and every complete original300 observation."""
import collections,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return json.loads((ROOT/p).read_bytes())
def terminal(folder,job,status_name,exit_code,sizes):
 start=read(folder+'/H_START.raw.json');status=read(folder+'/'+status_name);streams=read(folder+'/H_STREAMS_01.raw.json')
 assert start['job']['id']==status['job_id']==streams['job_id']==job and start['reused']is False
 assert status['exit_code']==exit_code and status['state']==('succeeded'if exit_code==0 else'failed')
 assert status['timed_out']is status['cancelled']is False
 assert status['output_complete']and status['output_durable']and status['terminal_publication_confirmed']
 for name,size in zip(['stdout','stderr'],sizes):
  z=streams[name];assert z['offset']==0 and z['size']==z['next_offset']==size and z['eof']
  assert bytes.fromhex(z['bytes_hex'])==z['text'].encode()
  assert status['log_bytes'][name]==dict(seen=size,stored=size)and status['log_synced'][name]and not status['log_truncated'][name]and status['log_errors'][name]is None
 return dict(job_id=job,exit_code=exit_code,all_complete_durable_streams_verified=True,stdout_bytes=sizes[0],stderr_bytes=sizes[1],timed_out=False)
def main():
 observation=read('actual-entity-observation/MODEL300_CURRENT_ENTITY_CUSTODY.json')
 proof=read('actual-original300/MODEL_ENTITY_RELOCATION_PROOF.json');report=read('actual-original300/REPORT.json')
 assert proof['original_file_count']==300 and proof['original_bytes']==97308752 and proof['entity_relations']==observation['rows']
 rows={r['logical']['path']:r for r in proof['entity_relations']};assert len(rows)==300 and set(rows)==set(report['all_inputs'])
 fields={'st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns'};counts=collections.Counter()
 for i,call in enumerate(proof['calls']):
  assert call['ordinal']==i and call['original_full_reader_called']is True
  p=call['logical']['path'];r=rows[p];counts[p]+=1
  assert call['logical']==r['logical']and call['actual']==r['actual']and call['actual_entity']==r['actual_entity']
  assert set(call['actual_entity'])==fields and all(type(x)is int for x in call['actual_entity'].values())
  assert call['result']=={k:r['logical'][k]for k in ['bytes','sha256']}=={k:r['actual'][k]for k in ['bytes','sha256']}
 assert proof['actual_original_reader_calls']==len(proof['calls'])==717 and dict(counts)==proof['read_count_by_logical_path']and min(counts.values())>=2
 assert len(proof['original_entity_predicate_order'])==276 and len(set(proof['original_entity_predicate_order']))==276 and set(proof['original_entity_predicate_order'])<=set(rows)
 for p,r in rows.items():
  actual=report['all_inputs'][p];assert {k:actual[k]for k in ['bytes','sha256']}=={k:r['logical'][k]for k in ['bytes','sha256']}
  assert actual['physical']=={k:r['actual_entity'][k]for k in actual['physical']}
  assert r['original_expected_entity']=={k:r['observed_source_entity'][k]for k in r['original_expected_entity']}
 for k in ['all276_original_source_entity_predicates_preserved','all300_initial_and_final_original_reads_retained','all_destination_entities_actually_read','all_original_source_entities_verified','no_original_stat_substituted_for_destination','unknown_inputs_rejected']:assert proof[k]is True
 assert proof['original_strict_inplace_gate_executed_on_AI']is False and proof['full_SOURCE_admission']is None
 precheck=terminal('actual-original300','1a2cb515d31-13a23-2c71','H_STATUS_01.raw.json',0,[2262,0])
 precheck.update(original300=300,original276=276,complete_actual_original_reads=717,all_nine_actual_entity_fields_equal_current_observation=True,original_HIA_models_replayed=False,full_SOURCE_admission=None,scope='complete recorded models and observed entity binding; separate from full SOURCE')
 (ROOT/'actual-original300/COMPLETE_ACTUAL_300_ENTITY_REVIEW.json').write_text(json.dumps(precheck,sort_keys=True,indent=2)+'\n')
 source=terminal('actual-source','1a2cb5d257e-13a23-2e1c','H_STATUS_03.raw.json',1,[974,0]);r=read('proposal-source/REPORT.json')
 assert r['error']['message']=='actual complete physical context precedes Query IO qualification'and r['full_SOURCE_admission']is None
 assert r['HIA_interpreter_executed']and r['model_replayed']and r['full_original_semantic_core_reexecuted']and r['pending_historical_semantic_groups']==[]
 receipt=read('actual-source/receipts/r56-current110-source147-ci-v1/RECEIPT.json')
 assert receipt['exit_code']==1 and receipt['timeout_seconds']==180 and receipt['memory_max_bytes']==2147483648 and not receipt['supervisor_timeout']
 core=read('proposal-source/COMPLETE_ORIGINAL_SEMANTIC_CORE.json');query=read('proposal-source/AI_QUERY_IO.json');binding=read('proposal-source/COMPLETED_ORIGINAL_MODEL_BINDING.json')
 assert core['status']=='PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS'and core['all_original_populations_retained']and core['all_original_population_results_compared']
 assert query['status']=='PASS_COMPLETE_CURRENT_QUERY_SSA_IO_AND_ORIGINAL_POPULATIONS_ONLY'and query['actual_original_main_exit_code']==0 and query['full_SOURCE_admission']is None
 assert binding['status']=='PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110'and not binding['original_models_replayed']
 completed_child_files=[]
 for group in ['CORE','QUERY']:
  parent=read('proposal-source/'+group+'_GROUP_RECEIPT.json')
  assert parent['same_original_cgroup']and parent['original180_seconds_total']and parent['memory_max_bytes']==2147483648
  for kind in ['actual','result']:
   row=parent[kind];relative=row['path'].split('/r56-current110-source147-proposal-v5/',1)[1];raw=(ROOT/'proposal-source'/relative).read_bytes()
   assert pin(raw)=={k:row[k]for k in ['bytes','sha256']}
   if kind=='actual':assert json.loads(raw)['exit_code']==0
   completed_child_files.append(dict(group=group,kind=kind,row=row,whole_file_verified=True))
 relation_row=binding['complete_original_result_relocation_relation'];relation_raw=(ROOT/'proposal-source/ORIGINAL_MODEL_POSTCHECK_COMPLETE_ENTITY_RELATION.json').read_bytes()
 assert pin(relation_raw)=={k:relation_row[k]for k in ['bytes','sha256']}
 relation=json.loads(relation_raw)
 for k in ['all300_content_identities_equal','all_original_report_fields_compared','all_other_complete_values_equal','destination_metadata_is_actual','original_source_entities_verified_separately','unknown_or_extra_fields_rejected']:assert relation[k]is True
 assert relation['full_SOURCE_admission']is None and relation['original_strict_inplace_gate_executed_on_AI']is False
 memories=[]
 for name,row in r['memory_lifetime_observations'].items():
  p=ROOT/'proposal-source/memory-lifetime'/(name+'.json');raw=p.read_bytes();assert pin(raw)=={k:row[k]for k in ['bytes','sha256']}
  m=json.loads(raw);assert m['resource']==dict(memory_max_bytes=2147483648,timeout_seconds=180)and m['cgroup']['peak_bytes']<=2147483648
  assert m['cgroup']['events']['oom']==m['cgroup']['events']['oom_kill']==0
  memories.append(dict(phase=name,current_bytes=m['cgroup']['current_bytes'],peak_bytes=m['cgroup']['peak_bytes'],max_events=m['cgroup']['events']['max'],oom=0,oom_kill=0))
 source.update(status='PRESERVED_ACTUAL_FAILED_SOURCE_AFTER_COMPLETED_CORE_AND_QUERY',full_SOURCE_admission=None,original32_admission=None,first_error=r['error']['message'],complete_five_semantic_populations=True,actual_original_Query_IO=True,current300_entity_binding_passed=True,completed_child_actual_and_results=completed_child_files,actual_complete_original_model_report_relation=relation_row,memory_observations=memories,all_original_resource_limits_retained=True)
 (ROOT/'actual-source/COMPLETE_FAILED_SOURCE_TERMINAL_REVIEW.json').write_text(json.dumps(source,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(source=source,original300=precheck),sort_keys=True))
if __name__=='__main__':main()
