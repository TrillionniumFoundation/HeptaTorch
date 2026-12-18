import base64,gzip,hashlib,json,os,re,stat,sys
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
os.umask(0o022)
C=json.loads(sys.stdin.read());R=Path(__file__).parent
B=Path('/data/heptatorch-native-gap-r6-double3353-cold-r147-v1')
N=Path('/data/heptatorch-native-gap-r6-double3353-native16-r147-v1')
F=Path('/data/heptatorch-native-gap-r6-double16-fixed-reference-r146-v1')
D=Path('/data/heptatorch-native-gap-r6-double3353-comparison-driver-r147-v1')
V=Path('/data/heptatorch-native-gap-r6-double3353-value-comparison-r147-v1')
audit=dict(process_attempts=0,network_attempts=0)
def no_process_or_network(event,args):
 if event.startswith('subprocess.') or event in ('os.system','os.exec','os.posix_spawn'):
  audit['process_attempts']+=1;raise RuntimeError('data-only complete evidence join')
 if event.startswith('socket.connect'):
  audit['network_attempts']+=1;raise RuntimeError('data-only complete evidence join')
sys.addaudithook(no_process_or_network)
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'ordinary complete file '+str(path))
 raw=path.read_bytes();after=path.lstat()
 need(all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete file '+str(path))
 return raw
bound={}
def get(path):
 raw=read(path);wanted=pin(raw);name=str(path)
 need(name not in bound or bound[name]==wanted,'same complete input bytes')
 bound[name]=wanted
 if name in C['expected']:need(wanted==C['expected'][name],'complete independently read input pin '+name)
 return raw
def obj(path):return json.loads(get(path))
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
 with path.open('xb') as f:f.write(raw)
 return pin(raw)
def project(row):return dict(bytes=row['bytes'],sha256=row['sha256'])
def terminal(t,logs):
 need(t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0,'complete successful original process')
 need(not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete original cleanup')
 for channel in ('stdout','stderr'):
  need(pin(get(logs/('runner.'+channel)))==dict(bytes=t[channel+'_bytes'],sha256=t[channel+'_sha256']),'entire original stream')
def census(root,wanted):
 found=set()
 for p in root.rglob('*'):
  need(not p.is_symlink(),'no substituted source symlink')
  if p.is_file():found.add(p.relative_to(root).as_posix())
 need(found==set(wanted),'complete source population '+str(root))
 for name,w in wanted.items():need(pin(get(root/name))==w,'entire source member '+name)
get(Path(__file__));get(R/'config.json')
for label in ('custody_recovery','readback'):
 row=C[label];raw=row['text'].encode();need(pin(raw)==row['pin'],'whole frozen '+label)
 if 'blob' in row:need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob'],'complete original recovery Git object')
 with (R/(label+'.json')).open('xb') as f:f.write(raw)
recovery=obj(R/'custody_recovery.json');readback=obj(R/'readback.json')
need(recovery['status']=='PASS_ALL214_AND_COMPLETE_ACTUAL_CUSTODY_COMPARISONS' and recovery['all_archive_files_verified']==214 and recovery['original_before_after_all_bytes_identical'] and recovery['original_before_after_all_entries_identical'],'complete original custody reconstruction')
need(readback['status']=='PASS_COMPLETE_NATIVE_BYTES_GZIP_CRC_AND_SHA256' and readback['original_row_count']==16,'independent complete raw native readback')
source=get(B/'composed/aggregate.hepta')
need(pin(source)==C['source_pin'] and len(re.findall(rb'^fn ',source,re.M))==3353,'exact entire 3353 source')
admission=obj(B/'composed/source-admission.json')
need(admission['status']=='PASS_COMPLETE_SOURCE_INVERSE' and admission['functions']==3353 and admission['source']==C['source_pin'] and admission['changed']==['ranknf64double_inner','ranknf64double_inner_node'] and admission['added']==[] and admission['untouched_functions']==3351,'complete source admission')
for k in ('complete_parent_inverse','all3351_other_function_bodies_unchanged','all3353_function_SSA_checked','whole_call_arities_and_DAG_checked','all_inputs_unchanged','all_other_dtype_geometry_Saved_lifetime_incoming_census_conditions_preserved','original_dtype4_admission_preserved','dtype0_now_admitted','no_F64_compute_then_final_cast_added','no_expected_tensor_words_embedded'):
 need(admission[k] is True,'original full source predicate '+k)
need(admission['actual_source_highest_SSA_slot']<=admission['original_native_highest_SSA_slot_limit']==2047,'original SSA bound')
census(B/'source',C['source_package_index'])
need(pin(get(B/'source/source-index.json'))==admission['source_index'],'same complete source index')
changes=obj(B/'source/whole-changes.json');recovered=source.decode()
need(list(changes)==admission['changed'],'exact two whole changed bodies')
for name in reversed(list(changes)):
 row=changes[name];before,after=row['original'],row['replacement'];edit=row['edit']
 need(pin(before.encode())==row['original_identity'] and pin(after.encode())==row['replacement_identity'],'original whole function identity')
 need(before.count(edit['before'])==edit['count']==1 and before.replace(edit['before'],edit['after'],1)==after and after.replace(edit['after'],edit['before'],1)==before,'only original dtype predicate edited')
 need(recovered.count(after)==1,'unique full inverse body');recovered=recovered.replace(after,before,1)
parent=Path('/data/heptatorch-root-combined-f32-owner3353-remote-r146-v1/cold/composed/aggregate.hepta')
need(recovered.encode()==get(parent) and pin(recovered.encode())==admission['parent'],'whole unchanged parent inverse')
math_raw=get(B/'source/unchanged-math-path.json');math=json.loads(math_raw)
need(pin(math_raw)==admission['selected21_typed_math_allocator_layout_bodies_unchanged'] and len(math)==21,'complete unchanged typed math population')
for name,body in math.items():need(source.decode().count(body)==recovered.count(body)==1,'whole unchanged original math '+name)
need(pin(get(B/'composed/whole-parent-inverse.json'))==admission['whole_parent_inverse'],'whole original inverse artifact')
cold=obj(B/'report.json')
need(cold['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY' and cold['all_inputs_unchanged'] and cold['complete_products_identical'] and cold['source']==C['source_pin'] and cold['native']==C['native_pin'] and cold['functions']==3353,'whole actual paired cold result')
need(set(cold['builds'])=={'native-first','native-second'} and cold['builds']['native-first']['products']==cold['builds']['native-second']['products'],'whole equal cold products')
for phase in cold['processes']:
 logs=B/'processes'/phase['phase'];need(obj(logs/'terminal.json')==phase['terminal'],'original cold terminal');terminal(phase['terminal'],logs)
need([p['phase'] for p in cold['processes']]==['compose','partition','native-first','native-second'],'complete original phase population')
for name,buildrow in cold['builds'].items():
 buildroot=B/name;raw=get(buildroot/'build.json');build=json.loads(raw)
 need(pin(raw)==buildrow['build'] and build['status']=='PASS_NATIVE_BUILD_ONLY' and build['functions']==build['complete_core_bodies_matched']==3353 and build['units_planned']==len(build['units'])==buildrow['units']==29,'whole actual cold build')
 need(build['all_inputs_unchanged'] and build['objects_reused'] is False and build['limits']==C['limits'],'original cold limits and no object reuse')
 need(build['native_sha256']==C['native_pin']['sha256'] and build['native_bytes']==C['native_pin']['bytes'] and build['source_sha256']==C['source_pin']['sha256'],'same entire source and executable')
 products={}
 for path in sorted(buildroot.rglob('*')):
  need(not path.is_symlink(),'ordinary cold product')
  if path.is_file() and path.name!='build.json':
   products[path.relative_to(buildroot).as_posix()]=dict(mode=stat.S_IMODE(path.stat().st_mode),**pin(get(path)))
 need(products==buildrow['products'] and len(products)==94,'all complete 94 cold products including modes')
 for path,wanted in build['inputs'].items():need(pin(get(path))==wanted,'every full cold input unchanged')
 need(len(build['processes'])==30,'all29 compiler processes and original linker')
 for p in build['processes']:
  need(p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0,'all actual build process completions')
  output=buildroot/('heptatorch' if p['name']=='link' else p['name']+'.o')
  need(pin(get(output))==dict(bytes=p['stdout_bytes'],sha256=p['stdout_sha256']),'entire original build stdout product')
ns=obj(N/'actual-observation-summary.json');native_raw=get(N/'native-f32-double16/actual/report.json');native=json.loads(native_raw)
need(pin(native_raw)==ns['observation_report']==readback['native_original'] and ns['identity']==dict(functions=3353,native=C['native_pin'],source=C['source_pin']),'complete native observation identity')
need(ns['status']==native['status']=='PASS_COMPLETE_OBSERVATION_ONLY' and ns['cases']==native['cases']==16 and not ns['observation_failed'] and not ns['functionality_incomplete'] and not native['observation_failed'] and not native['functionality_incomplete'],'entire completed native16 population')
need(native['frames']==ns['frames']==1220 and native['complete_Owner_endpoints']==ns['complete_Owner_endpoints']==2440,'all native protocol frames and complete Owner endpoints')
need(ns['actual_process']==obj(N/'native-process/terminal.json'),'whole actual native terminal');terminal(ns['actual_process'],N/'native-process')
census(N/'source/tests/rankn_double_f32_probe_v1',C['native_index'])
census(F/'source',C['reference_index'])
comparison=obj(V/'report.json');driver=obj(D/'report.json')
need(comparison['status']=='PASS_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY' and comparison['cases']==16 and comparison['tensor_snapshots']==260 and comparison['field_comparisons']==3640 and comparison['differences']==[],'all exact original14 numeric comparisons')
need(comparison['original_numeric_and_lifecycle_comparator_block_unchanged'] is True and comparison['fixed_reference_not_reexecuted'] is True and comparison['full_cold_and_custody_join_completed'] is False and comparison['numerically_qualified'] is False,'original conservative comparator retained')
need(all(r['forward_and_backward_completed'] and r['differing_fields']==0 for r in comparison['rows']) and len(comparison['rows'])==16 and all(r['equal'] for r in comparison['comparisons']),'complete same16 numeric population')
for path,wanted in comparison['inputs'].items():need(pin(get(path))==wanted,'all exact original comparison inputs')
need(driver['status']=='PASS_ORIGINAL14_AND_NATIVE_TRANSPORT_ONLY' and driver['comparison_report']==pin(get(V/'report.json')),'actual unchanged comparator result')
need(driver['terminal']==obj(D/'comparison-process/terminal.json'),'whole comparison terminal');terminal(driver['terminal'],D/'comparison-process')
need(driver['transport']['original']==pin(native_raw) and driver['transport']['gzip']==pin(get(driver['transport']['gzip_path'])),'whole native transport binding')
outer=obj(F/'report.json');fixed=obj(F/'actual/report.json')
need(outer['status']=='PASS_COMPLETE_FIXED_TORCH_DOUBLE16_AND_CUSTODY' and outer['all_inputs_unchanged'] and outer['cases']==16 and outer['original_report']==pin(get(F/'actual/report.json')),'whole actual fixed coordinator')
need(outer['actual_process']==obj(F/'process/terminal.json'),'whole original coordinator terminal');terminal(outer['actual_process'],F/'process')
need(fixed['status']=='PASS_COMPLETE_FIXED_TORCH16_RANKN_F32_CHAINS_AND_FULL_CUSTODY' and fixed['Torch_executed'] and fixed['all_inputs_unchanged'] and fixed['entire_before_after_custody_equal'] and fixed['lock_released_before_join'] and fixed['actual_Torch_shape_or_dtype_exceptions']==0,'original fixed reference and custody predicates')
need(fixed['process']==obj(F/'actual/process/runner.json'),'same actual Torch terminal');terminal(fixed['process'],F/'actual/process')
for group in ('inputs','fixed_sources'):
 for path,wanted in fixed[group].items():need(pin(get(path))==project(wanted),'all complete original fixed source inputs')
eleven=obj(F/'actual/actual-provenance/report.json')
need(pin(get(F/'actual/actual-provenance/report.json'))==fixed['actual_eleven_report'] and eleven['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES' and eleven['all_complete_source_inputs_unchanged'],'whole original eleven report')
checks=eleven['oracle_provenance']['checks']
need(len(checks)==11 and all(value is True for value in checks.values()) and eleven['oracle_provenance']['status']=='PASS','all eleven original provenance predicates')
rankn=obj(F/'actual/actual-provenance/rankn-nonleaf-f32-fixed16-report.json')
reference_raw=get(F/'actual/actual-provenance/native-reference.json');reference=json.loads(reference_raw)
need(pin(reference_raw)==fixed['actual_native_reference']==outer['reference']==rankn['native_reference'] and pin(reference_raw)==dict(bytes=523727,sha256='b66dd998db307f80f15f3734759de0f0419bb525c82c2f75258a1b22d2934d1d'),'complete exact independently executed reference')
need(pin(get(F/'actual/actual-provenance/rankn-nonleaf-f32-fixed16-report.json'))==fixed['actual_rankn16_report'],'whole original rankn report')
need(rankn['all_inputs_unchanged'] and rankn['rng_unchanged'] and rankn['rng_before_hex']==rankn['rng_after_hex'] and rankn['observed_successes']==rankn['cases']==16 and rankn['observed_exceptions']==0 and not rankn['host_expected_numeric_values_computed'],'actual independently observed reference population')
need(reference['status']=='PASS' and reference['cases']==16 and reference['failed']==[] and len(reference['rows'])==16,'whole reference population')
need(rankn['actual_process']==reference['actual_process'] and eleven['actual_process']['pid']==fixed['process']['pid']==rankn['actual_process']['pid'] and eleven['actual_process']['argv']==fixed['process']['argv']==rankn['actual_process']['argv'],'same original actual reference process')
case_raw=get(F/'source/cases.json')
need(case_raw==get(N/'source/tests/rankn_double_f32_probe_v1/cases.json') and pin(case_raw)==rankn['case_source']==reference['case_source']==native['plan'],'whole unchanged literal case bytes')
need([x['name'] for x in json.loads(case_raw)['cases']]==rankn['row_names']==[r['name'] for r in native['rows']]==[r['name'] for r in reference['rows']]==[r['name'] for r in comparison['rows']],'exact complete same-name joined populations')
custody_pin=dict(bytes=12636109,sha256='0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92')
custody_paths=[F/'actual/complete-private-before.json',F/'actual/complete-private-after.json']+[Path(row['path']) for row in recovery['restored']]
need(len(custody_paths)==4 and recovery['original_private_files']==fixed['private_files']==17467 and recovery['original_official_members']==fixed['official_members']==12567,'complete original custody population')
first_raw=get(custody_paths[0]);first=json.loads(first_raw)
need(pin(first_raw)==custody_pin==project(fixed['before'])==project(fixed['after'])==project(recovery['original_complete_custody']),'whole original custody identity')
for path in custody_paths[1:]:
 raw=get(path);need(raw==first_raw and json.loads(raw)==first,'all original actual and reconstructed custody bytes and every JSON entry equal')
need(first['status']=='PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX' and first['files']==17467 and first['official_members']==12567,'entire original custody manifest census')
counts=dict(objects=0,arrays=0,mapping_entries=0,array_entries=0,scalar_values=0);pending=[first]
while pending:
 value=pending.pop()
 if isinstance(value,dict):counts['objects']+=1;counts['mapping_entries']+=len(value);pending.extend(value.values())
 elif isinstance(value,list):counts['arrays']+=1;counts['array_entries']+=len(value);pending.extend(value)
 else:counts['scalar_values']+=1
need(counts==recovery['complete_parsed_comparison_counts'],'all complete parsed custody entries')
for path in custody_paths[:2]:
 matches=[row for row in recovery['actual_custody_comparisons'] if row['path']==str(path)]
 need(len(matches)==1 and matches[0]['all_bytes_identical'] and matches[0]['all_entries_identical'] and project(matches[0]['pin'])==custody_pin,'original whole custody transport join')
for path,wanted in bound.items():need(pin(read(path))==wanted,'every entire joined input remains unchanged')
manifest_raw=(json.dumps(bound,sort_keys=True,indent=2)+'\n').encode()
with (R/'complete-inputs.json').open('xb') as f:f.write(manifest_raw)
compressed=gzip.compress(manifest_raw,compresslevel=9,mtime=0)
need(gzip.decompress(compressed)==manifest_raw,'whole input manifest transport inverse')
with (R/'complete-inputs.json.gz.b64').open('xb') as f:f.write(base64.b64encode(compressed)+b'\n')
report=dict(schema='heptatorch.double3353.complete-scoped-numerical-cold-and-custody-join.r147.v1',status='PASS_SCOPED_DOUBLE16_ALL_ORIGINAL14_LIFECYCLE_COLD_AND_CUSTODY',scope='Only the exact16 frozen F32 double-matmul cases on the pinned3353 source and native image.',source=C['source_pin'],native=C['native_pin'],functions=3353,cases=16,tensor_snapshots=260,field_comparisons=3640,differences=[],frames=1220,complete_Owner_endpoints=2440,paired_cold_products=94,paired_cold_units=29,original_numeric_and_lifecycle_comparator_unchanged=True,complete_two_function_source_inverse=True,all3351_other_functions_unchanged=True,all21_typed_math_bodies_unchanged=True,native_observer_files=38,reference_observer_files=30,fixed_reference_not_reexecuted=True,original_eleven_predicates=checks,complete_custody=custody_pin,private_files=17467,official_members=12567,complete_parsed_custody_counts=counts,all_complete_actual_and_reconstructed_custody_bytes_equal=True,complete_input_count=len(bound),complete_inputs=pin(manifest_raw),complete_inputs_gzip=pin(compressed),comparison_report=pin(get(V/'report.json')),native_observation=pin(native_raw),fixed_reference=pin(reference_raw),cold_report=pin(get(B/'report.json')),custody_recovery=pin(get(R/'custody_recovery.json')),independent_native_readback=pin(get(R/'readback.json')),all_inputs_unchanged=True,scoped_numerically_qualified=True,global_runtime_qualified=False,default_runtime_changed=False,global_accepted_counters_changed=False,full_pytorch_rewrite_complete=False,native_executed=False,Torch_executed=False,new_private_installation_scan=False,audit=audit)
need(audit==dict(process_attempts=0,network_attempts=0),'data-only join')
save(R/'report.json',report)
print(json.dumps({k:report[k] for k in ('status','cases','tensor_snapshots','field_comparisons','frames','complete_Owner_endpoints','complete_input_count','source','native')}),flush=True)
