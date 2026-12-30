import ast,base64,hashlib,json,os,pathlib,resource,signal,stat,sys,zlib
from pathlib import Path
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={}
REQUEST_PIN={'bytes': 263366, 'sha256': '2755540816fc86916a06d1fa14eac9e125c2e00282d677c47f8f1a61983e2fa9'}
OUTPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-supervised65-controls-v1'
EXACT_FILES=json.loads('{"BUILDER_WHOLE_INVERSE.json":{"bytes":40526,"git_blob":"33816721b2844b51240686e797d6d65f85026c4b","sha256":"fe0ce6e3b20fcf850897e63a8d759cefde5d815297717132e75789648f2f57da"},"COMPLETE_CONTROLLER_INVERSE.json":{"bytes":44712,"git_blob":"366cd3baf82f6519825063f782cb2c8e7579dab4","sha256":"16a9d561d4a3255e698a5d1bdf465697e4caca20e365e1f3c23430f6daebb33d"},"COMPOSITION_INDEX.json":{"bytes":20724,"git_blob":"99997a69193a702a6a48bd697702dc4fbcffdb3f","sha256":"b386d954d997bfed48793d3d9aec6dc8c9d6a681d918b5a5bbf23baca28168ca"},"COMPOSITION_WHOLE_INVERSE.json":{"bytes":45923,"git_blob":"08ef43884a0292833a4b48e6197f53ae226c0a40","sha256":"c702b9a265a7c367dba34dde2e7caa28167c359163f184f6d0b69eedbb56b2a3"},"H_LINKER_START.raw.json":{"bytes":1631,"git_blob":"102b685f466b4ae9f3ec6677fb5bb329f77dacc6","sha256":"5daa3aa2d16c06561c47660a06e8616b9967c4d8bc27cd33511e82a4f763050f"},"H_LINKER_STATUS.raw.json":{"bytes":730,"git_blob":"1d04c496955ab6299632cbd60de90bea6809bafb","sha256":"a93060d14c3e181c66b9b751a73bbc6aebcd3678a94f088fe20958eecb207ff8"},"H_LINKER_STREAMS.raw.json":{"bytes":2315,"git_blob":"9498e9279d2391d192700a1289e722743d823173","sha256":"c171ae6d25a50c979d92fa9785b755615b7173c5604b3381554af48f40ffc95d"},"LAUNCH.ready.json":{"bytes":11993,"git_blob":"bc80b725c7cdbaed4f7131b7e947fa878393218a","sha256":"5c95d82e1768c8855819f637ff3a5ba0b621f53c4b1444cf138ad7c10b381e0b"},"LAUNCH_WHOLE_INVERSE.json":{"bytes":46248,"git_blob":"a08c986f7aaea48f24b6e82ec939f36a0b963efb","sha256":"8b3c93c432d12a55ec85f8989cc48caa52fd1f8872ee2c2079a282c40bd61b26"},"MATERIALIZE_UNIFIED_SOURCE110.py":{"bytes":43510,"git_blob":"3c22ddf76f597f9bba30ccb531477715a0dfd2fd","sha256":"009ec7d0728c55768dbdc9e997fc6a38e633ca86b8a905cf0b8d17bddba4712f"},"ORIGINAL_NUMERIC_SOURCE_BINDING.py":{"bytes":10216,"git_blob":"56598833b0f2e155a2e45544209774c0ad193854","sha256":"6eb55fa28e6784667bd40b35cf80b3c8a979a45829e1e23934a749d8a377fe2a"},"ORIGINAL_PAGE_CURSOR_SUPERVISED65.py":{"bytes":19396,"git_blob":"1850459ed7a75bdda217f2930d40d0e46ca8741a","sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"ORIGINAL_TOOL_AUTHORITY.py":{"bytes":20481,"git_blob":"867012d2f21465e6c54f2b4785eb1ad73d93d16c","sha256":"1971fbc54ae766746193185804252348595e5598c5c066f96250361e63b88148"},"PARENT_PAGE_STACK_SUPERVISED65.py":{"bytes":13096,"git_blob":"4e1874ff54482ad5855a00add65af307d89a4008","sha256":"a81d8a097ac8ff2a813cc18872af33b68647640c5ae72887e26ac0bb3eb0dbf9"},"PREPARED_CONTRACT.json":{"bytes":8302,"git_blob":"1db1a15255e70b7f94f4ed28fedc3468081bc203","sha256":"fda1e52921643d6c637bcbeb535dc2385fb4723603b4f3da36071f72b3819bfa"},"REQUEST.ready.json":{"bytes":10787,"git_blob":"92dfec3bc06ff67e04b7d5f54baa0b651b320c59","sha256":"da34a606ee0724252f101ad4786cdcdca158af1ce89e7d8dd42734fab8aea106"},"REQUEST_WHOLE_INVERSE.json":{"bytes":43294,"git_blob":"35d5c85bc536d61aacd76ff16e1d2a1909051afb","sha256":"acca10585cd3c23660d58a6e02a9040f0853ac14014e497e22de1af9edf6bc82"},"SOURCE_BINDING_WHOLE_INVERSE.json":{"bytes":47393,"git_blob":"dc09940f974a159434c49e51a14640ddd581a2e8","sha256":"a799c9c1c4f601375fdbe7e09dfb0f0728a2d2fc03579e019338c3e29cf59226"},"SUPERVISED65_UNIFIED_WHOLE_INVERSE.json":{"bytes":34757,"git_blob":"d577c3481ce1b9ee2defb5e61974687385bf32a1","sha256":"7cea5451ba1c171f0a1d53d28f1686141b8e0ff358ca4c3592a6b0be13d57dcd"},"SUPERVISED_ORIGINAL65.py":{"bytes":13782,"git_blob":"82cd2ca28bb493524fa9d4d9f2ce0c962031ec51","sha256":"9acc460256f681b1eb27676928c5a643a40b2542192addb9fdddaf9d77a52cf2"},"TOOL_AUTHORITY.py":{"bytes":27481,"git_blob":"cba74626740f73de5228f8199739d68c9b810907","sha256":"eed5e48eea3d8bb5e6ebfb7c0457190186f4338eab0c32a783ef84adce11d84a"},"TOOL_AUTHORITY_WHOLE_INVERSE.json":{"bytes":57244,"git_blob":"f3a1aaf007eeb35a23653dd8e04ac0a786e5a172","sha256":"71154380a4b2fb7ec123e3208b39417d0d9d64fa2e4216010927742526931d6d"},"UNIFIED_MATERIALIZER_PACKET.json":{"bytes":447554,"git_blob":"3a37fda5d8edef51e914af3d4fc3da227b3204c7","sha256":"5d099bfa75dfab18d04f12b40db0d7f530aac438534a80b02e009a3a5b1f85c7"},"UNIFIED_SOURCE_BINDING.py":{"bytes":22110,"git_blob":"3e2eab21e0f70ec3a75aa7e660900592a968e20a","sha256":"d568377db8819a2225306d528ffcf8e9d6bffbf7d3c1d80a21f88069ac12877f"},"tools/current_runtime/build.py":{"bytes":18797,"git_blob":"38b77ef16562feffe6a15101eddd538c783c66a7","sha256":"1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717"},"tools/stack_budget/inspect_stack.py":{"bytes":4962,"git_blob":"1212da145674c3dd3f2afcd319d02a38b5cf9bc6","sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"}}')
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
 need(set(q)=={'schema','root','package','resources'},'closed unified65 installation request')
 need(q['schema']=='r54.unified-page-stack.supervised65-create-only-installation.v1'and q['root']==OUTPUT_ROOT,'fixed independent unified65 controls root')
 need(q['resources']==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19),'original installation resources')
 envelope=q['package'];need(set(envelope)=={'compressed','decoded','data_base64'},'closed complete payload')
 compressed=base64.b64decode(envelope['data_base64'],validate=True)
 need(base64.b64encode(compressed).decode()==envelope['data_base64']and pin(compressed)==envelope['compressed']and len(compressed)<=1048576,'full bounded canonical compressed payload')
 z=zlib.decompressobj();raw=z.decompress(compressed,16<<20);need(not z.unconsumed_tail,'original16MiB decoded bound');raw+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==envelope['decoded'],'one complete zlib stream and exact EOF')
 need(raw.decode().encode()==raw,'full UTF8 payload');data=json.loads(raw);need(enc(data)==raw,'canonical complete JSON without duplicate keys')
 need(set(data)=={'schema','files'}and data['schema']=='r54.unified-page-stack.supervised65-exact-controls.v1'and set(data['files'])==set(EXACT_FILES)and len(data['files'])==26,'all26 closed control files')
 files={}
 for name,entry in data['files'].items():
  n=pathlib.PurePosixPath(name);need(str(n)==name and not n.is_absolute()and '..'not in n.parts and '\\'not in name,'canonical relative member')
  need(set(entry)=={'bytes','sha256','whole_utf8'},'complete control record');b=entry['whole_utf8'].encode()
  need(pin(b)=={k:entry[k]for k in('bytes','sha256')}=={k:EXACT_FILES[name][k]for k in('bytes','sha256')},'whole exact control '+name)
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==EXACT_FILES[name]['git_blob'],'complete Git blob '+name);files[name]=b
 return files

def check_control_relations(files):
 request=json.loads(files['REQUEST.ready.json']);launch=json.loads(files['LAUNCH.ready.json'])
 need(request['ready']is True and request['schema']=='r54.unified-page-stack.complete110.supervised-original65-request.v1'and request['resource']==dict(timeout_seconds=600,memory_max_bytes=4<<30),'whole original65 ready and resources')
 need(request['output']==str(Path(OUTPUT_ROOT).with_name(Path(OUTPUT_ROOT).name.replace('-controls-','-actual-',1)))and request['qualification']is None and request['full_SOURCE_admission']is None,'fresh separate65 output without qualification')
 need(launch['args']==['-I','-S','-B',OUTPUT_ROOT+'/SUPERVISED_ORIGINAL65.py']and launch['stdin'].encode()==files['REQUEST.ready.json']and launch['timeout_seconds']==600 and launch['memory_max_bytes']==4<<30 and launch['nice']==0 and launch['env']=={}and launch['host']=='ai395'and launch['executable']=='/usr/bin/python3','whole original65 launch')
 need('cpu_quota_percent'not in launch and 'cpu_quota'not in launch,'original no-quota declaration')
 original=files['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'];current=files['SUPERVISED_ORIGINAL65.py'];inv=json.loads(files['COMPLETE_CONTROLLER_INVERSE.json'])
 need(pin(original)==dict(bytes=19396,sha256='fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b')and inv['before']==pin(original)and inv['after']==pin(current)and len(inv['edits'])==36,'all36 complete original controller edits')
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
 for inv_name,before_name,after_name in [('SOURCE_BINDING_WHOLE_INVERSE.json','ORIGINAL_NUMERIC_SOURCE_BINDING.py','UNIFIED_SOURCE_BINDING.py'),('TOOL_AUTHORITY_WHOLE_INVERSE.json','ORIGINAL_TOOL_AUTHORITY.py','TOOL_AUTHORITY.py'),('SUPERVISED65_UNIFIED_WHOLE_INVERSE.json','PARENT_PAGE_STACK_SUPERVISED65.py','SUPERVISED_ORIGINAL65.py')]:
  a,b=inverse_whole(json.loads(files[inv_name]));need(a==files[before_name]and b==files[after_name],'both entire installed inverse endpoints')
 need(files['UNIFIED_SOURCE_BINDING.py'].startswith(files['ORIGINAL_NUMERIC_SOURCE_BINDING.py'])and len(files['ORIGINAL_NUMERIC_SOURCE_BINDING.py'])==10216,'complete original numeric verifier byte prefix retained')
 need(inv['edits'][:26][-1]['output']==pin(files['PARENT_PAGE_STACK_SUPERVISED65.py']),'original26 edits retained at exact checkpoint')
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');syntax[name]=pin(b)
 scope={'__name__':'_complete_unified_source_binding','__file__':OUTPUT_ROOT+'/UNIFIED_SOURCE_BINDING.py'}
 exec(compile(files['UNIFIED_SOURCE_BINDING.py'],scope['__file__'],'exec',dont_inherit=True,optimize=0),scope)
 need({k:request[k]for k in scope['UNIFIED_FROZEN']}==scope['UNIFIED_FROZEN'],'entire unified source fixed request')
 for key,name in [('source_binding','UNIFIED_SOURCE_BINDING.py'),('tool_authority_module','TOOL_AUTHORITY.py'),('materializer','MATERIALIZE_UNIFIED_SOURCE110.py'),('materializer_packet','UNIFIED_MATERIALIZER_PACKET.json'),('composition_index','COMPOSITION_INDEX.json'),('composition_inverse','COMPOSITION_WHOLE_INVERSE.json'),('controller_adaptation','COMPLETE_CONTROLLER_INVERSE.json')]:
  need(request[key]==dict(path=OUTPUT_ROOT+'/'+name,**pin(files[name])),'exact physical installed binding '+key)
 return request,syntax,scope

def payload(q):
 files=decode_payload(q);request,syntax,source_scope=check_control_relations(files)
 def take(row):
  prefix=OUTPUT_ROOT+'/'
  if row['path'].startswith(prefix):
   name=row['path'][len(prefix):];need(name in files and pin(files[name])=={k:row[k]for k in('bytes','sha256')},'exact pending installed row');return files[name]
  return read(row['path'],row)
 scope={'__name__':'_complete_new_tool_authority','__file__':OUTPUT_ROOT+'/TOOL_AUTHORITY.py'}
 exec(compile(files['TOOL_AUTHORITY.py'],scope['__file__'],'exec',dont_inherit=True,optimize=0),scope)
 authority=scope['verify'](take,request['tool_authority']);need(request['linker']==authority['candidate'],'real candidate path and identity')
 need(request['previous_page_stack']==scope['PREVIOUS_PAGE_STACK'],'exact original da4398 comparison declaration')
 index=json.loads(take(request['source_index']));origin=json.loads(take(request['origin_index']));mapping=json.loads(take(request['member_path_map']))
 prior=json.loads(take(source_scope['FROZEN']['source_index']));need(len(index)==len(origin)==len(prior)==16,'all original complete index fields')
 need(index['limits']==origin['limits']==prior['limits']==request['limits']and len(request['limits'])==14,'complete original limit set')
 need({k:index[k]for k in request['expected_source_counts']}==request['expected_source_counts'],'complete current population')
 complete=[];flat_files={}
 for g,d,count in [('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)]:
  need(len(index[g])==count and index[g]==origin[g]and set(index[g])==set(prior[g]),'complete current and prior110 member lists')
  for name,e in sorted(index[g].items()):
   b=take(e);old=take(prior[g][name]);complete.append(dict(group=g,name=name,before=prior[g][name],after=e,whole_equal=b==old));flat_files[d+'/'+name]=pin(b)
 need([(r['group'],r['name'])for r in complete if not r['whole_equal']]==[('client14','heptatorch/_tensor.py')],'exactly one changed matching member;109 whole-byte equal')
 flat=json.loads(files['COMPOSITION_INDEX.json']);need(flat['files']==flat_files and flat['source_relation']==request['complete_source_custody']and flat['limits']==request['limits']and len(flat_files)==110,'all110 genuine flat composition members')
 D={'__name__':'_original_unified_derivation_for_metadata','__file__':request['materializer']['path']};exec(compile(files['MATERIALIZE_UNIFIED_SOURCE110.py'],D['__file__'],'exec',dont_inherit=True,optimize=0),D)
 need(pin(files['UNIFIED_MATERIALIZER_PACKET.json'])==D['PACKET_PIN'],'full original materializer packet')
 old_flat=take(source_scope['FROZEN']['composition_index']);need(json.loads(files['COMPOSITION_WHOLE_INVERSE.json'])==D['metadata_inverse'](old_flat,files['COMPOSITION_INDEX.json']),'whole110 flat data inverse')
 actual=json.loads(take(request['source_preparation_report']));handoff=json.loads(take(request['source_preparation_handoff']))
 need(actual['schema']=='r54.unified-matching-copy-phase64.source110-input-derivation-proof.v1'and actual['status']=='PASS_COMPLETE110_PREPARED_INPUT_BYTES_ONLY'and actual['all_outputs_whole_readback']is True and actual['source_members']==110 and actual['unchanged_members']==109 and actual['whole_reads']==230 and len(actual['runtime_input_readback'])==345,'exact genuine unified preparation scope')
 need(actual['source_index']==request['source_index']and actual['origin_index']==request['origin_index']and actual['member_path_map']==request['member_path_map']and actual['derivation']==request['complete_source_custody'],'whole actual current endpoints')
 need(set(actual['output_rows'])==set(D['EXPECTED_OUTPUTS'])and len(actual['output_rows'])==120,'complete actual source output population')
 for name,e in actual['output_rows'].items():need(pin(take(e))==D['EXPECTED_OUTPUTS'][name],'all120 original output byte identities')
 need(handoff==dict(schema='r54.unified-matching-copy-phase64.complete110-materialization-handoff.v1',status=actual['status'],report=request['source_preparation_report'],source_index=request['source_index'],continuation=actual['unbound_continuation'],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None),'entire actual handoff')
 source=index['source82'];original_builder=take(source['tools/current_runtime/build.py']);original_inspector=take(source['tools/stack_budget/inspect_stack.py'])
 derived,builder_relation=scope['builder_relation'](take,request,original_builder,original_inspector)
 need(derived==files['tools/current_runtime/build.py'],'physical executed builder same complete bytes')
 source_fact=dict(schema='r54.unified-page-stack.installation-source-identity.v1',current_index=request['source_index'],prior_index=source_scope['FROZEN']['source_index'],complete110_relations=complete,all120_actual_preparation_outputs_read=True,all82_physical_sources_equal=True,all14_canonical_clients_equal=True,other13_matching_clients_equal=True,complete_source_derivation_deferred_to_original65=True,native_execution=False,qualification=None)
 return files,syntax,authority,builder_relation,source_fact

need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'original isolated assertion-enabled installation')
qraw=sys.stdin.buffer.read(1048577);need(pin(qraw)==REQUEST_PIN,'whole frozen65 installation request');q=json.loads(qraw);need(enc(q)==qraw,'entire canonical request')
out=Path(OUTPUT_ROOT);phase='prepare';sys.addaudithook(audit)
need(out.is_absolute()and out.parent.is_dir()and out.parent.resolve(strict=True)==out.parent and not os.path.lexists(out),'new exact control directory only')
files,syntax,authority,builder_relation,source_fact=payload(q)
phase='publish';out.mkdir(mode=0o700);written={n:put(out/n,b)for n,b in sorted(files.items())}
for n,r in written.items():need(read(r['path'],r)==files[n],'whole26 installed output readback')
tree(out,{n:pin(b)for n,b in files.items()});finish_watch()
argv=Path('/proc/self/cmdline').read_bytes().split(b'\0');need(argv[-1]==b''and len(argv)==7 and argv[1:5]==[b'-I',b'-S',b'-B',b'-c'],'actual isolated installer invocation')
put(out/'INSTALLER.py',argv[5]);put(out/'INSTALL_REQUEST.json',qraw)
ap=put(out/'PRE_EXECUTION_TOOL_AUTHORITY.json',enc(authority));sp=put(out/'PRE_EXECUTION_SOURCE_IDENTITY.json',enc(source_fact))
report=dict(schema='r54.unified-page-stack.supervised65-installation.actual.v1',status='PASS_ACTUAL_UNIFIED_SOURCE_AND_LINKER_BOUND_ORIGINAL65_CONTROLS_ONLY',files=written,python_AST_and_compile=syntax,controller_inverse_steps=36,incremental_controller_inverse_steps=10,source_binding_append_steps=1,tool_authority_inverse_steps=2,builder_inverse_steps=1,whole_original_core_blocks=3,whole53_tool_outputs=True,all15_tool_inputs=True,actual_tool_authority=ap,source_identity=sp,executed_builder_relation=builder_relation,complete_inputs=watch,resources=q['resources'],native_processes_started=0,new_application_identity=None,numerical_qualification=None,SOURCE_qualification=None)
rp=put(out/'REPORT.json',enc(report));hp=put(out/'HANDOFF.json',enc(dict(status=report['status'],report=rp,ready_native_launch=written['LAUNCH.ready.json'],new_application_identity=None,numerical_qualification=None,SOURCE_qualification=None)))
need({p.relative_to(out).as_posix()for p in out.rglob('*')if p.is_file()}==set(files)|{'INSTALLER.py','INSTALL_REQUEST.json','PRE_EXECUTION_TOOL_AUTHORITY.json','PRE_EXECUTION_SOURCE_IDENTITY.json','REPORT.json','HANDOFF.json'},'closed32 physical output files')
finish_watch()
for p in(out,out.parent):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
signal.alarm(0)
print(json.dumps(dict(status=report['status'],report=rp,handoff=hp,files=len(written),python_AST=len(syntax),actual_tool_job=authority['job_id']),sort_keys=True),flush=True)
