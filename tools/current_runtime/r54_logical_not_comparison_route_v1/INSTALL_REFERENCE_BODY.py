def verify_payload(q, inline_files, copied_files, fixed):
 need(type(q)is dict and set(q)=={'schema','file_count','total_bytes','files','copies','Torch_executed','native_executed'},'closed complete reference source bundle')
 need(q['schema']=='r54.logical-not.complete-reference-source.installation-bundle.v1'and q['Torch_executed']is False and q['native_executed']is False,'unexecuted reference preparation only')
 need(q['file_count']==len(q['files'])==len(inline_files)==91 and len(q['copies'])==len(copied_files)==1,'entire91 inline and one physical copy')
 need(q['copies']==fixed['copies']and set(inline_files)==set(fixed['files'])and set(copied_files)==set(fixed['copies']),'closed exact file populations')
 need(q['total_bytes']==sum(map(len,inline_files.values())),'all inline source bytes')
 allfiles=dict(inline_files)
 for name,b in copied_files.items():
  need(name not in allfiles and pin(b)=={k:fixed['copies'][name][k]for k in('bytes','sha256')},'whole independent fixed remote copy')
  allfiles[name]=b
 need(len(allfiles)==92,'complete installed reference bundle')
 prep=parse(allfiles['SOURCE_PREPARATION_REPORT.json'])
 need(prep['status']=='PASS_LOCAL_COMPLETE_SOURCE_PREPARATION_ONLY'and prep['local_Torch_executed']is False and prep['local_native_executed']is False,'only original source preparation evidence')
 need((prep['original_cases'],prep['original_calls'],prep['original_gradient_cases'],prep['original_noad_cases'],prep['added_cases'],prep['added_calls'])==(731,731,93,638,244,244),'all original731 and fixed244 populations')
 need(prep['actual_reference_qualification']is None and prep['actual_native_qualification']is None,'no prior numerical admission')
 repo={name[len('repository/'):]:b for name,b in allfiles.items()if name.startswith('repository/')}
 need(len(repo)==85 and prep['complete_remote_outputs']=={n:dict(path=fixed['root']+'/repository/'+n,**pin(b))for n,b in sorted(repo.items())},'entire exact new reference repository')
 need(prep['complete_local_files']=={n:pin(b)for n,b in sorted(repo.items())if n!='compatibility/pytorch-official-wheel-members.json'},'all84 complete local source bytes')
 originals=parse(allfiles['ORIGINAL67_INPUTS.json'])
 need(len(originals)==67 and originals==prep['all_original67_files']==fixed['original67'],'whole original67 declarations')
 changed=[n for n,r in originals.items()if pin(repo[n])!=r]
 need(sorted(changed)==['tests/rankn_logical_not_v2/inputs-lock.json','tests/rankn_logical_not_v2/reference.py'],'65 original files unchanged and exactly two explicit source changes')
 relations=parse(allfiles['COMPLETE_SOURCE_RELATIONS.json'])
 need(set(relations)==set(fixed['source_relations'])and len(relations)==8,'all eight complete source relationships')
 for name,v in relations.items():
  old=v['before']['whole_utf8'].encode();new=v['after']['whole_utf8'].encode()
  need(pin(old)=={k:v['before'][k]for k in('bytes','sha256')}and pin(new)=={k:v['after'][k]for k in('bytes','sha256')}and len(v['steps'])==fixed['source_relations'][name],'whole source inverse endpoints and exact edit count')
  value=old
  for step in v['steps']:
   at,a,b=step['offset'],step['removed'].encode(),step['inserted'].encode()
   need(pin(value)==step['before']and value[at:at+len(a)]==a,'whole forward source step')
   value=value[:at]+b+value[at+len(a):];need(pin(value)==step['after'],'entire forward source result')
  need(value==new,'all new source bytes rebuilt')
  for step in reversed(v['steps']):
   at,a,b=step['offset'],step['removed'].encode(),step['inserted'].encode()
   need(pin(value)==step['after']and value[at:at+len(b)]==b,'whole reverse source step')
   value=value[:at]+a+value[at+len(b):];need(pin(value)==step['before'],'entire reverse source result')
  need(value==old,'all original source bytes restored')
 for relation,name in(('original731_reference_full_wrapper','reference.py'),('original731_complete_input_lock','inputs-lock.json')):
  row=relations[relation];key='tests/rankn_logical_not_v2/'+name
  need(row['after']['whole_utf8'].encode()==repo[key]and pin(row['before']['whole_utf8'].encode())==originals[key],'actual current and original full logical source endpoints')
 original_plan=parse(allfiles['ORIGINAL731_FIXED_INPUT.json'])
 need(pin(allfiles['ORIGINAL731_FIXED_INPUT.json'])==fixed['original731']and len(original_plan)==len({r['id']for r in original_plan})==731,'all731 frozen complete recipes and unique order')
 digest=lambda value:hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
 need(digest(original_plan)=='0fa5c79e34c654feba9ebb4ed1162a66529ad31e7bc14f6f55b4b5e99bd586c1'and sum(len(r['actions'])for r in original_plan)==731 and sum('gradient'in r for r in original_plan)==93,'unchanged original population and93 graphs')
 frozen_raw=repo['tests/r54_logical_not_smallint_v1/ADDITIONAL244_CASES.json'];frozen=parse(frozen_raw)
 projected=parse(allfiles['ADDITIONAL244_PROJECTED_INPUT.json'])
 need(pin(frozen_raw)==fixed['additional244']and len(frozen)==len(projected)==244,'all244 original frozen inputs')
 need(all(set(r)=={'id','actions','recipe'}and r['actions']==[1]for r in frozen),'complete exact frozen integer domain')
 restored=[]
 for old,new in zip(frozen,projected):
  need(set(new)=={'id','actions','group','tensors','same_input'}and new['id']==old['id']and new['actions']==old['actions']and new['group']=='logical-not-small-integer-native'and new['same_input']is True,'entire explicit two-slot unary carrier')
  need(new['tensors']==[old['recipe'],old['recipe']],'both slots carry the identical entire input recipe')
  restored.append(dict(id=new['id'],actions=new['actions'],recipe=new['tensors'][0]))
 need(restored==frozen and len({r['id']for r in projected})==sum(len(r['actions'])for r in projected)==244 and {r['recipe']['dtype']for r in frozen}=={9,10,11,12},'whole244 lossless reverse projection and all four dtypes')
 old_lock=parse(relations['original731_complete_input_lock']['before']['whole_utf8'])
 for directory,count,population in(('tests/rankn_logical_not_v2/',731,original_plan),('tests/r54_logical_not_smallint_v1/',244,projected)):
  lock=parse(repo[directory+'inputs-lock.json'])
  need((lock['cases'],lock['calls'],lock['success_calls'],lock['error_calls'])==(count,count,count,0),'exact complete reference population')
  need(lock['cases_sha256']==digest(population)and lock['cases_source_sha256']==pin(repo[directory+'cases.py'])['sha256'],'complete actual frozen producer identity')
  need(all(lock['inherited_sources'].get(n)==sha for n,sha in old_lock['inherited_sources'].items()),'all original inherited sources retained')
  for name,sha in lock['inherited_sources'].items():need(name in repo and pin(repo[name])['sha256']==sha,'every complete inherited source input')
  need(repo[directory+'collect_reference.py']==repo['tests/rankn_logical_not_v2/collect_reference.py'],'original collector argv remains unchanged')
  need(repo[directory+'installation.py']==repo['tests/rankn_typed_classify_v1/installation.py']and repo[directory+'installation_readback.py']==repo['tests/rankn_typed_classify_v1/installation_readback.py'],'complete original installation algorithms retained')
  need(parse(repo[directory+'REFERENCE_ENVIRONMENT.json'])==fixed['environment'],'exact genuine existing environment data, no numerical inheritance')
 references=parse(allfiles['REFERENCE_REQUESTS.unbound.json'])
 need(references['schema']=='r54.logical-not.actual-reference-requests.v1'and references['actual_reference_qualification']is None and len(references['roles'])==2,'genuine reference attempts remain unbound')
 for item,role,count,directory in zip(references['roles'],('original731','additional244'),(731,244),('tests/rankn_logical_not_v2/','tests/r54_logical_not_smallint_v1/')):
  need((item['role'],item['cases'],item['calls'])==(role,count,count)and item['ready']is False and all(item[k]is None for k in('python','wheel','pip_install','external_host_launch')),'no synthetic actual reference binding')
  need(item['entry']==dict(path=fixed['root']+'/repository/'+directory+'supervise_reference.py',**pin(repo[directory+'supervise_reference.py'])),'exact original-resource supervisor bytes')
  need((item['original_inner_timeout_seconds'],item['original_supervisor_timeout_seconds'],item['original_output_cap_bytes'],item['original_free_floor_bytes'],item['original_MemAvailable_floor_bytes'])==(600,610,12582912,402653184,2147483648),'all original reference budgets')
 syntax={}
 for name,b in allfiles.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');syntax[name]=pin(b)
  elif name.endswith('.json'):parse(b)
 need(len(syntax)==71 and {n[len('repository/'):]:r for n,r in syntax.items()}==prep['complete_local_python_AST'],'all71 complete Python AST and compile')
 return allfiles,syntax

resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'unoptimized isolated installer')
transport_raw=sys.stdin.buffer.read(FIXED['transport']['bytes']+1)
need(pin(transport_raw)==FIXED['transport']and len(transport_raw)<=1048576,'complete fixed stdin transport')
t=parse(transport_raw)
need(type(t)is dict and set(t)=={'schema','compressed','decoded','base64'}and t['schema']=='r54.logical-not.reference-source.exact-zlib-transport.v1'and t['compressed']==FIXED['compressed']and t['decoded']==FIXED['bundle'],'closed exact transport')
packed=base64.b64decode(t['base64'],validate=True)
need(pin(packed)==FIXED['compressed'],'all original compressed bytes')
decoder=zlib.decompressobj();bundle=decoder.decompress(packed,FIXED['bundle']['bytes']+1)
need(len(bundle)<=FIXED['bundle']['bytes']and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'single bounded complete compressed stream')
bundle+=decoder.flush();need(pin(bundle)==FIXED['bundle'],'all original decoded UTF8 bundle bytes')
q=parse(bundle);files={}
for row in q['files']:
 name=row['name'];need(name in FIXED['files']and name not in files and row['path']==FIXED['root']+'/'+name,'fixed complete new member')
 b=row['whole_utf8'].encode();wanted=FIXED['files'][name]
 need(pin(b)=={k:wanted[k]for k in('bytes','sha256')}=={k:row[k]for k in('bytes','sha256')},'whole exact inline source bytes')
 need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==wanted['git_blob']==row['git_blob'],'whole Git object identity')
 files[name]=b
reads=[]
copies={n:read(row)for n,row in sorted(FIXED['copies'].items())}
allfiles,syntax=verify_payload(q,files,copies,FIXED)
for name,row in sorted(FIXED['copies'].items()):need(read(row)==copies[name],'entire original remote input unchanged before first write')
root=ordinary(FIXED['root']);need(not os.path.lexists(root),'fresh create-only complete reference root')
root.mkdir(mode=0o700)
for name,b in sorted(allfiles.items()):write(root,name,b)
written={n:dict(path=str(root/n),**pin(b))for n,b in sorted(allfiles.items())}
bundle_row=put(root,'ORIGINAL_BUNDLE.json',bundle);transport_row=put(root,'ORIGINAL_TRANSPORT.json',transport_raw)
for name,row in written.items():need((root/name).read_bytes()==allfiles[name],'all92 physical outputs entirely read back')
for name,row in sorted(FIXED['copies'].items()):need(read(row)==copies[name],'all original copied bytes finally unchanged')
report=dict(schema='r54.logical-not.complete-reference-source.materialization.v1',status='PASS_COMPLETE_LOGICAL_NOT_REFERENCE_INPUTS_AND_AST_ONLY',files=written,
 complete_source_files=85,original_files=67,original_unchanged_files=65,original_files_with_whole_inverse=2,python_AST_and_compile=syntax,
 original_cases=731,original_calls=731,original_gradient_cases=93,added_cases=244,added_calls=244,whole_inverse_relations=8,
 complete_input_reads=reads,original_bundle=bundle_row,original_transport=transport_row,
 resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456,nice=19),
 Torch_executed=False,native_executed=False,reference_qualification=None,native_qualification=None)
rr=put(root,'MATERIALIZATION_REPORT.json',(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
handoff=dict(status=report['status'],report=rr,reference_requests=written['REFERENCE_REQUESTS.unbound.json'],source_preparation=written['SOURCE_PREPARATION_REPORT.json'],reference_qualification=None,native_qualification=None)
hr=put(root,'HANDOFF.json',(json.dumps(handoff,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
found=[]
for p in root.rglob('*'):
 need(not p.is_symlink(),'no symlink in complete output')
 if p.is_file():need(p.lstat().st_nlink==1,'single-link complete output');found.append(p.relative_to(root).as_posix())
 else:need(p.is_dir(),'only ordinary directories and files')
need(set(found)==set(allfiles)|{'ORIGINAL_BUNDLE.json','ORIGINAL_TRANSPORT.json','MATERIALIZATION_REPORT.json','HANDOFF.json'},'exact92 outputs and four explicit evidence files')
fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report['status'],report=rr,handoff=hr,files=len(written),Python_AST=len(syntax),original_cases=731,original_calls=731,additional_cases=244,additional_calls=244),sort_keys=True),flush=True)
