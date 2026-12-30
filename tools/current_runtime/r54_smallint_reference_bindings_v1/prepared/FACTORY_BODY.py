def request_products(whole,report,installation):
 template_raw=whole(K['original_reference_template']);template=json.loads(template_raw);need(enc(template)==template_raw,'complete original canonical request bytes')
 need(template['actual_reference_qualification'] is None and template['fixed_Torch_version']==FIXED['expected_torch']['version']
      and template['fixed_Torch_git']==FIXED['expected_torch']['git'] and len(template['roles'])==2,'both original fixed numerical reference populations')
 output={};output_rows={}
 def emit(name,raw):
  need(isinstance(raw,bytes) and name not in output and PurePosixPath(name).name==name,'closed unique output')
  output[name]=raw;output_rows[name]=dict(path=K['output']+'/'+name,**pin(raw));return output_rows[name]
 bound=copy.deepcopy(template)
 for index,(role,cases,calls) in enumerate((('original731',731,2193),('additional1068',1068,3204))):
  old=template['roles'][index];new=bound['roles'][index]
  need(old['role']==role and old['cases']==cases and old['calls']==calls and old['ready'] is False
       and all(old[k] is None for k in ('python','wheel','pip_install','external_host_launch')),'exact unbound original role')
  need(old['original_inner_timeout_seconds']==600 and old['original_supervisor_timeout_seconds']==610
       and old['original_output_cap_bytes']==12582912 and old['original_free_floor_bytes']==402653184
       and old['original_MemAvailable_floor_bytes']==2147483648,'all original numerical resource boundaries')
  need(old['entry'] in installation['files'].values(),'unchanged original numerical supervisor bytes')
  launch=dict(host=K['H_host'],executable=report['python']['path'],
      args=['-I','-S','-B',old['entry']['path'],'--python',report['python']['path'],'--wheel',report['wheel']['path'],
            '--pip-install',report['pip_report']['path'],'--output',old['output'],'--process-output',old['process_output'],'--timeout','600'],
      cwd=K['H_cwd'],env={},stdin='',timeout_seconds=K['H_reference_timeout_seconds'],
      memory_max_bytes=K['H_reference_memory_max_bytes'],nice=K['H_reference_nice'],idempotency_key='r54-smallint-classify-reference-'+role+'-v1')
  row=emit(role.upper()+'_LAUNCH.json',enc(launch))
  new.update(python=report['python'],wheel=report['wheel'],pip_install=report['pip_report'],external_host_launch=row,ready=True)
 ready_raw=enc(bound);ready_row=emit('REFERENCE_REQUESTS.ready.json',ready_raw)
 differences=changed(template,bound)
 need(len(differences)==10 and {x['path'] for x in differences}=={'/roles/'+str(i)+'/'+k for i in (0,1) for k in ('python','wheel','pip_install','external_host_launch','ready')},'only five genuine binding fields for each original role')
 inverse=copy.deepcopy(bound)
 for i in (0,1):
  for k in ('python','wheel','pip_install','external_host_launch','ready'):inverse['roles'][i][k]=template['roles'][i][k]
 need(enc(inverse)==template_raw,'complete original two-role request restored')
 emit('REQUEST_BINDING_WHOLE_INVERSE.json',enc(dict(before=dict(pin(template_raw),whole_utf8=template_raw.decode()),
      after=dict(pin(ready_raw),whole_utf8=ready_raw.decode()),changes=differences,original_all_fields_and_order_preserved=True)))
 native_raw=whole(K['native_template']);native=json.loads(native_raw)
 need(native['ready'] is False and native['legacy_reference'] is None and native['added_reference'] is None,'native remains unbound until both real reference outputs exist')
 emit('NATIVE_REQUEST.awaiting_references.json',native_raw)
 return output,output_rows,ready_row,emit

def row3(v):
 need(isinstance(v,dict) and all(k in v for k in ('path','bytes','sha256')),'complete input row')
 r={k:v[k] for k in ('path','bytes','sha256')}
 need(isinstance(r['path'],str) and r['path'].startswith('/') and str(PurePosixPath(r['path']))==r['path']
      and '..' not in PurePosixPath(r['path']).parts and type(r['bytes']) is int and r['bytes']>=0
      and isinstance(r['sha256'],str) and re.fullmatch('[0-9a-f]{64}',r['sha256']) is not None,'ordinary exact input row')
 return r

def inline(value):
 need(isinstance(value,dict) and set(value)=={'bytes','sha256','whole_utf8'} and isinstance(value['whole_utf8'],str),'complete original MCP bytes')
 raw=value['whole_utf8'].encode('utf-8');need(pin(raw)=={k:value[k] for k in ('bytes','sha256')},'complete original MCP identity')
 return raw,json.loads(raw)

def projection(inventory):
 need(isinstance(inventory,dict) and isinstance(inventory.get('files'),dict),'complete prefix inventory')
 result={}
 for name,r in inventory['files'].items():
  p=PurePosixPath(name);need(name and not p.is_absolute() and str(p)==name and '..' not in p.parts,'ordinary full member path')
  kind=r['kind'];need(kind in ('regular','directory','symlink'),'complete physical member kind')
  item=dict(kind=kind,mode=stat.S_IMODE(r['physical']['mode']))
  if kind=='regular':
   need(stat.S_ISREG(r['physical']['mode']) and r['physical']['links']==1 and r['physical']['bytes']==r['content']['bytes'],'complete regular member')
   item['content']=r['content']
  if kind=='symlink':item['target']=r['target']
  result[name]=item
 need(inventory['entries']==len(result) and inventory['regular_files']==sum(r['kind']=='regular' for r in result.values())
      and inventory['bytes']==sum(r['content']['bytes'] for r in result.values() if r['kind']=='regular'),'complete inventory population and bytes')
 return result

def compressed(raw,descriptor):
 need(descriptor.get('encoding')=='zlib' and descriptor.get('complete_roundtrip') is True,'complete producer compression contract')
 size=descriptor['decoded']['bytes'];need(type(size) is int and 0<size<=256<<20,'bounded complete environment proof')
 decoder=zlib.decompressobj();value=decoder.decompress(raw,size+1)
 need(len(value)==size and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
      and pin(value)==descriptor['decoded'],'full proof decoded bytes SHA Adler32 and EOF')
 return value,json.loads(value)

def changed(a,b,p=''):
 if type(a) is not type(b):return[dict(path=p,before=a,after=b)]
 if isinstance(a,dict):
  need(a.keys()==b.keys(),'request keys unchanged');return[y for k in sorted(a) for y in changed(a[k],b[k],p+'/'+k)]
 if isinstance(a,list):
  need(len(a)==len(b),'request population unchanged');return[y for i in range(len(a)) for y in changed(a[i],b[i],p+'/'+str(i))]
 return [] if a==b else[dict(path=p,before=a,after=b)]

def actual_receipts(whole,report,report_row,receipts):
 base=FIXED['output']
 controller=whole(dict(path=base+'/CONTROLLER.py',**K['environment_controller']))
 request_raw=whole(dict(path=base+'/REQUEST.raw.json',**K['environment_request']));request=json.loads(request_raw)
 need(set(request)=={'schema','fixed','controller','program'} and request['fixed']==FIXED and request['controller']==K['environment_controller']
      and request['program'].encode()==controller and request['schema']=='r54.smallint-classify.fresh-reference-environment.request.v1','complete actual executed environment request')
 need(set(receipts)=={'start','status','streams'},'three original complete MCP receipts')
 values={}
 for k,v in receipts.items():
  raw,values[k]=inline(v);need(pin(raw)==K['actual_receipt_pins'][k],'actual frozen original MCP: '+k)
 start,status,streams=(values[k] for k in ('start','status','streams'));job=start['job']
 need(start['audit_recorded'] is True and start['local_record_pending'] is False and start['reused'] is False
      and job['launch_state']=='launched' and job['launch_error'] is None and start['launch']['ok'] is True,'actual unique H launch')
 need(job['host']==K['H_host'] and job['executable']==FIXED['source_python']['path'] and job['cwd']==K['H_cwd']
      and job['args']==['-I','-S','-B','-c',request['program']] and job['env_keys']==[]
      and job['idempotency_key']=='r54-smallint-classify-fresh-reference-environment-v3','actual exact environment code and launch identity')
 need(status['job_id']==streams['job_id']==job['id']==K['actual_environment_job'] and status['state']=='succeeded' and status['exit_code']==0
      and status['timed_out'] is False and status['cancelled'] is False and status['output_complete'] is True
      and status['output_durable'] is True and status['terminal_publication_confirmed'] is True,'actual complete durable environment terminal')
 decoded={}
 for k in ('stdout','stderr'):
  s=streams[k];b=bytes.fromhex(s['bytes_hex']);need(s['offset']==0 and s['eof'] is True and s['next_offset']==s['size']==len(b)
      and s['text'].encode('utf-8')==b,'whole original H stream and EOF: '+k);decoded[k]=b
 need(decoded['stderr']==b'' and streams['audit_recorded'] is True,'complete environment empty stderr')
 stdout=json.loads(decoded['stdout'])
 need(stdout['report']==report_row and stdout['status']==report['status'] and stdout['python']==report['python']
      and stdout['wheel']==report['wheel'] and stdout['pip_report']==report['pip_report']
      and stdout['actual_reference_qualification'] is None,'actual H stdout identifies full report and no reference grant')
 return dict(job_id=job['id'],raw_receipts=receipts,whole_report=report,qualification=None)

def actual_processes(whole,report,proof):
 base=FIXED['output'];prefix=base+'/prefix';site=prefix+'/lib/python3.12/site-packages'
 need(len(report['actual_child_processes'])==len(report['declared_children'])==2,'exact two actual non-Torch child processes')
 expected_roles=['pip_install','stdlib_smoke'];actual={}
 for role,descriptor in zip(expected_roles,report['actual_child_processes']):
  need(descriptor['path']==base+'/'+role+'.PROCESS.json','actual original role process record')
  p=json.loads(whole(descriptor));need(p['name']==role and p['exit_code']==0 and p['failure'] is None
       and p['child_wait_complete'] is True and 0<p['elapsed_seconds']<=p['timeout_seconds'],'actual complete role terminal')
  stdout=whole(p['stdout']);stderr=whole(p['stderr']);need(stderr==b'' and len(stdout)<=FIXED['limits']['child_stream_cap_bytes'],'actual role streams and bound')
  need(p['cwd']==base and {k:p[k] for k in ('name','argv','cwd','env','timeout_seconds')}==report['declared_children'][len(actual)],'complete actual declaration equals producer')
  actual[role]=p
 pip_args=[report['python']['path'],'-I','-B','-m','pip','--disable-pip-version-check','--no-input','--no-cache-dir','install',
           '--no-index','--no-deps','--no-compile','--only-binary=:all:','--progress-bar','off','--prefix',prefix,'--report',report['pip_report']['path']]
 pip_args += [r['url']+'#sha256='+r['sha256'] for r in FIXED['wheels']]
 pip_env=dict(PATH=prefix+'/bin:/usr/bin:/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8',HOME=base+'/home',TMPDIR=base+'/tmp',PIP_CONFIG_FILE='/dev/null',PYTHONHASHSEED='0')
 need(actual['pip_install']['argv']==pip_args and actual['pip_install']['env']==pip_env
      and actual['pip_install']['timeout_seconds']==FIXED['limits']['pip_seconds'],'actual eleven-URL targeted pip execution')
 smoke_args=[report['python']['path'],'-I','-S','-B',base+'/STDLIB_ONLY_SMOKE.py','--site-packages',site,'--output',base+'/stdlib-smoke']
 need(actual['stdlib_smoke']['argv']==smoke_args and actual['stdlib_smoke']['env']==dict(PATH='/usr/bin:/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8')
      and actual['stdlib_smoke']['timeout_seconds']==FIXED['limits']['stdlib_smoke_seconds'],'actual original smoke declaration')
 need(whole(dict(path=base+'/STDLIB_ONLY_SMOKE.py',**{k:FIXED['stdlib_smoke'][k] for k in ('bytes','sha256')}))==whole(FIXED['stdlib_smoke']),'original smoke entire bytes')
 need(proof['actual_child_declarations']==report['declared_children'] and proof['actual_processes']==dict(pip=actual['pip_install'],stdlib=actual['stdlib_smoke']),'all complete process facts equal proof')
 return actual

def environment_structure(whole,report,proof):
 base=FIXED['output'];prefix=base+'/prefix';site=prefix+'/lib/python3.12/site-packages'
 need(report['schema']=='r54.smallint-classify.fresh-reference-environment.actual.v1'
      and report['status']=='PASS_COMPLETE_FIXED_REFERENCE_ENVIRONMENT_PREPARATION_ONLY','actual full environment preparation')
 exact={'prefix':prefix,'site_packages':site,'source_python':FIXED['source_python'],'original_wheels':11,'installed_distributions':12,
        'original_runtime_entirely_copied_and_unchanged':True,'full_wheel_CRC_SHA_and_member_census':True,
        'complete_immutable_Torch_members':12567,'complete_immutable_Torch_bytes':751277549,
        'original_installed_mode_expression':'original_zip_mode & ~0o022','fresh_actual_official_HTTPS_pip_install':True,
        'complete_installed_RECORDs_verified':11,'original_stdlib_modules':37,'resources':FIXED['limits'],
        'Torch_imported':False,'Torch_operations_executed':0,'Hepta_native_executed':False,
        'actual_reference_qualification':None,'native_qualification':None,
        'original_classify_installation_checks_unchanged':True,'subsequent_actual_reference_required':True}
 for k,v in exact.items():need(type(report[k]) is type(v) and report[k]==v,'unchanged production environment field: '+k)
 need(0<report['elapsed_seconds']<FIXED['limits']['alarm_seconds'],'actual environment within original alarm')
 need(report['python']==dict(path=prefix+'/bin/python3.12',**{k:FIXED['source_python'][k] for k in ('bytes','sha256')}),'exact copied Python')
 torch=next(r for r in FIXED['wheels'] if r['name']=='torch')
 need(report['wheel']==dict(path=base+'/archives/'+torch['filename'],**{k:torch[k] for k in ('bytes','sha256')}),'exact newly downloaded original Torch wheel')
 need(report['pip_report']['path']==base+'/fresh-pip-install.json' and report['complete_proof']['path']==base+'/COMPLETE_ENVIRONMENT_PROOF.json.zlib'
      and report['stdlib_report']['path']==base+'/stdlib-smoke/REPORT.json','actual fresh environment evidence paths')
 whole(report['python']);whole(FIXED['source_python'])
 source=proof['source_before'];installed=proof['complete_prefix_before']
 need(source==proof['source_after'] and installed==proof['complete_prefix_after'],'entire source and installed prefix final invariance')
 source_projection=projection(source);copied_projection=projection(proof['copied_runtime']);installed_projection=projection(installed)
 need(source['root']==FIXED['source_prefix'] and proof['copied_runtime']['root']==installed['root']==prefix
      and source_projection==copied_projection,'complete original source copied into independent prefix')
 for name,value in source_projection.items():need(installed_projection[name]==value,'all original runtime members preserved: '+name)
 marker='lib/python3.12/EXTERNALLY-MANAGED'
 need(marker in source_projection and source_projection[marker]['kind']=='regular'
      and installed_projection[marker]==source_projection[marker],'managed marker remains original bytes and mode')
 need(report['original_runtime_entries']==source['entries'] and report['original_runtime_bytes']==source['bytes'],'complete source census matches report')
 pip_raw=whole(report['pip_report']);pip_value=verify_fresh_pip_report(pip_raw,FIXED['wheels'])
 need(proof['fresh_pip_report']==pip_value,'whole actual pip report equals complete proof')
 expected={normalize_name(r['name']):r['version'] for r in FIXED['wheels']};expected['pip']=FIXED['pip_version']
 metadata=proof['installed_distribution_metadata'];need({k:r['version'] for k,r in metadata.items()}==expected,'all and only twelve installed distributions')
 need(proof['immutable_torch_before']==proof['immutable_torch_after'],'entire immutable Torch before and after')
 immutable=proof['immutable_torch_after'];need(immutable['files']==12567 and immutable['bytes']==751277549
      and len(immutable['members'])==12567,'complete original Torch member population')
 downloads=proof['downloads'];need(len(downloads)==11 and {r['name'] for r in downloads}=={r['name'] for r in FIXED['wheels']},'all eleven actual download records')
 archives={}
 for d in downloads:
  wanted=next(r for r in FIXED['wheels'] if r['name']==d['name']);archive=dict(path=base+'/archives/'+wanted['filename'],**{k:wanted[k] for k in ('bytes','sha256')})
  need(d['archive']==archive and d['requested_url']==d['response_url']==wanted['url'] and d['response_status']==200
       and d['actual_fresh_download'] is True and d['actual_stable_file']['content']=={k:wanted[k] for k in ('bytes','sha256')},'entire exact official archive origin and identity')
  members=d['complete_zip']['members'];need(d['complete_zip']['count']==len(members)
       and len({r['name'] for r in members})==len(members),'complete unique wheel census')
  archives[d['name']]={r['name']:r for r in members};whole(archive)
 anchor=json.loads(whole(FIXED['wheel_anchor']));need(anchor['member_count']==len(anchor['members'])==13337
      and anchor['file_count']==12568 and anchor['directory_count']==769 and len(anchor['shared_libraries'])==12,'entire original independent wheel anchor')
 need(anchor['wheel']['url']==torch['url'] and anchor['wheel']['sha256']==torch['sha256'] and anchor['wheel']['bytes']==torch['bytes'],'original anchor wheel matches real new download')
 zip_members=archives['torch'];need(zip_members.keys()==anchor['members'].keys(),'every original wheel member remains')
 for name,wanted in anchor['members'].items():
  observed=zip_members[name];need(observed['kind']==wanted['kind'] and observed['mode']==wanted['mode'],'original wheel member kind and mode')
  if wanted['kind']=='file':
   need({k:observed[k] for k in ('bytes','sha256')}=={k:wanted[k] for k in ('bytes','sha256')},'complete immutable wheel content')
   if name==anchor['captured_core_members']['original-wheel-RECORD']:continue
   r=immutable['members'][name];need(r['content']=={k:wanted[k] for k in ('bytes','sha256')}
        and stat.S_IMODE(r['physical']['mode'])==(wanted['mode']&~0o022),'complete installed original immutable Torch bytes and mode')
 records=proof['complete_installed_RECORDs'];need(set(records)==set(expected)-{'pip'},'all eleven complete RECORD proofs')
 all_new=set()
 for name,r in records.items():
  directory=metadata[name]['directory'];need(str(PurePosixPath(directory).parent)==site,'installed metadata is in exact target scheme')
  record_path=directory+'/RECORD';need(r['record']['path']==record_path,'actual installed RECORD path')
  raw=whole(dict(path=record_path,**r['record']['content']));rows=list(csv.reader(io.StringIO(raw.decode('utf-8'))))
  need(len(rows)==len(r['entries']) and len({x[0] for x in rows})==len(rows),'entire installed RECORD rows')
  self_entries=0
  for columns,item in zip(rows,r['entries']):
   need(len(columns)==3 and columns[0]==item['relative'],'RECORD original row order and spelling')
   resolved=posixpath.normpath(site+'/'+columns[0]);need(resolved==item['actual_path'] and resolved.startswith(prefix+'/'),'RECORD actual target in exact copied prefix')
   if resolved==record_path:need(columns[1:]==['',''],'RECORD self row');self_entries+=1
   else:
    digest=base64.urlsafe_b64encode(bytes.fromhex(item['content']['sha256'])).rstrip(b'=').decode()
    need(columns[1]=='sha256='+digest and columns[2].isdecimal() and int(columns[2])==item['content']['bytes'],'RECORD full size and SHA match bound contents')
   relative=resolved[len(prefix)+1:];need(installed_projection[relative]['content']==item['content'],'every RECORD target belongs to complete actual prefix')
   all_new.add(relative)
  need(self_entries==1,'one original complete RECORD self row')
  need(whole(dict(path=directory+'/INSTALLER',**r['installer']['content']))==b'pip\n','actual pip INSTALLER')
  direct=json.loads(whole(dict(path=directory+'/direct_url.json',**r['direct_url']['content'])))
  wanted=next(w for w in FIXED['wheels'] if normalize_name(w['name'])==name)
  need(direct==r['direct_url_value'] and direct['url']==wanted['url'] and direct['archive_info']['hashes']['sha256']==wanted['sha256'],'actual fresh direct HTTPS URL')
 new_files={name for name,r in installed_projection.items() if r['kind']=='regular' and name not in source_projection}
 need(new_files==all_new-set(source_projection),'every newly installed file covered by complete verified RECORD')
 fixed_inputs=proof['fixed_inputs'];need(set(fixed_inputs)=={'source_python','source_pip_metadata','historical_downloads','historical_environment_request','stdlib_smoke','wheel_anchor','comparison_installation'},'all seven original fixed inputs')
 for key,item in fixed_inputs.items():need(item['row']==FIXED[key] and pin(whole(FIXED[key]))==item['content'],'original fixed proof input: '+key)
 verify_declared_wheels(FIXED['wheels'],json.loads(whole(FIXED['historical_downloads'])),json.loads(whole(FIXED['historical_environment_request'])))
 smoke=json.loads(whole(report['stdlib_report']))
 need(smoke['status']=='PASS_RELOCATED_UV_STDLIB_ONLY' and smoke['prefix']==smoke['base_prefix']==prefix
      and len(smoke['imported_original37_module_names'])==37 and smoke['Torch_imported'] is False
      and smoke['Hepta_native_executed'] is False,'actual original unchanged thirty-seven-module smoke')
 need({normalize_name(x['name']):x['version'] for x in smoke['installed_distribution_metadata']}==expected,'actual smoke sees twelve exact distributions')
 for k in ('loaded_module_files','mapped_files','raw_maps'):whole(smoke[k])
 return dict(original12567_members_checked=12567,original11_RECORDs_checked=11,
             all_original_runtime_members_checked=len(source_projection),original37_smoke=report['stdlib_report'])

def derive(read,q):
 need(callable(read) and isinstance(q,dict) and set(q)=={'schema','environment_report','environment_receipts','output'},'closed pure environment binding request')
 need(q['schema']=='r54.smallint-classify.genuine-reference-binding.request.v1' and q['output']==K['output'],'fixed pure binding output identity')
 need(q['environment_report'] is not None and q['environment_receipts'] is not None,'genuine environment inputs are still unbound')
 report_row=row3(q['environment_report']);need(report_row==K['actual_environment_report'],'exact actual fresh environment report only')
 seen={};order=[]
 def whole(descriptor):
  row=row3(descriptor);key=row['path'];need(key not in seen or seen[key]==row,'consistent complete input identity')
  raw=read(row);need(type(raw) is bytes and pin(raw)=={k:row[k] for k in ('bytes','sha256')},'entire actual input bytes: '+key)
  if key not in seen:seen[key]=row;order.append(row)
  return raw
 report_raw=whole(report_row);report=json.loads(report_raw)
 proof_compressed=whole(report['complete_proof']);decoded,proof=compressed(proof_compressed,report['complete_proof']);decoded_pin=pin(decoded)
 del decoded,proof_compressed
 relation=actual_receipts(whole,report,report_row,q['environment_receipts'])
 relation.update(environment_structure(whole,report,proof));relation['actual_processes']=actual_processes(whole,report,proof);del proof
 installation_raw=whole(K['comparison_installation']);installation=json.loads(installation_raw)
 need(installation['status']=='PASS_COMPLETE_FROZEN_COMPARISON_INPUTS_AND_AST_ONLY' and installation['files']==K['comparison_files']
      and installation['complete_source_inputs']==88 and installation['original_files']==66 and len(installation['files'])==92
      and len(installation['python_AST_and_compile'])==73
      and (installation['original_cases'],installation['original_calls'],installation['added_cases'],installation['added_calls'])==(731,2193,1068,3204),'complete actual original comparison-source installation')
 for name,row in installation['files'].items():whole(row)
 output,output_rows,ready_row,emit=request_products(whole,report,installation)
 final=[]
 for row in order:
  raw=read(row);need(type(raw) is bytes and pin(raw)=={k:row[k] for k in ('bytes','sha256')},'complete final input readback: '+row['path']);final.append(row)
 need(final==order,'all original binding inputs finally unchanged')
 input_row=emit('COMPLETE_INPUT_READBACK.json',enc(dict(first=order,last=final,all_complete_bytes_equal=True,complete_input_count=len(order))))
 proof_row=emit('COMPLETE_ENVIRONMENT_BINDING_PROOF.json',enc(dict(schema='r54.smallint-classify.genuine-reference-binding.proof.v1',
      status='PASS_GENUINE_ENVIRONMENT_TO_UNCHANGED_REFERENCE_REQUESTS_ONLY',environment_relation=relation,
      complete_environment_decoded=decoded_pin,comparison_installation=K['comparison_installation'],complete92_source_files=K['comparison_files'],
      original_reference_template=K['original_reference_template'],whole_reference_inverse=output_rows['REQUEST_BINDING_WHOLE_INVERSE.json'],
      complete_inputs=input_row,ready=ready_row,reference_qualification=None,native_qualification=None)))
 emit('HANDOFF.json',enc(dict(status='READY_FOR_TWO_ORIGINAL_ACTUAL_REFERENCES_ONLY',ready=ready_row,proof=proof_row,
       launches=[output_rows['ORIGINAL731_LAUNCH.json'],output_rows['ADDITIONAL1068_LAUNCH.json']],
       populations=[dict(role='original731',cases=731,calls=2193),dict(role='additional1068',cases=1068,calls=3204)],
       source_files=92,original_files=66,complete_inputs=len(order),native_ready=False,
       reference_qualification=None,native_qualification=None)))
 need(len(output)==8,'exact complete binding output set')
 return output
