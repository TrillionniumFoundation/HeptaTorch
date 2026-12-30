import ast,base64,hashlib,json,os,pathlib,resource,signal,stat,sys,zlib
from pathlib import Path
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={}
REQUEST_PIN={'bytes': 545994, 'sha256': '5ecd8618da11df503a58b085db81d0cf395ffe8f4999a44c228eab897c943dd0'}
OUTPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-supervised65-controls-v1'
EXACT_FILES=json.loads('{"COMPLETE_CONTROLLER_INVERSE.json":{"bytes":62081,"git_blob":"2a8ba4e0779e34545a9b8899adc7ce623facede8","sha256":"1d4dc4743366e9819f6f426d786e7c5279468da2a8b5b8d67bd4bdd901f3d866"},"COMPOSITION_INDEX.json":{"bytes":20717,"git_blob":"db8e39a6bdbc32f94679ef457fab5986586cac87","sha256":"5810fb0569099a1f4c6aa9c0445ded306243ef478048d3ea98661ad27adda534"},"COMPOSITION_WHOLE_INVERSE.json":{"bytes":48350,"git_blob":"15945be84bb7a5b42eab774084e315c347740176","sha256":"ab7019bfc9232269f49d1501fc1e9f8ffdf67b95241aa17a073fbd8f723520d4"},"COPY112_MATERIALIZER_PACKET.json":{"bytes":667603,"git_blob":"744af37919b4829f301ed0464987082243be60ac","sha256":"5d66aee985bdb93474214c3100ab57b010bc240c3a626490852cbdbaa46a84b8"},"COPY112_SOURCE_BINDING.py":{"bytes":51618,"git_blob":"702f58c827ffd479e60a154004ab32da5730f152","sha256":"f82aafc0abb95ac74bb38fb216d5cc9d573654650d8cd7e0c2d9818a79b165b1"},"FROZEN_SOURCE_PREPARATION_PROOF.json":{"bytes":165215,"git_blob":"0931bcf54cd0f468def0e54908ca1559e36c7ed8","sha256":"58ed379e4720c8935c98d70ed877c3a0d5298ef9a7ace01cbc2eee4e9c49b239"},"H_SOURCE_START.raw.json":{"bytes":53576,"git_blob":"d9c430d5468ee8a715f7897616c21c4978122ff7","sha256":"9a62e9cd7c2e9559d7300fb4d186a83907fb200ac1324d933540c9b7d00e9700"},"H_SOURCE_STATUS.raw.json":{"bytes":730,"git_blob":"fcb404c239d2a28186bda164908c97aba7153f36","sha256":"6447a2e9bd0851928dd61e1cc1570e52783dec188cb1e8ed57ae35b80e5f2627"},"H_SOURCE_STREAMS.raw.json":{"bytes":2190,"git_blob":"f6cd6fb3b47285655d7f1a0a1372b86a90385c22","sha256":"3ae88822406240396377498127c9958c71f89dd8cbf90d94dc8865c720b4f0c7"},"LAUNCH.ready.json":{"bytes":12275,"git_blob":"8edda3e4770960956d39db31cbd6f9184a20c48d","sha256":"185d40dd52ea2ee900635c74903fca89b1231e45a92909b9a147cb0ff2c33545"},"LAUNCH_WHOLE_INVERSE.json":{"bytes":48719,"git_blob":"3e0b6a45425b5facba9940f0b949bb52288ac12c","sha256":"11510e00fdb6b90d08d2a059ee2d67bafd412a034fe14800b88f1e26973f5fba"},"MATERIALIZE_COPY112_SOURCE110.py":{"bytes":50089,"git_blob":"87fbe25e1b02a923722ffae65ae6b859e27b2abd","sha256":"6f31ca230945ec2ed093f60d6a8be6b474ed2fdab47e3fa355f0a49794e04730"},"ORIGINAL_PAGE_CURSOR_SUPERVISED65.py":{"bytes":19396,"git_blob":"1850459ed7a75bdda217f2930d40d0e46ca8741a","sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"PARENT_COMPLETE_CONTROLLER_INVERSE.json":{"bytes":55368,"git_blob":"5ec2e4edec3a51304863652174659672c197cec6","sha256":"a0acd34f97416d9f2e02ed9b56ae20315ace669c21a4de74ba820c0883c0d288"},"PARENT_SOURCE_BINDING.py":{"bytes":35063,"git_blob":"4eec5c64c840832ecc7e3fd2fe4542c9af72d4ff","sha256":"ee2892a425d33cfb103c41863b760c895d7157d74b0fd5c6b5a48ae9cba12fee"},"PARENT_SUPERVISED_ORIGINAL65.py":{"bytes":13037,"git_blob":"035767e5b0a5a05097f0fb6c6125472988ab92ef","sha256":"972214f4b83fc386016fdab20e07cc3b3c58fcbcd28ea6c79ae963f22ac32571"},"PREPARED_CONTRACT.json":{"bytes":13198,"git_blob":"50cedafebc3ff3b3283c6c627561e7e8a513193d","sha256":"ef371ab7d21ec860eacc64e51adf84ad597c38d7333d6f064ca5393d907501ce"},"REQUEST.ready.json":{"bytes":11046,"git_blob":"119b57528e787384bab29142d9796375175ba189","sha256":"24f2eb9f499e984d1c02fdd0b28271eb0103e3830bc778344700663f3051dbc3"},"REQUEST_WHOLE_INVERSE.json":{"bytes":45688,"git_blob":"4eee34434129de82a54644a6297cac369778468c","sha256":"d21cde19a2b51a3614dc9bcb30e17a359befcc9da01e93b9ce516c61ecbbb3e6"},"SOURCE_BINDING_WHOLE_INVERSE.json":{"bytes":109110,"git_blob":"23c69f57f07b354e054ed5888671925491bf5f16","sha256":"8050e543adaa0ade7404532fa050396b31d34279300fbe1dd892996d2450906e"},"SOURCE_HANDOFF.actual.json":{"bytes":1048,"git_blob":"88d2cbcfc963c3e526f1c074c783d1bc995d3d6f","sha256":"9755de39ad915783ad02bf38382ee630ed234e80a449b47bfa45578ac1a52708"},"SOURCE_INDEX.actual.json":{"bytes":41792,"git_blob":"87739bc220d5a12a648d86dd9dc7bb49931701ef","sha256":"6bac3c1eaab911c690550805a45702822568c954795c2b73c5764d978505c3ad"},"SOURCE_MATERIALIZATION_LAUNCH.json":{"bytes":799627,"git_blob":"b0aeeb3511f09edfa030b7c1f473272b5f3dc83b","sha256":"804b7ffcdf231988f1de903a0c2e73edd6370968738cc330f6fe3ab28d958517"},"SOURCE_REPORT.actual.json":{"bytes":441929,"git_blob":"57cbf336206f7067918515d70175d5363b674a0a","sha256":"e9ed3e351a30405762278cb100cded8cb53a177531074b01c4c6f728434d2200"},"SUPERVISED65_COPY112_WHOLE_INVERSE.json":{"bytes":34603,"git_blob":"50c567d8d3e0057301afbd19134364c849681c2f","sha256":"a85757c1f8718adb640799880eccf27aad59202dee40c6ded527260ba3c6954a"},"SUPERVISED_ORIGINAL65.py":{"bytes":13297,"git_blob":"fc9ea374caa1b2d79de75c6315d732ec7056b747","sha256":"67acf6a7d231d88eb081d135a98278f8423cbaed27561f89b237ef69264507ba"},"TOOL_AUTHORITY.py":{"bytes":33024,"git_blob":"ea27f1d41e29b16c70b3a4370232e7bdf876cd68","sha256":"fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422"}}')
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
def alarm(signum,frame):raise TimeoutError('bounded exact probe input installation')
signal.signal(signal.SIGALRM,alarm);signal.alarm(30)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())


def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b


def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))


def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}


def finish_watch():
 for p,v in list(watch.items()):read(p,v)

def allowed_path(value):
 p=pathlib.Path(os.fsdecode(value));need(p.is_absolute() and '..' not in p.parts and p.resolve(strict=False).is_relative_to(out),'write remains in independent binding output')


def audit(event,args):
 if event=='subprocess.Popen' or event in ('os.system','os.fork','os.forkpty') or event.startswith(('os.exec','os.spawn','socket.connect')):
  raise ValueError('pure binding forbids process and network: '+event)
 if event=='import' and (args[0]=='torch' or str(args[0]).startswith('torch.')):raise ValueError('pure binding does not import Torch')
 if event=='open':
  p,mode,flags=args;writing=isinstance(mode,str) and any(c in mode for c in 'wax+') or isinstance(flags,int) and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if writing:
   need(phase=='publish' and not isinstance(p,int),'only complete create-only publication');allowed_path(p)
 if event in ('os.mkdir','os.chmod','os.remove','os.rmdir','os.rename','os.link','os.symlink'):
  need(phase=='publish' and event in ('os.mkdir','os.chmod'),'only exact fresh output creation');allowed_path(args[0])

def inverse_whole(inv):
 before=inv['before']['whole_utf8'].encode();after=inv['after']['whole_utf8'].encode()
 need(pin(before)=={k:inv['before'][k]for k in('bytes','sha256')}and pin(after)=={k:inv['after'][k]for k in('bytes','sha256')},'whole inverse endpoints')
 value=before
 for e in inv['steps']:
  at,old,new=e['offset'],e['removed'].encode(),e['inserted'].encode()
  need(pin(value)==e['before']and value[at:at+len(old)]==old,'exact original inverse before and range')
  value=value[:at]+new+value[at+len(old):];need(pin(value)==e['after'],'complete inverse intermediate')
 need(value==after,'complete forward result')
 for e in reversed(inv['steps']):
  at,old,new=e['offset'],e['removed'].encode(),e['inserted'].encode()
  need(value[at:at+len(new)]==new,'complete reverse replacement range');value=value[:at]+old+value[at+len(new):]
 need(value==before,'whole original source restored')
 return before,after

def decode_payload(q):
 need(set(q)=={'schema','root','package','resources'},'closed copy112 original65 installation request')
 need(q['schema']=='r54.copy112-autograd.supervised65-create-only-installation.v1'and q['root']==OUTPUT_ROOT,'fixed independent copy112 original65 controls root')
 need(q['resources']==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19),'original installation resources')
 envelope=q['package'];need(set(envelope)=={'compressed','decoded','data_base64'},'closed complete payload')
 compressed=base64.b64decode(envelope['data_base64'],validate=True)
 need(base64.b64encode(compressed).decode()==envelope['data_base64']and pin(compressed)==envelope['compressed']and len(compressed)<=1048576,'full bounded canonical compressed payload')
 z=zlib.decompressobj();raw=z.decompress(compressed,16<<20);need(not z.unconsumed_tail,'original16MiB decoded bound');raw+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==envelope['decoded'],'one complete zlib stream and exact EOF')
 need(raw.decode().encode()==raw,'full UTF8 payload');data=json.loads(raw);need(enc(data)==raw,'canonical complete JSON without duplicate keys')
 need(set(data)=={'schema','files'}and data['schema']=='r54.copy112-autograd.supervised65-exact-controls.v1'and set(data['files'])==set(EXACT_FILES)and len(data['files'])==27,'all27 closed control and actual-evidence files')
 files={}
 for name,entry in data['files'].items():
  n=pathlib.PurePosixPath(name);need(str(n)==name and not n.is_absolute()and '..'not in n.parts and '\\'not in name,'canonical relative member')
  need(set(entry)=={'bytes','sha256','whole_utf8'},'complete control record');b=entry['whole_utf8'].encode()
  need(pin(b)=={k:entry[k]for k in('bytes','sha256')}=={k:EXACT_FILES[name][k]for k in('bytes','sha256')},'whole exact control '+name)
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==EXACT_FILES[name]['git_blob'],'complete Git blob '+name);files[name]=b
 return files

def check_control_relations(files):
 request=json.loads(files['REQUEST.ready.json']);launch=json.loads(files['LAUNCH.ready.json'])
 need(request['ready']is True and request['schema']=='r54.copy112-autograd.complete110.supervised-original65-request.v1'and request['resource']==dict(timeout_seconds=600,memory_max_bytes=4<<30),'whole original65 ready and resources')
 need(request['output']==str(Path(OUTPUT_ROOT).with_name(Path(OUTPUT_ROOT).name.replace('-controls-','-actual-',1)))and request['qualification']is None and request['full_SOURCE_admission']is None,'fresh separate65 output without qualification')
 need(launch['args']==['-I','-S','-B',OUTPUT_ROOT+'/SUPERVISED_ORIGINAL65.py']and launch['stdin'].encode()==files['REQUEST.ready.json']and launch['timeout_seconds']==600 and launch['memory_max_bytes']==4<<30 and launch['nice']==0 and launch['env']=={}and launch['host']=='ai395'and launch['executable']=='/usr/bin/python3','whole original65 launch')
 need(launch['idempotency_key']=='r54-copy112-autograd-supervised-original65-v1'and launch['cwd']=='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1','one fresh cold identity and original working directory')
 need('cpu_quota_percent'not in launch and 'cpu_quota'not in launch,'original no-quota declaration')
 original=files['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'];current=files['SUPERVISED_ORIGINAL65.py'];inv=json.loads(files['COMPLETE_CONTROLLER_INVERSE.json'])
 need(pin(original)==dict(bytes=19396,sha256='fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b')and inv['before']==pin(original)and inv['after']==pin(current)and len(inv['edits'])==61,'all61 complete original controller edits')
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
 for inv_name,before_name,after_name in [('SOURCE_BINDING_WHOLE_INVERSE.json','PARENT_SOURCE_BINDING.py','COPY112_SOURCE_BINDING.py'),('SUPERVISED65_COPY112_WHOLE_INVERSE.json','PARENT_SUPERVISED_ORIGINAL65.py','SUPERVISED_ORIGINAL65.py')]:
  a,b=inverse_whole(json.loads(files[inv_name]));need(a==files[before_name]and b==files[after_name],'both entire installed inverse endpoints')
 need(files['COPY112_SOURCE_BINDING.py'].startswith(files['PARENT_SOURCE_BINDING.py'])and pin(files['PARENT_SOURCE_BINDING.py'])==dict(bytes=35063,sha256='ee2892a425d33cfb103c41863b760c895d7157d74b0fd5c6b5a48ae9cba12fee'),'complete original three-parent verifier byte prefix retained')
 need(pin(files['TOOL_AUTHORITY.py'])==dict(bytes=33024,sha256='fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422'),'entire current linker and startup authority unchanged')
 parent_inv=json.loads(files['PARENT_COMPLETE_CONTROLLER_INVERSE.json'])
 need(parent_inv['before']==pin(original)and parent_inv['after']==pin(files['PARENT_SUPERVISED_ORIGINAL65.py'])and len(parent_inv['edits'])==50 and parent_inv['edits']==inv['edits'][:50],'entire original50 controller edit records retained')
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');syntax[name]=pin(b)
 scope={'__name__':'_complete_copy112_source_binding','__file__':OUTPUT_ROOT+'/COPY112_SOURCE_BINDING.py'}
 exec(compile(files['COPY112_SOURCE_BINDING.py'],scope['__file__'],'exec',dont_inherit=True,optimize=0),scope)
 need(type(scope['COPY112_FROZEN'])is dict and {k:request[k]for k in scope['COPY112_FROZEN']}==scope['COPY112_FROZEN'],'entire current source and genuine execution fixed request')
 for key,name in [('source_binding','COPY112_SOURCE_BINDING.py'),('tool_authority_module','TOOL_AUTHORITY.py'),('materializer','MATERIALIZE_COPY112_SOURCE110.py'),('materializer_packet','COPY112_MATERIALIZER_PACKET.json'),('composition_inverse','COMPOSITION_WHOLE_INVERSE.json'),('controller_adaptation','COMPLETE_CONTROLLER_INVERSE.json'),('original_controller','ORIGINAL_PAGE_CURSOR_SUPERVISED65.py')]:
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
 prior=json.loads(take(source_scope['LOGICAL_NOT_FROZEN']['source_index']));need(len(index)==len(origin)==len(prior)==16,'all original complete index fields')
 need(index['limits']==origin['limits']==prior['limits']==request['limits']and len(request['limits'])==14,'complete original limit set')
 need({k:index[k]for k in request['expected_source_counts']}==request['expected_source_counts']==dict(functions=4470,blocks=44423,instructions=211711,external_calls=26562,unit_count=64),'complete current population')
 complete=[];flat_files={}
 for g,d,count in [('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)]:
  need(len(index[g])==count and index[g]==origin[g]and set(index[g])==set(prior[g]),'complete current and prior110 member lists')
  for name,e in sorted(index[g].items()):
   b=take(e);old=take(prior[g][name]);complete.append(dict(group=g,name=name,before=prior[g][name],after=e,whole_equal=b==old));flat_files[d+'/'+name]=pin(b)
 D={'__name__':'_exact_copy112_derivation_for_metadata','__file__':request['materializer']['path']};exec(compile(files['MATERIALIZE_COPY112_SOURCE110.py'],D['__file__'],'exec',dont_inherit=True,optimize=0),D)
 expected_changes=sorted(('source82',n.removeprefix('source82/'))for n in D['FROZEN']['changed_members'])
 need([(r['group'],r['name'])for r in complete if not r['whole_equal']]==expected_changes and len(expected_changes)==6,'exactly six changed source members;104 whole-byte equal')
 flat=json.loads(files['COMPOSITION_INDEX.json']);need(flat['files']==flat_files and flat['source_relation']==request['complete_source_custody']and flat['limits']==request['limits']and len(flat_files)==110,'all110 genuine flat composition members')
 need(pin(files['COPY112_MATERIALIZER_PACKET.json'])==D['PACKET_PIN'],'full original materializer packet')
 need(take(request['composition_index'])==files['COMPOSITION_INDEX.json'],'entire actual source composition equals installed review copy')
 old_flat=take(source_scope['LOGICAL_NOT_FROZEN']['composition_index']);need(json.loads(files['COMPOSITION_WHOLE_INVERSE.json'])==D['metadata_inverse'](old_flat,files['COMPOSITION_INDEX.json']),'whole110 flat data inverse')
 actual_raw=take(request['source_preparation_report']);handoff_raw=take(request['source_preparation_handoff'])
 need(actual_raw==files['SOURCE_REPORT.actual.json']and handoff_raw==files['SOURCE_HANDOFF.actual.json'],'whole genuine source report and handoff match bound copies')
 actual=json.loads(actual_raw);handoff=json.loads(handoff_raw);proof=json.loads(files['FROZEN_SOURCE_PREPARATION_PROOF.json'])
 actual_rows={n:dict(path=D['FROZEN']['output']+'/'+n,**e)for n,e in sorted(D['EXPECTED_OUTPUTS'].items())}
 source_scope['verify_actual_copy112_preparation'](actual,proof,actual_rows)
 need(actual['schema']=='r54.copy112-autograd.complete110-materialization-proof.v1'and actual['status']=='PASS_COMPLETE110_SOURCE_PREPARATION_ONLY'and actual['source_members']==110 and actual['changed_members']==6 and actual['unchanged_members']==104,'exact genuine copy112 preparation scope')
 need(actual['source_index']==request['source_index']and actual['origin_index']==request['origin_index']and actual['member_path_map']==request['member_path_map']and actual['derivation']==request['complete_source_custody'],'whole actual current endpoints')
 need(set(actual['output_rows'])==set(D['EXPECTED_OUTPUTS'])and len(actual['output_rows'])==121,'complete actual source output population')
 for name,e in actual['output_rows'].items():need(pin(take(e))==D['EXPECTED_OUTPUTS'][name],'all121 original output byte identities')
 need(handoff==dict(schema='r54.copy112-autograd.complete110-materialization-handoff.v1',status=actual['status'],report=request['source_preparation_report'],source_index=request['source_index'],continuation=actual['unbound_continuation'],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None),'entire actual handoff')
 execution=source_scope['verify_copy112_execution'](take,request,actual,files['MATERIALIZE_COPY112_SOURCE110.py'],files['COPY112_MATERIALIZER_PACKET.json'])
 need(execution['job_id']==request['actual_source_job'],'genuine actual source job identity')
 source=index['source82'];original_builder=take(source['tools/current_runtime/build.py']);original_inspector=take(source['tools/stack_budget/inspect_stack.py'])
 derived,builder_relation=scope['builder_relation'](take,request,original_builder,original_inspector)
 need(derived==take(request['derived_builder']),'physical executed builder same complete bytes at original authority-fixed path')
 source_fact=dict(schema='r54.copy112-autograd.installation-source-identity.v1',current_index=request['source_index'],prior_index=source_scope['LOGICAL_NOT_FROZEN']['source_index'],complete110_relations=complete,all121_actual_preparation_outputs_read=True,all345_original_actual_input_records_validated=True,genuine_materialization_execution=execution,changed_source_files=6,unchanged_source_and_client_files=104,all28_client_files_equal=True,complete_four_source_derivation_deferred_to_original65=True,native_execution=False,qualification=None)
 return files,syntax,authority,builder_relation,source_fact

need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'original isolated assertion-enabled installation')
qraw=sys.stdin.buffer.read(1048577);need(pin(qraw)==REQUEST_PIN,'whole frozen65 installation request');q=json.loads(qraw);need(enc(q)==qraw,'entire canonical request')
out=Path(OUTPUT_ROOT);phase='prepare';sys.addaudithook(audit)
need(out.is_absolute()and out.parent.is_dir()and out.parent.resolve(strict=True)==out.parent and not os.path.lexists(out),'new exact control directory only')
files,syntax,authority,builder_relation,source_fact=payload(q)
phase='publish';out.mkdir(mode=0o700);written={n:put(out/n,b)for n,b in sorted(files.items())}
for n,r in written.items():need(read(r['path'],r)==files[n],'whole27 installed output readback')
tree(out,{n:pin(b)for n,b in files.items()});finish_watch()
argv=Path('/proc/self/cmdline').read_bytes().split(b'\0');need(argv[-1]==b''and len(argv)==7 and argv[1:5]==[b'-I',b'-S',b'-B',b'-c'],'actual isolated installer invocation')
put(out/'INSTALLER.py',argv[5]);put(out/'INSTALL_REQUEST.json',qraw)
ap=put(out/'PRE_EXECUTION_TOOL_AUTHORITY.json',enc(authority));sp=put(out/'PRE_EXECUTION_SOURCE_IDENTITY.json',enc(source_fact))
report=dict(schema='r54.copy112-autograd.supervised65-installation.actual.v1',status='PASS_ACTUAL_COPY112_SOURCE_AND_LINKER_BOUND_ORIGINAL65_CONTROLS_ONLY',files=written,python_AST_and_compile=syntax,controller_inverse_steps=61,incremental_controller_inverse_steps=11,source_binding_append_steps=1,tool_authority_inverse_steps=0,tool_authority_whole_bytes_unchanged=True,builder_inverse_steps=1,whole_original_core_blocks=3,whole53_tool_outputs=True,all15_tool_inputs=True,actual_tool_authority=ap,source_identity=sp,executed_builder_relation=builder_relation,complete_inputs=watch,resources=q['resources'],native_processes_started=0,new_application_identity=None,numerical_qualification=None,SOURCE_qualification=None)
rp=put(out/'REPORT.json',enc(report));hp=put(out/'HANDOFF.json',enc(dict(status=report['status'],report=rp,ready_native_launch=written['LAUNCH.ready.json'],new_application_identity=None,numerical_qualification=None,SOURCE_qualification=None)))
need({p.relative_to(out).as_posix()for p in out.rglob('*')if p.is_file()}==set(files)|{'INSTALLER.py','INSTALL_REQUEST.json','PRE_EXECUTION_TOOL_AUTHORITY.json','PRE_EXECUTION_SOURCE_IDENTITY.json','REPORT.json','HANDOFF.json'},'closed33 physical output files')
finish_watch()
for p in(out,out.parent):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
signal.alarm(0)
print(json.dumps(dict(status=report['status'],report=rp,handoff=hp,files=len(written),python_AST=len(syntax),actual_tool_job=authority['job_id']),sort_keys=True),flush=True)
