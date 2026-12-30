"""Read the entire actual four-process linker build without executing a child."""
import ast,hashlib,json,os,stat,struct,types
from pathlib import Path,PurePosixPath
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
CONTROL=H+'/r54-page-stack-linker-controls-v1'
ACTUAL=H+'/r54-page-stack-linker-build-actual-v1'
EXPECTED_FILES=json.loads('{"BUILD.py":{"bytes":10159,"git_blob":"14259113d39372b0d0adfdf29923cfdadc3c6126","sha256":"d19ba230eb0d3975add4b67086cfce5251a9322e1f24ee0c1a4ae3688b32a4f4"},"BUILD_LAUNCH.ready.json":{"bytes":927,"git_blob":"bf813a9dc74c279c431adbfd4005f1143ea01265","sha256":"da00f9c7402ac4a84c478034dbaa8057295404c8e49c176f7172618db50233ad"},"BUILD_PLAN.json":{"bytes":2770,"git_blob":"e9dcf97f5dbd713e0cadcc4a7c485077fc1cda6e","sha256":"a36137bd8090c10977fbfeda243779c3343ccf6a36b3e9e1ac086e2d829171c4"},"BUILD_WHOLE_INVERSE.json":{"bytes":32696,"git_blob":"91ea3f91cc4d77047b16d5ebc1a342e3d885acab","sha256":"2f28d512d2a90472415c2637ca2662cc67a99336a06eb29a49a08662744347d4"},"CANDIDATE_SOURCE.hepta":{"bytes":309879,"git_blob":"2838a85d6c8c1e252664bb21349cb894f3bb15f7","sha256":"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},"ORIGINAL_BUILD.py":{"bytes":10665,"git_blob":"2f65ab21aaca3910ad96fef103e20afd4fb8036c","sha256":"dba1d43785da7b8a923b743e100958618a4b5dceb410a9f43f0cced842e8d5d9"},"PAGE_STACK_WHOLE_INVERSE.json":{"bytes":668113,"git_blob":"d5067f2c6d8fa0ccafe402f08748b90c75a561cf","sha256":"df9e4102201bdeb80916b9d014865b763a62681860fdc88168bbcb219c415b72"},"PARENT_SOURCE.hepta":{"bytes":307129,"git_blob":"bcd4670df2d8f0ba82e4b60140349fb5f3fade51","sha256":"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},"audit.py":{"bytes":6906,"git_blob":"fd3900fc5cb720813a6a9cb440664720c7629c0d","sha256":"348d654ea3b728f4e741a75a01d699178264db26eacda6b0de1da4177c5ef694"},"bootstrap.py":{"bytes":3585,"git_blob":"62f64dfe5965df40f4c2d21fc7744bc3721a8bcc","sha256":"8624652b36f60ebd9bcdcccf490af3a8c6520fcf3c78a39aeba08d0aa9d0dac6"},"bootstrap.tar.xz":{"bytes":292156,"git_blob":"2dad468bacb1c5c0c0dc38303e30fd105ef9b4bc","sha256":"9a8b8c92b1745ac5e27272cb711ff08f79595f79d37873e99c79764fd5014641"},"entropy.hepta":{"bytes":307121,"git_blob":"6dd4d1c790aacdf1f4aff8244c1a1d82913f4bd0","sha256":"7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"},"image16_source.py":{"bytes":4069,"git_blob":"e2dd816ac224acbaa8cbf087d02c6c7fdf3bfa3a","sha256":"399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598"},"page_stack_source.py":{"bytes":7824,"git_blob":"c32fa216b6c4d51fefe3bd8851431f41476e6474","sha256":"d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"}}')
COMPILER=dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f')
BRIDGE=dict(bytes=421888,sha256='caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286')
PARENT=dict(bytes=450560,sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')
CANDIDATE=dict(bytes=450560,sha256='9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322')
F=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def unique(items):
 result={}
 for k,v in items:need(k not in result,'unique original evidence key');result[k]=v
 return result
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(name,raw,path):
 ast.parse(raw,filename=path);m=types.ModuleType(name);m.__file__=path
 exec(compile(raw,path,'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def tool_json(raw):
 v=parse(raw)
 if 'content'in v:
  need(not v.get('isError',False),'successful original MCP evidence')
  texts=[x['text']for x in v['content']if x['type']=='text'];need(len(texts)==1,'one original structured MCP result');return parse(texts[0])
 return v
def stream_bytes(r):
 b=bytes.fromhex(r['bytes_hex']);need(r['offset']==0 and r['eof']is True and r['next_offset']==r['size']==len(b)and r['text'].encode()==b,'complete original stream and EOF');return b
def request(obj):return b'HIASTKL1'+struct.pack('<3Q',1,2,0)+b'f0'+struct.pack('<Q',len(obj))+obj
def verify(read,q):
 need(q['ready']is True and set(q)=={'ready','report','custody','launch','h_start','h_status','h_streams'},'bound actual four-process authority request')
 need(q['report']['path']==ACTUAL+'/build.json'and q['custody']['path']==ACTUAL+'/custody.json','one actual new linker build output')
 watched={}
 def take(row):
  raw=read(row);need(pin(raw)==ident(row),'whole four-tool input')
  need(row['path']not in watched or ident(watched[row['path']])==ident(row),'one complete input identity');watched[row['path']]=dict(row);return raw
 controls={name:take(dict(path=CONTROL+'/'+name,**ident(row)))for name,row in EXPECTED_FILES.items()}
 launch=parse(take(q['launch']));need(take(q['launch'])==controls['BUILD_LAUNCH.ready.json'],'actual launch equals installed whole launch')
 need(launch==dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',CONTROL+'/BUILD.py','--repo',CONTROL,'--bootstrap-capsule',CONTROL+'/bootstrap.tar.xz','--output',ACTUAL],cwd=H,env={},stdin='',timeout_seconds=600,memory_max_bytes=4<<30,nice=19,idempotency_key='r54-page-stack-linker-original-and-candidate-build-v1'),'exact declared outer and original four-tool invocation')
 report=parse(take(q['report']));custody=parse(take(q['custody']))
 need(report['schema']=='r54.image16.proved-page-stack.actual-retained-bootstrap-build.v1'and report['status']=='PASS_NEW_NATIVE_PAGE_STACK_BUILD'and 'error'not in report and 'input_stability_error'not in report,'successful whole actual tool build')
 for name in('new_independent_build','explicit_retained_bootstrap','parent_native_reproduced_exactly','complete_source_inverse','all_complete_inputs_unchanged'):need(report[name]is True,'original positive tool-build fact '+name)
 for name in('compiler_rebuilt','bridge_rebuilt','application_executed','full_pytorch_rewrite_complete','candidate_identity_locked','benchmark_executed','performance_measured'):need(report[name]is False,'explicit tool-build qualification boundary '+name)
 need(report['original_per_tool_deadline_seconds']==120 and report['actual_native_processes']==len(report['processes'])==4,'all four original native processes and deadlines')
 need(custody['schema']=='heptatorch.linker-lookup-hoist.complete-original-custody.v1'and custody['file_count']==len(custody['files'])==53 and custody['every_original_read_twice']is True and custody['self_exclusions']==['custody.json'],'all53 original outputs and exact custody scope')
 physical={}
 for name,row in sorted(custody['files'].items()):
  path=PurePosixPath(name);need(str(path)==name and not path.is_absolute()and '..'not in path.parts and '\\'not in name,'canonical complete tool output')
  p=Path(ACTUAL)/name;s=p.lstat()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and all(type(row['physical'][k])is int and row['physical'][k]==getattr(s,k)for k in F)and stat.S_IMODE(s.st_mode)==row['mode'],'whole original output physical custody')
  b=take(dict(path=str(p),**ident(row)));t=p.lstat();need(all(getattr(s,k)==getattr(t,k)for k in F),'unchanged physical output while read');physical[name]=b
 need(custody['complete_bytes']==sum(map(len,physical.values())),'entire53 output byte count')
 need(physical['build.json']==take(q['report']),'actual build report is its complete custody member')
 bs=module('_complete_original_bootstrap',controls['bootstrap.py'],CONTROL+'/bootstrap.py');bootstrap,manifest=bs.admit(controls['bootstrap.tar.xz'])
 need(physical['inputs/original-bootstrap-capsule.tar.xz']==controls['bootstrap.tar.xz'],'whole retained bootstrap capsule')
 for name,b in bootstrap.items():need(physical['inputs/bootstrap-originals/'+name]==b,'all original capsule members retain every byte')
 need(physical['inputs/stack-module-compiler']==bootstrap['compiler']and physical['inputs/bootstrap-bridge']==bootstrap['bridge'],'actual compiler and bridge complete bytes')
 image=module('_complete_original_image16',controls['image16_source.py'],CONTROL+'/image16_source.py');parent,parent_relation=image.transform(controls['entropy.hepta'])
 page=module('_complete_current_page_stack',controls['page_stack_source.py'],CONTROL+'/page_stack_source.py');candidate,relation=page.derive(parent)
 need(parent==controls['PARENT_SOURCE.hepta']==physical['sources/parent-linker.hepta']and candidate==controls['CANDIDATE_SOURCE.hepta']==physical['sources/candidate-linker.hepta'],'entire original and changed HIA sources independently rederived')
 need(enc(parent_relation)==physical['image16-source-admission.json']and enc(relation)==physical['page-stack-source-admission.json']==controls['PAGE_STACK_WHOLE_INVERSE.json'],'complete source relations match actual outputs')
 for name in('entropy.hepta','image16_source.py','page_stack_source.py'):need(physical['sources/'+name]==controls[name],'exact actual copied source '+name)
 need(report['parent_source']==pin(parent)and report['candidate_source']==pin(candidate),'complete actual source pins')
 expected_names={'build.json','image16-source-admission.json','page-stack-source-admission.json','parent-linker','candidate-linker','inputs/original-bootstrap-capsule.tar.xz','inputs/stack-module-compiler','inputs/bootstrap-bridge','sources/parent-linker.hepta','sources/candidate-linker.hepta'}
 expected_names|={'inputs/bootstrap-originals/'+name for name in bootstrap}
 expected_names|={'sources/'+name for name in('entropy.hepta','image16_source.py','page_stack_source.py')}
 process_evidence=[];births=set();parents=set()
 for index,label in enumerate(('compile-parent','link-parent','compile-candidate','link-candidate')):
  r=report['processes'][index];prefix='processes/'+label+'/'
  names=('request.json','input.bin','birth.proc-stat.bin','actual-exe.bin','stdout.bin','stderr.bin','terminal.json');expected_names|={prefix+n for n in names}
  tool_path=ACTUAL+'/inputs/'+('stack-module-compiler'if index%2==0 else'bootstrap-bridge');tool=bootstrap['compiler'if index%2==0 else'bridge'];tp=COMPILER if index%2==0 else BRIDGE
  source=parent if index<2 else candidate;payload=source if index%2==0 else request(physical['processes/'+('compile-parent'if index==1 else'compile-candidate')+'/stdout.bin'])
  initial=dict(label=label,argv=[tool_path],environment={'PATH':''},shell=False,cwd=ACTUAL,tool=tp,input=pin(payload),deadline_seconds=120,started=False,exit_code=None,stdout_EOF=False,stderr_EOF=False,timed_out=False,actual_executable_observed=False)
  need(physical[prefix+'request.json']==enc(initial),'whole actual original child request')
  need(physical[prefix+'input.bin']==payload and r['input']==pin(payload),'whole actual compilation/linking input')
  need(physical[prefix+'actual-exe.bin']==tool and r['actual_proc_exe']==pin(tool)==tp and r['tool']==tp,'whole actual kernel-selected executable')
  need(all(r[k]==initial[k]for k in('label','argv','environment','shell','cwd','tool','input','deadline_seconds')),'complete unchanged actual child invocation')
  need(r['started']is True and r['actual_executable_observed']is True and type(r['exit_code'])is int and r['exit_code']==0 and r['timed_out']is False and r['stdout_EOF']is True and r['stderr_EOF']is True and 'error'not in r and not r.get('forced_cleanup',False),'actual child successful termination')
  need(physical[prefix+'terminal.json']==enc(r),'whole terminal record equals actual build process')
  stdout=physical[prefix+'stdout.bin'];stderr=physical[prefix+'stderr.bin']
  need(r['stdout']==pin(stdout)and r['stderr']==pin(stderr)and not stderr and stdout[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',stdout,18)[0]==62,'whole native stdout, stderr and ELF target')
  birth=physical[prefix+'birth.proc-stat.bin'];fields=birth[birth.rfind(b')')+2:].split()
  need(r['birth']==pin(birth)and int(birth.split(b' ',1)[0])==r['pid']and int(fields[1])==r['parent_pid']and int(fields[19])==r['start_ticks'],'entire kernel child birth and parent')
  identity=(r['pid'],r['start_ticks']);need(identity not in births,'four distinct actual child births');births.add(identity);parents.add(r['parent_pid'])
  need(type(r['elapsed_seconds'])in(int,float)and 0<=r['elapsed_seconds']<=600,'bounded actual child elapsed observation')
  if index%2:
   role='parent'if index==1 else'candidate';expected=PARENT if index==1 else CANDIDATE
   need(stdout==physical[role+'-linker']and pin(stdout)==expected and report['products'][role]==dict(path=ACTUAL+'/'+role+'-linker',**expected),'whole reproduced parent and actual new candidate bytes')
  process_evidence.append(dict(label=label,input=pin(payload),stdout=pin(stdout),stderr=pin(stderr),tool=tp,pid=r['pid'],start_ticks=r['start_ticks'],parent_pid=r['parent_pid']))
 need(len(parents)==1 and set(physical)==expected_names and len(expected_names)==53,'one actual build parent and closed entire53-file namespace')
 expected_inputs={CONTROL+'/'+n for n in('BUILD.py','audit.py','bootstrap.py','entropy.hepta','image16_source.py','page_stack_source.py','bootstrap.tar.xz')}
 expected_inputs|={ACTUAL+'/inputs/stack-module-compiler',ACTUAL+'/inputs/bootstrap-bridge',ACTUAL+'/parent-linker',ACTUAL+'/candidate-linker'}
 expected_inputs|={ACTUAL+'/processes/'+x+'/input.bin'for x in('compile-parent','link-parent','compile-candidate','link-candidate')}
 need(set(report['inputs'])==expected_inputs and len(expected_inputs)==15,'all15 actual build inputs retained')
 for path,r in report['inputs'].items():
  s=Path(path).lstat();need(all(getattr(s,k)==r['physical'][k]for k in F)and stat.S_IMODE(s.st_mode)==r['mode'],'all actual original input physical identities');take(dict(path=path,**ident(r)))
 start=tool_json(take(q['h_start']));status=tool_json(take(q['h_status']));streams=tool_json(take(q['h_streams']));job=start['job'];job_id=job['id']
 need(start['reused']is False and start['audit_recorded']is True and start['launch']['ok']is True and job['launch_state']=='launched'and job['launch_error']is None and job['host']=='ai395'and job['execution_mode']=='operator'and job['executable']==launch['executable']and job['args']==launch['args']and job['cwd']==launch['cwd']and job['env_keys']==[] and job['idempotency_key']==launch['idempotency_key'],'whole actual non-replayed H invocation')
 need(status['job_id']==streams['job_id']==job_id and status['state']=='succeeded'and type(status['exit_code'])is int and status['exit_code']==0 and status['timed_out']is False and status['cancelled']is False and status['automatic_retry']is False and status['output_complete']is True and status['output_durable']is True and status['terminal_publication_confirmed']is True,'authoritative H terminal, no timeout or retry')
 stdout=stream_bytes(streams['stdout']);stderr=stream_bytes(streams['stderr']);need(not stderr and stdout.endswith(b'\n')and len(stdout.splitlines())==1,'complete one-line stdout and zero stderr')
 expected_stdout=dict(status=report['status'],actual_native_processes=4,products=report['products'],preserved_files=53,full_pytorch_rewrite_complete=False)
 need(stdout==(json.dumps(expected_stdout,sort_keys=True)+'\n').encode(),'entire actual stdout matches whole report')
 for stream,raw in(('stdout',stdout),('stderr',stderr)):
  need(status['log_bytes'][stream]==dict(seen=len(raw),stored=len(raw))and status['log_synced'][stream]is True and status['log_truncated'][stream]is False and status['log_errors'][stream]is None,'all actual stream extent and durable EOF')
 for row in list(watched.values()):take(row)
 return dict(schema='r54.page-stack.complete-actual-four-tool-authority.v1',status='PASS_ACTUAL_NEW_LINKER_RECHECK',build=q['report'],custody=q['custody'],launch=q['launch'],job_id=job_id,h_receipts={k:q[k]for k in('h_start','h_status','h_streams')},complete_outputs=53,complete_original_inputs=15,bootstrap_members=12,parent=dict(path=ACTUAL+'/parent-linker',**PARENT),candidate=dict(path=ACTUAL+'/candidate-linker',**CANDIDATE),full_processes=process_evidence,complete_source_relation=pin(enc(relation)),all_physical_inputs=watched,compiler_rebuilt=False,bridge_rebuilt=False,application_executed=False,numerical_qualification=None,SOURCE_qualification=None)

def image_transition(before,after,maximum_path,required):
 need(type(maximum_path)is int and type(required)is int and 0<=maximum_path<=8384512 and required==maximum_path+4096 and required<=8388608,'unchanged exact stack proof and upper bounds')
 rounded=(required+4095)&~4095;need(required<=rounded<=8388608 and rounded%4096==0,'overflow-safe original-cap page rounding')
 need(len(before)==len(after)and 4096<=len(after)<=16777216,'unchanged bounded whole image size')
 need(before[:6]==after[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',before,16)==(2,62)and struct.unpack_from('<Q',before,372)[0]==required,'original ELF and actual embedded proved stack')
 old={248:8396800,305:8396800,317:8388608,353:8392704};new={248:rounded+8192,305:rounded+8192,317:rounded,353:rounded+4096}
 expected=bytearray(before);changes=[]
 for offset,value in new.items():
  need(struct.unpack_from('<I',before,offset)[0]==old[offset],'exact original four stack immediates');struct.pack_into('<I',expected,offset,value)
  changes.append(dict(offset=offset,before_bytes=before[offset:offset+4].hex(),after_bytes=bytes(expected[offset:offset+4]).hex(),before_u32=old[offset],after_u32=value))
 need(bytes(expected)==after,'every rebuilt image byte equals original except exact four stack immediates')
 for offset,value in old.items():struct.pack_into('<I',expected,offset,value)
 need(bytes(expected)==before,'entire original image restored by four exact inverse edits')
 return dict(schema='r54.page-stack.complete-image-four-immediate-relation.v1',before=pin(before),after=pin(after),changes=changes,maximum_path_bytes=maximum_path,required_stack_bytes=required,reserved_usable_bytes=rounded,guard_bytes_each=4096,stack_mapping_bytes=rounded+8192,stack_top_offset=rounded+4096,maximum_stack_bytes=8388608,whole_forward_equal=True,whole_inverse_equal=True,all_other_image_bytes_identical=True,application_executed=False,resource_test_qualification=None)

def builder_relation(read,q,original,original_inspector):
 need(pin(original)==dict(bytes=18797,sha256='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'),'whole original source-index runtime builder')
 a=('LINKER = "'+PARENT['sha256']+'"').encode();b=('LINKER = "'+CANDIDATE['sha256']+'"').encode()
 need(original.count(a)==1,'one exact original linker identity declaration')
 derived=original.replace(a,b,1);installed=read(q['derived_builder']);inv=parse(read(q['builder_inverse']))
 need(installed==derived and pin(installed)==ident(q['derived_builder']),'actual executed builder differs only in the fixed linker identity')
 need(inv['schema']=='r54.page-stack.builder-one-constant-whole-inverse.v1'
      and inv['before']==dict(**pin(original),whole_utf8=original.decode())
      and inv['after']==dict(**pin(derived),whole_utf8=derived.decode())
      and inv['edits']==[dict(offset=original.index(a),removed=a.decode(),inserted=b.decode(),before=pin(original),after=pin(derived))],
      'complete single-constant source inverse')
 at=inv['edits'][0]['offset'];need(derived[:at]+a+derived[at+len(b):]==original,'every original builder byte restored')
 root=H+'/r54-logical-not-supervised65-controls-v1'
 need(q['derived_builder']['path']==root+'/tools/current_runtime/build.py'
      and q['derived_inspector']['path']==root+'/tools/stack_budget/inspect_stack.py',
      'real separate tool-control package preserves original ROOT and __file__')
 inspector=read(q['derived_inspector'])
 need(inspector==original_inspector and pin(inspector)==dict(bytes=4962,sha256='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),
      'whole original inspector copied into actual builder ROOT')
 return derived,dict(schema='r54.page-stack.executed-builder-relation.v1',original=pin(original),executed=q['derived_builder'],
      inverse=q['builder_inverse'],exact_edits=1,all_other_builder_bytes_identical=True,
      actual_file_identity_preserved=True,original_ROOT_expression_unchanged=True,
      stack_inspector=q['derived_inspector'],all14_limits_unchanged=True)

def identical_page_stack_products(read,q,current,objects,link,native):
 need(q==PREVIOUS_PAGE_STACK,"fixed actual numeric page-stack comparison endpoint")
 watched={}
 def take(e):
  need(type(e)is dict and set(e)=={'path','bytes','sha256'},'whole previous product row')
  raw=read(e);need(pin(raw)==ident(e),'complete previous product bytes')
  need(e['path']not in watched or watched[e['path']]==e,'one previous product identity');watched[e['path']]=dict(e);return raw
 report=parse(take(q['report']));prior=parse(take(q['build']));product=parse(take(q['products']));previous_native=take(q['native'])
 need(report['schema']=='r54.page-stack.supervised-original65-build.v1'and report['status']=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD'and report['error']is None,'whole genuine previous page-stack build report')
 need(report['build']==q['build']and report['native']==q['native']and report['product_readback']==q['products']and report['source_index']==q['source_index'],'exact previous actual source/build/product/native provenance')
 need(report['original65_child_argv_cwd_env_runtime_observed']is True and report['all65_products_fully_read']is True and report['all65_children_completed']is True and report['previous_native_identity_inherited']is False,'complete prior runtime process and product observations')
 need(report['full_SOURCE_admission']is None and report['qualification']is None and report['native_execution']is False and report['torch_execution']is False,'previous build is not a SOURCE or numerical qualification')
 need(prior['status']=='PASS_NATIVE_BUILD_ONLY'and prior['objects_reused']is False and prior['all_inputs_unchanged']is True and prior['link_exit']==0,'complete successful original fresh65 build')
 need(prior['units']==current['units']and prior['stack']==current['stack']and prior['limits']==current['limits'],'all64 complete object declarations and complete stack/limits identical')
 for k in('compiler_sha256','linker_sha256','manifest_sha256','source_sha256','stack_inspector_sha256','functions','blocks','instructions','complete_core_bodies_matched','global_exports','module_dependencies','profile','units_planned'):
  need(prior[k]==current[k],'all complete unchanged physical build facts: '+k)
 need(len(prior['units'])==len(objects)==64 and len(prior['processes'])==len(report['children'])==65,'all original and new full populations')
 need(product['all65_original_records']==prior['processes']and product['children']==report['children']and product['native']==q['native'],'whole old product records match actual process and native records')
 root=str(Path(q['build']['path']).parent);full_rows=[]
 for i,(u,p,ob)in enumerate(zip(prior['units'],prior['processes'][:64],objects)):
  n=u['name'];need(p['name']==n,'exact prior64 unit ordering')
  src=take(dict(path=root+'/'+n+'.hepta',bytes=p['input_bytes'],sha256=p['input_sha256']))
  old_ob=take(dict(path=root+'/'+n+'.o',bytes=u['object_bytes'],sha256=u['object_sha256']))
  err=take(dict(path=root+'/'+n+'.stderr',bytes=p['stderr_bytes'],sha256=p['stderr_sha256']))
  need(not err and old_ob==ob and pin(src)['sha256']==u['source_sha256'],'whole previous and fresh object byte equality')
  need(product['units'][i]==dict(name=n,source=pin(src),object=pin(ob),stderr=pin(err)),'entire previous per-unit product record')
  full_rows.append(dict(name=n,source=pin(src),before_object=pin(old_ob),after_object=pin(ob),whole_object_byte_equal=True,stderr=pin(err)))
 need(len(product['units'])==64,'no missing or extra previous product unit')
 for i,p in enumerate(prior['processes']):
  need(p['started']is True and type(p['exit_code'])is int and p['exit_code']==0 and p['stdout_EOF']is True and p['stderr_EOF']is True and not p.get('timed_out',False)and p['stderr_bytes']==0,'all65 original exact successful terminal records')
  tool=root+'/toolchain/'+('stack-module-compiler'if i<64 else'stack-linker-session')
  need(report['children'][i]==dict(executable=tool,argv=[tool],cwd=root,env={'PATH':''}),'all65 actual original argv/cwd/environment observations')
 old_link=take(dict(path=root+'/link.request.bin',bytes=prior['processes'][-1]['input_bytes'],sha256=prior['processes'][-1]['input_sha256']))
 need(old_link==link and product['link_payload']==pin(link),'entire identical complete64 link payload')
 need(previous_native==native and pin(previous_native)==ident(q['native'])==dict(bytes=prior['native_bytes'],sha256=prior['native_sha256'])==dict(bytes=current['native_bytes'],sha256=current['native_sha256']),'every byte of the fresh unified native equals actual da4398 image')
 need(pin(native)==dict(bytes=16773120,sha256='da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d'),'exact independently rebuilt prior-native whole byte target')
 source=parse(take(q['source_index']))
 for g in('source82','client14','canonical_client14'):
  need(len(source[g])==(82 if g=='source82' else 14),'complete previous source/client population')
  for e in source[g].values():take(e)
 for path,e in prior['inputs'].items():take(dict(path=path,**e))
 for e in list(watched.values()):take(e)
 return dict(schema='r54.unified-page-stack.fresh65-complete-byte-relation.v1',status='PASS_FRESH65_ALL64_OBJECTS_AND_WHOLE_NATIVE_IDENTICAL',previous_report=q['report'],previous_build=q['build'],previous_source_index=q['source_index'],previous_product_readback=q['products'],previous_native=q['native'],native=pin(native),all64_products=full_rows,whole_link_byte_equal=True,whole_native_byte_equal=True,all14_limits_unchanged=True,complete_stack_equal=True,new_original65_must_execute=True,previous_execution_qualification_inherited=False,watched_inputs=watched,full_SOURCE_admission=None,original32_qualification=None,full3043_qualification=None)

PREVIOUS_PAGE_STACK=parse('{"build":{"bytes":109235,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-supervised65-actual-v1/cold/build.json","sha256":"e2845b376112cadf632498771cdff311746f2e77f0445eb9b0523e8a71186275"},"native":{"bytes":16773120,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-supervised65-actual-v1/cold/heptatorch","sha256":"da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d"},"products":{"bytes":101107,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-supervised65-actual-v1/ORIGINAL65_PRODUCT_READBACK.json","sha256":"b97358398f4da1cefee4aea6a6fd59acafc4ebf390612f337930891276bba47f"},"report":{"bytes":193769,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-supervised65-actual-v1/REPORT.json","sha256":"53c5059066078c23653e8aa8ec7169dc2f2d1eb82ecf077c62a41bce1f6c57a2"},"source_index":{"bytes":42021,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/SOURCE_INDEX.json","sha256":"7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f"}}')

def fresh_image_stack(read,q,image,maximum_path,required):
 """Re-execute the actual fixed linker's complete HIA header emitter in its original model."""
 need(type(maximum_path)is int and type(required)is int and 0<=maximum_path<=8384512 and required==maximum_path+4096 and required<=8388608,'unchanged exact current stack proof and original upper bounds')
 rounded=(required+4095)&~4095
 need(required<=rounded<=8388608 and rounded%4096==0,'overflow-safe proved stack page rounding under the original8MiB cap')
 need(type(image)is bytes and 4096<=len(image)<=16777216,'entire current image under the original16MiB cap')
 need({k:q[k]for k in FRESH_STARTUP_FROZEN}==FRESH_STARTUP_FROZEN,'complete fixed original source model and actual linker sources')
 originals={k:read(q[k])for k in FRESH_STARTUP_FROZEN}
 need(all(pin(b)==ident(q[k])for k,b in originals.items()),'whole current header proof inputs')
 S=module('_actual_page_stack_linker_source_derivation',originals['header_source_derivation'],q['header_source_derivation']['path'])
 M=module('_original_complete_page_stack_source_model',originals['header_model'],q['header_model']['path'])
 current,source_relation=S.derive(originals['header_parent_source'])
 need(current==originals['header_candidate_source']and pin(current)==ident(EXPECTED_FILES['CANDIDATE_SOURCE.hepta']),'entire source of the actual9bfa linker independently reconstructed')
 need(pin(originals['header_parent_source'])==ident(EXPECTED_FILES['PARENT_SOURCE.hepta'])and pin(originals['header_source_derivation'])==ident(EXPECTED_FILES['page_stack_source.py']),'same complete53-output actual linker authority sources')
 functions={name:M.parse(body)for name,body in S.functions(current).items()};typed=M.validate(functions)
 need(len(functions)==len(typed)==44,'all44 complete HIA functions and typed CFG/callee ABI')
 relocations=[];targets={}
 for role,offset in(('step',875),('close',1357)):
  need(image[offset-1]==0xe8,'actual original direct-call opcode')
  delta=struct.unpack_from('<i',image,offset)[0];target=offset+4+delta
  need(4096<=target and target+4<=len(image)and image[target:target+4]==b'\x55\x48\x89\xe5','current direct-call target inside complete compiled image')
  targets[role]=target
  relocations.append(dict(role=role,offset=offset,bytes_hex=image[offset:offset+4].hex(),signed_rel32=delta,target_file_offset=target,target_prologue_hex=image[target:target+4].hex()))
 status,prefix,trace=M.header(functions,maximum_path,len(image),targets['step'],targets['close'])
 need(type(status)is int and status==0 and len(prefix)==4096 and prefix==image[:4096],'entire current4096-byte startup equals execution of the complete actual HIA emitter')
 M.check_layout(prefix,maximum_path)
 need(image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',image,16)==(2,62)and struct.unpack_from('<Q',image,372)[0]==required,'current ELF target and exact embedded proved stack')
 immediates={248:rounded+8192,305:rounded+8192,317:rounded,353:rounded+4096}
 need(all(struct.unpack_from('<I',image,at)[0]==value for at,value in immediates.items()),'exact four current page-rounded stack immediates')
 need((rounded+8192)-(rounded+4096)==4096 and (rounded+4096)-rounded==4096 and (rounded+4096)%16==0,'both4096-byte guard pages and original16-byte stack alignment')
 for k,b in originals.items():need(read(q[k])==b,'whole source model and linker input unchanged after verification')
 return dict(schema='r54.logical-not.complete-current-image-startup-stack.v1',current_native=pin(image),maximum_path_bytes=maximum_path,required_stack_bytes=required,reserved_usable_bytes=rounded,guard_bytes_each=4096,stack_mapping_bytes=rounded+8192,stack_top_offset=rounded+4096,maximum_stack_bytes=8388608,maximum_image_bytes=16777216,complete_original_model=q['header_model'],complete_actual_linker_sources={k:q[k]for k in FRESH_STARTUP_FROZEN if k!='header_model'},source_relation=pin(enc(source_relation)),all44_typed_SSA_CFG=typed,complete_header=pin(prefix),complete_header_hex=prefix.hex(),complete_header_execution=trace,current_callsite_relocations=relocations,current_immediates=[dict(offset=at,value=value)for at,value in sorted(immediates.items())],whole_actual_HIA_header_executed=True,all_original_error_guard_cleanup_bytes_checked=True,old_image_equality_required=False,old_object_equality_required=False,actual_callee_identity_claimed=False,complete64_machine_replay_required=True,application_executed=False,resource_test_qualification=None)

FRESH_STARTUP_FROZEN=parse('{"header_candidate_source":{"bytes":309879,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/CANDIDATE_SOURCE.hepta","sha256":"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},"header_model":{"bytes":24974,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/CHECK_COMPLETE_ORIGINAL_HEADER.py","sha256":"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"},"header_parent_source":{"bytes":307129,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/PARENT_SOURCE.hepta","sha256":"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},"header_source_derivation":{"bytes":7824,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/page_stack_source.py","sha256":"d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"}}')
