def verify_current_entity_observation(bind,spec,observed_inputs):
 e=spec['current_entity_observation'];need(e==CURRENT_ENTITY_OBSERVATION,'exact completed current entity observation')
 raw={k:bind(v)for k,v in e['documents'].items()}
 R=parse(raw['report']);C=parse(raw['custody']);Q=parse(raw['configuration']);P=parse(raw['inverse']);prior=parse(raw['diagnosis'])
 need(R['status']=='PASS_ALL1046_CURRENT_FULL_READS_AND300_DESTINATION_OBSERVATIONS_ONLY'and R['observation_kind']=='CURRENT_ENTITY_FULL_READ_REBINDING','actual current observation qualification')
 need(R['configuration']==e['documents']['configuration']and R['custody']==Q['copy_custody']==e['documents']['custody']and R['whole_inverse']==e['documents']['inverse'],'complete actual observation graph')
 need(R['observed_historical_copy_event']is False and R['historical_entity_change_cause']is None and R['old_files_modified']is False and R['full_SOURCE_admission']is None and R['source_model_or_compiler_executed']is False,'no invented copy event or inherited SOURCE result')
 need(R['complete_file_count']==1046 and R['original300_count']==300 and R['original300_bytes']==97308752 and R['original276_predicates_preserved']is True and R['total_input_bytes_read']==499165074,'original complete populations')
 old=P['old_copy_custody']['whole_utf8'].encode();need(pin(old)==dict(bytes=475369,sha256='6cb36c0b6783d4a54b638794e1b4c4dd54b820d1f32e24465a72f8529802017b')and old==prior['old_copy_custody']['whole_utf8'].encode(),'complete previous custody')
 before=parse(old);changes=P['metadata_changes'];need(changes==R['changed_destination_entities']and len(changes)==1,'exact one actual destination entity correction')
 restored=copy.deepcopy(C)
 for change in reversed(changes):
  need(change['json_path'][0]=='rows'and change['json_path'][2]=='actual_entity','only full actual entity field')
  i=change['json_path'][1];need(restored['rows'][i]['actual_entity']==change['after']and before['rows'][i]['actual_entity']==change['before']and restored['rows'][i]['logical']['path']==change['logical']and restored['rows'][i]['source_route']=='existing_logical_alias','same original existing alias route')
  restored['rows'][i]['actual_entity']=change['before']
 need(enc(restored)==old and P['whole_inverse_restored_original']is True,'whole original custody inverse')
 oldq=P['old_configuration']['whole_utf8'].encode();need(pin(oldq)==dict(bytes=1605,sha256='bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1'),'complete original configuration')
 oldconfig=parse(oldq);restoredq=copy.deepcopy(Q);restoredq['copy_custody']=oldconfig['copy_custody'];need(restoredq==oldconfig and P['configuration_changed_fields']==['copy_custody'],'only current destination custody declaration changes')
 need(Q==CURRENT_ENTITY_CONFIGURATION and len(C['rows'])==300,'whole fixed current configuration and all300')
 expected={r['logical']['path']:r for r in R['initial_all1046_reads']};need(len(expected)==1046 and len(R['final_all1046_reads'])==1046,'all1046 complete initial and final observations')
 keys=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
 for r in R['initial_all1046_reads']:
  need(r['whole_original_stable_read']is True and pin(bind(r['actual']))==r['result']==ident(r['logical']),'full current actual input bound by original reader')
  need(observed_inputs[r['actual']['path']]['stat']==[r['actual_entity'][k]for k in keys],'nine actual destination fields equal fresh observation')
 for r in R['final_all1046_reads']:
  first=expected[r['logical']];need(r['actual']==first['actual']['path']and r['actual_entity']==first['actual_entity']and r['result']==first['result']and r['whole_original_stable_read']is True,'complete observation final read agrees')
  need(pin(bind(first['actual']))==r['result']and observed_inputs[r['actual']]['stat']==[r['actual_entity'][k]for k in keys],'second entire original reader and nine-field identity')
 for r in C['rows']:
  actual=expected[r['logical']['path']];need(r['logical']==actual['logical']and r['actual']==actual['actual']and r['actual_entity']==actual['actual_entity'],'each of original300 binds current full observation')
 need(len({(r['actual_entity']['st_dev'],r['actual_entity']['st_ino'])for r in C['rows']})==300,'all300 unique destination entities')
 z=zlib.decompressobj();b=z.decompress(raw['compressed'],e['documents']['report']['bytes']+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and b==raw['report'],'whole exact compressed observation inverse')
