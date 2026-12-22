import sys,os,json,pathlib,hashlib,stat,argparse
raw=sys.stdin.buffer.read();D=json.loads(raw);ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output');a=ap.parse_args();R=pathlib.Path(a.output or D['root']);R.mkdir(parents=True,exist_ok=False);seen={}
def pin(b):return{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(rel,v):
 b=v if isinstance(v,bytes)else enc(v);p=R/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def read(p,w=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 ph={k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in ph}
 if w:assert pin(b)=={k:w[k]for k in('bytes','sha256')},str(p)
 row=dict(pin(b),physical=ph)
 if str(p)in seen:assert seen[str(p)]==row,str(p)
 else:seen[str(p)]=row
 return b
def obj(p,w=None):return json.loads(read(p,w))
def norm(v):
 if isinstance(v.get('structuredContent'),dict):return v['structuredContent']
 for x in v.get('content',[]):
  if x.get('type')=='text':
   try:return json.loads(x['text'])
   except json.JSONDecodeError:pass
 raise AssertionError('No original JSON response')
def terminal(t):
 assert t['exit_code']==0 and not t['timed_out']and t.get('stdout_EOF',t.get('stdout_eof'))and t.get('stderr_EOF',t.get('stderr_eof'))and t['stderr']['bytes']==0
def steps(root,items,prefix=''):
 for t in items:
  terminal(t);p=pathlib.Path(root)/prefix/t['name'];st=obj(p/'terminal.json');assert all(st[k]==v for k,v in t.items()if k!='name')
  read(p/'stdout.bin',t['stdout']);read(p/'stderr.bin',t['stderr']);read(p/'request.json')
save('operator/request.stdin.json',raw);save('operator/verify_aggregate.py',D['script'].encode())
sdk={};sdkparts=[]
for sp in D['sdk_parts']:
 root=pathlib.Path(sp['root']);m=obj(root/'manifest.json',sp['manifest']);sr=obj(root/'report.json',sp['report']);assert sr['status']=='PASS_EXACT_SDK_RECORDS_READBACK'and sr['records']==len(m['records'])
 for row in m['records']:
  assert row['key']not in sdk;sdk[row['key']]=obj(root/row['path'],row)
 sdkparts.append({'root':str(root),'manifest':sp['manifest'],'report':sp['report'],'records':len(m['records'])})
assert len(sdk)==110
controls=[]
for c in D['controls']:
 req=sdk[c['request_key']];start=norm(sdk[c['start_key']]);s=norm(sdk[c['status_key']])
 assert req['host']=='ai395'and start['job']['id']==s['job_id']==c['job']
 assert start['job']['idempotency_key']==req['idempotency_key']and start['job']['executable']==req['executable']and start['job']['args']==req['args']
 assert s['terminal_publication_confirmed']and s['output_complete']and s['output_durable']and not s['timed_out']and not s['cancelled']and not s['automatic_retry']
 assert s['exit_code']==c['expected_exit']and s['state']==('succeeded'if c['expected_exit']==0 else'failed')
 streams={'stdout':bytearray(),'stderr':bytearray()};last={}
 for key in c['read_keys']:
  page=norm(sdk[key]);assert page['job_id']==c['job']
  for label in streams:
   x=page[label];b=bytes.fromhex(x['bytes_hex']);assert x['offset']==len(streams[label])and x['next_offset']==len(streams[label])+len(b)and b.decode()==x['text']
   streams[label].extend(b);last[label]=x
 for label,b in streams.items():
  assert last[label]['eof']and s['log_synced'][label]and not s['log_truncated'][label]and s['log_errors'][label]is None
  assert s['log_bytes'][label]['seen']==s['log_bytes'][label]['stored']==len(b)
  save('outer-streams/'+c['name']+'/'+label+'.bin',bytes(b))
 if c['expected_exit']==0:assert not streams['stderr']
 controls.append({'name':c['name'],'job_id':c['job'],'state':s['state'],'exit_code':s['exit_code'],'authoritative_terminal':True,'output_complete':True,'output_durable':True,'stdout_EOF':True,'stderr_EOF':True,'stdout':pin(streams['stdout']),'stderr':pin(streams['stderr']),'expected_historical_failure':c['expected_exit']!=0,'reason':c['reason'],'original_sdk_keys':{k:c[k]for k in('request_key','start_key','status_key','read_keys')}})
save('controls.json',controls);save('sdk-index.json',sdkparts);save('sdk-seal-control-originals.json',D['sdk_seal_controls'])
rep={name:obj(w['path'],w)for name,w in D['reports'].items()}
fr=rep['frontend'];assert fr['candidate_modules']==13 and fr['all_37_module_inverses_exact']and fr['main_ref']=='bc67d70037cef7285d9ed91f90e727d8d58b4362'
modules={k:{x:v[x]for x in('bytes','sha256')}for k,v in fr['merged_modules'].items()};bindings=pathlib.Path(D['frontend'])/'candidate/bindings/python/heptatorch'
for name,p in modules.items():
 b=read(bindings/name,p);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==fr['merged_modules'][name]['git_blob']
n=0
for label,count in [('base556',12),('bc67',12),('joint13',13)]:
 paths=sorted((pathlib.Path(D['frontend'])/'inputs'/label/'heptatorch').glob('*.py'));assert len(paths)==count
 for p in paths:assert read(p)==read(pathlib.Path(D['frontend'])/'inverse'/label/'heptatorch'/p.name);n+=1
assert n==37
pair=rep['coldpair'];assert pair['status']=='PASS_TWO_COLD_EXACT'and pair['all34_objects_and_link_image_source_manifest_identical']and pair['object_reuse']is False
for root,name in zip(D['cold_roots'],('cold1','cold2'),strict=True):
 cr=rep[name];assert cr['status']=='PASS_COLD'and cr['all_input_bytes_physical_unchanged']and cr['units']==34 and cr['tools']==35;terminal(cr['terminal'])
 p=pathlib.Path(root);build=obj(p/'build.json',cr['build'])
 assert build['status']=='PASS_NATIVE_BUILD_ONLY'and build['functions']==build['complete_core_bodies_matched']==3878 and build['objects_reused']is False
 assert build['limits']==pair['limits']and len(build['limits'])==14 and len(build['units'])==34 and len(build['processes'])==35
 assert all(x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and x['stderr_bytes']==0 for x in build['processes'])
 for u in pair['objects']:read(p/(u['name']+'.o'),u)
 for fn,w in pair['products'].items():read(p/fn,w)
cc=rep['census'];assert cc['status']=='PASS_EXACT_BUILD_OBJECTS'and cc['all_input_bytes_and_nine_physical_fields_unchanged']
assert cc['builds']['candidate']['undefined_symbol_relocations']==32643 and cc['builds']['parent']['undefined_symbol_relocations']==32713 and cc['external_delta']==-70
assert cc['builds']['candidate']['native_sha256']==D['products']['image']['sha256']
for w in D['products'].values():read(w['path'],w)
groups=[];replay_entries=[]
for g in D['groups']:
 r=rep[g['name']];croot=pathlib.Path(D['reports'][g['name']]['path']).parent
 assert r['status']=='PASS_FROZEN_NATIVE_AND_SAVED_REPLAY'and r['modules']==modules and r['products']==D['products']
 assert r['cases']==r['comparison']['passed']==r['replay_comparison']['passed']==g['cases']and r['frames']==g['expected_prior_frames']and r['compared_fields']==g['expected_prior_compared_fields']
 assert r['all_sessions_exit0_dualEOF_zero_stderr']and r['all_input_bytes_and_current9_physical_unchanged']and r['no_policy_or_population_changes']
 assert not r['comparison']['failed_ids']and not r['replay_comparison']['failed_ids']
 for key in('profile','run','compare','observer','plan'):read(g[key],g[key+'_pin'])
 read(pathlib.Path(g['reference'])/'case-results.json',g['reference_case_results_pin']);steps(croot,r['steps'])
 for name in('saved-replay','saved-replay-compare'):replay_entries.append({'name':g['name']+'-'+name,'request_path':str(croot/name/'request.json'),'request':obj(croot/name/'request.json')})
 groups.append({'name':g['name'],'cases':r['cases'],'frames':r['frames'],'compared_fields':r['compared_fields'],'report':D['reports'][g['name']]})
assert sum(x['cases']for x in groups)==6379 and sum(x['frames']for x in groups)==617010 and sum(x['compared_fields']for x in groups)==3015874
wire=[]
for name,count,frames in [('joint3896',3896,437388),('silu376',376,35480)]:
 r=rep[name];assert r['status']=='PASS_EXACT_FROZEN_NATIVE_WIRE'and r['sessions']==r['native_processes']==count and r['frames']==frames and not r['failed_sessions']
 assert r['all_child_exit0_dualEOF_zero_stderr']and r['all_complete_requests_and_responses_byte_equal_to_frozen']and r['all_input_bytes_and_current9_physical_unchanged']and r['new_native_image']==D['products']['image']
 wire.append({'name':name,'native_sessions':count,'frames':frames,'report':D['reports'][name]})
c=rep['checkpoint96'];assert c['modules']==modules and c['products']==D['products']
assert[c[k]for k in('control_cases','native_checkpoint_cases','nn_cases','sgd_cases','native_sessions','native_frames','native_commands')]==[41,14,16,25,56,1648,2527]
assert c['all_native_exit0_dualEOF_zero_stderr']and c['all_input_bytes_and_current9_physical_unchanged'];steps(pathlib.Path(D['reports']['checkpoint96']['path']).parent,c['steps'],'steps')
l=rep['l1'];assert l['cases']==l['passed']==482 and l['boundary_checks']==l['boundary_passed']==7 and l['native_sessions']==490 and l['native_frames']==56360
assert l['modules']==modules and l['products']==D['products']and l['all_frozen_sources_cases_references_comparisons_unchanged']and l['all_inputs_bytes_current9_unchanged']and not l['new_Torch_capture']
assert[x['cases']for x in l['groups']]==[266,96,96,24];steps(pathlib.Path(D['reports']['l1']['path']).parent,l['steps'],'steps')
m=rep['mse173'];assert m['status']=='PASS_FROZEN_NATIVE_AND_SAVED_REPLAY'and m['cases']==m['comparison']['passed']==m['replay_comparison']['passed']==173 and m['frames']==23388 and m['compared_fields']==69937
assert m['modules']==modules and m['products']==D['products']and m['all_sessions_exit0_dualEOF_zero_stderr']and m['no_policy_or_population_changes'];mpath=pathlib.Path(D['reports']['mse173']['path']).parent;steps(mpath,m['steps'])
for name in('saved-replay','saved-replay-compare'):replay_entries.append({'name':'mse173-'+name,'request_path':str(mpath/name/'request.json'),'request':obj(mpath/name/'request.json')})
d=rep['dag13'];assert d['status']=='PASS_MERGED13_DAG64_8429_EXPLICIT_CONTRACT'and d['unique_frozen_cases']==d['merged13_actual_native_cases_passed']==64 and d['merged13_frames']==d['saved_request_response_frames_replayed']==8429
assert d['all_64_initialization_requests_and_responses_verified']and d['two_reduction_routes_and_four_gradient_reads_verified']and d['first_failed_13_reader_preserved']and d['frozen11_baseline_preserved'];terminal(d['terminal'])
dr=pathlib.Path(D['reports']['dag13']['path']).parent;protocol=obj(dr/'protocol-contract.json',d['protocol_contract']);assert protocol['new_client']['module_pins']==modules
saved=obj(dr/'saved-replay-v1/report.json',d['saved_replay_report']);assert saved['sessions']==64 and saved['frames']==8429 and saved['native_executed']is False
read(dr/'saved-replay-stdout.bin',d['terminal']['stdout']);read(dr/'saved-replay-stderr.bin',d['terminal']['stderr'])
hist=pathlib.Path(D['qualification'])/'f64-dag64-dual-client-v1';failed=obj(hist/'report.json',D['dag_initial_report']);assert failed['client_results'][0]['status']=='PASS'and failed['client_results'][1]['status']=='FAIL'
for client,frames,count in [('frozen11',8363,11),('merged13',8429,13)]:
 ac=obj(hist/client/'candidate64-v1/report.json',protocol['frozen_baseline'if client=='frozen11'else'new_client']['capture_report'])
 assert ac['cases']==ac['passed']==ac['sessions']==64 and ac['frames']==frames and len(ac['profile']['modules'])==count;read(hist/client/'frozen-tests-v1/cases.json',protocol['fixture'])
assert obj(hist/'frozen11/saved-replay-v1/report.json')['frames']==8363
inv=obj(dr/'source/full-inverse.json');cur=read(dr/'source/replay_cases_thirteen_8429.py',inv['new']);old=read(dr/'source/first-failed-thirteen-replay.py',inv['old'])
for ch in reversed(inv['only_changes']):assert cur.count(ch['new'].encode())==ch['count'];cur=cur.replace(ch['new'].encode(),ch['old'].encode())
assert cur==old and len(inv['only_changes'])==2
replay_entries.append({'name':'dag64-merged13-8429','request_path':str(dr/'saved-replay-request.json'),'request':obj(dr/'saved-replay-request.json')})
assert rep['f64restore']['status']=='PASS_FULL_ARCHIVE_AND_MEMBER_RESTORE'and rep['f64restore']['total_files']==19164
for w in D['archives']:read(w['path'],w)
save('saved-replay-entries.json',{'instructions':'All recorded output paths already exist. To replay, use new output paths. For each pair, the compare --native must point to the new saved-replay output. Keep all other argv, cases, source and numeric policies fixed. DAG13 uses its explicitly qualified 8429 contract; DAG11 remains frozen at 8363.','entries':replay_entries})
for p in list(seen):read(p)
save('verified-input-identities.json',seen)
summary={'schema':'heptatorch.silu-resize-gelu-f64.310f-bounded-qualification.r39.v1','status':'PASS_BOUNDED_310F_QUALIFICATION_AND_AUTHORITATIVE_CONTROLS','products':D['products'],'frontend':{'root':str(bindings),'modules':fr['merged_modules'],'module_count':13,'base_ref':fr['base_ref'],'merged_main_ref':fr['main_ref'],'full_original_module_inverses_verified':37,'report':D['reports']['frontend'],'latest_external_main_frontend_not_claimed_qualified':True},'cold_builds':{'units':34,'functions':3878,'processes_per_cold':35,'cold_roots':D['cold_roots'],'object_reuse':False,'both_images_and_all34_objects_identical':True,'all14_original_caps_unchanged':True,'pair_report':D['reports']['coldpair'],'reports':[D['reports']['cold1'],D['reports']['cold2']]},'actual_elf_relocations':{'parent':32713,'candidate':32643,'delta':-70,'cap':32768,'remaining':125,'report':D['reports']['census']},'joint13_frozen_groups':{'cases':6379,'frames':617010,'compared_fields':3015874,'groups':groups},'frozen_original_wire':{'sessions':4272,'frames':472868,'groups':wire,'not_a_new_13_module_frontend_capture':True},'checkpoint_module_sgd':{'control_cases':41,'checkpoint_native_cases':14,'module_cases':16,'sgd_cases':25,'native_sessions':56,'frames':1648,'commands':2527,'report':D['reports']['checkpoint96']},'f64':{'l1':{'cases':482,'cohorts':[266,96,96,24],'broadcast96_is_included_not_added':True,'boundary_checks':7,'native_sessions':490,'frames':56360,'report':D['reports']['l1']},'mse':{'cases':173,'frames':23388,'compared_fields':69937,'report':D['reports']['mse173']},'dag':{'unique_cases':64,'frozen11_frames':8363,'new13_frames':8429,'actual_native_sessions_across_two_clients':128,'not_128_unique_cases':True,'explicit_new13_protocol_contract':d['protocol_contract'],'report':D['reports']['dag13'],'first_guard_failure_preserved':True},'original_archives':D['archives'],'complete_archive_restored_files':19164,'restore_report':D['reports']['f64restore']},'controls':{'jobs':len(controls),'succeeded':sum(c['exit_code']==0 for c in controls),'preserved_expected_failures':[c['name']for c in controls if c['exit_code']!=0],'all_authoritative_terminal_output_durable_complete_dualEOF':True,'report':pin((R/'controls.json').read_bytes())},'available_sdk_checkpoint':{'records':len(sdk),'parts':sdkparts,'earlier22_record_checkpoint':D['earlier_sdk_checkpoint'],'exhaustive_all_historical_sdk_transcript_claim':False,'older_r38_251_ephemeral_sdk_records_not_recovered':True,'absent_originals_not_reconstructed':True},'saved_replay_entries':pin((R/'saved-replay-entries.json').read_bytes()),'verified_artifact_identity_count':len(seen),'verification_scope':'Exact pinned qualification reports; all21 authoritative requests/start/status/complete streams; current13 module bytes and 37 full inverses; both 34-object cold products; all listed child-step logs/terminals; six original frozen reference captures; compressed archive identities. Complete native packet/observation replay was performed by the preserved original controllers. Aggregation does not execute native or Torch.','new_native_execution':False,'new_Torch_execution':False,'all17_global_gates':'HOLD/open','source33_qualified':False,'original35_qualified':False,'default_changed':False,'full_PyTorch_rewrite_complete':False,'independent_F64_no_grad_view_0016':'OPEN','public_scientific_capsule_for_this_new_310f_capture':'NOT_CREATED_BY_THIS_HANDOFF'}
rp=save('report.json',summary);save('README.md',D['readme'].encode())
print(json.dumps({'status':summary['status'],'report':rp,'root':str(R),'controls':summary['controls'],'artifacts':len(seen)},sort_keys=True))
