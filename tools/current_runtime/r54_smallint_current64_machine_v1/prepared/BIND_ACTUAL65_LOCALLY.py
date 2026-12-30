"""Bind the exact actual65 records locally; this never runs the machine controller."""
import ast,copy,hashlib,json,pathlib,resource,signal,time,traceback,types
ROOT=pathlib.Path(__file__).resolve().parent;P=ROOT/'prepared-final';I=ROOT/'inputs';O=ROOT/'bound-final'
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(120)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
source=(P/'MACHINE_BINDING_FACTORY.py').read_bytes();F=types.ModuleType('smallint_machine_genuine_factory');F.__file__=str(P/'MACHINE_BINDING_FACTORY.py');exec(compile(source,F.__file__,'exec'),F.__dict__)
loc=F.parse((P/'INPUT_LOCATORS.json').read_bytes());lookup={}
for key,path in loc['local_files'].items():lookup[F.FIXED_ASSETS[key]['path']]=pathlib.Path(path).read_bytes()
for key,n in [('cold_request','COLD_REQUEST.ready.json'),('cold_launch','COLD_LAUNCH.ready.json')]:lookup[F.FIXED_ASSETS[key]['path']]=(I/n).read_bytes()
cr=F.parse((I/'COLD_REQUEST.ready.json').read_bytes())
lookup[cr['controller']['path']]=(I/'SUPERVISED_ORIGINAL65.py').read_bytes()
CR=F.parse((I/'ACTUAL_COLD_REPORT.json').read_bytes())
actual={'job_id':'1a2c5f42426-49c7-1f0cc'}
for key,name,path in [('report','ACTUAL_COLD_REPORT.json',F.COLD+'/REPORT.json'),('build','ACTUAL_BUILD.json',CR['build']['path']),('product_readback','ACTUAL_PRODUCT.json',CR['product_readback']['path'])]:
 b=(I/name).read_bytes();lookup[path]=b;actual[key]=dict(path=path,**pin(b))
for key in('start','status','streams'):
 b=(I/('ACTUAL_'+key.upper()+'.raw.json')).read_bytes();path=F.CONTROL+'/SUPERVISED65_'+key.upper()+'.raw.json';lookup[path]=b;actual[key]=dict(path=path,**pin(b))
tree=pathlib.Path('/dev/shm/heptatorch-d5c0a953b5f8-work/numeric/smallint-supervised65-v1/local-current-tree')
si=(tree/'SOURCE_INDEX.json').read_bytes();lookup[CR['source_index']['path']]=si
index=F.parse(si);builder=index['source82']['tools/current_runtime/build.py'];lookup[builder['path']]=(tree/'candidate/source82/tools/current_runtime/build.py').read_bytes()
packet=F.parse((P/'FACTORY_REQUEST.unbound.json').read_bytes());packet.update(ready=True,actual_cold=actual)
reads=[]
def read(row):
 b=lookup[row['path']];assert pin(b)==F.ident(row);reads.append(row);return b
started=time.monotonic();cpu=time.process_time()
try:files,fact=F.derive(read,packet)
except BaseException:
 b=traceback.format_exc().encode();(ROOT/'BIND_ACTUAL65_FINAL_FAILURE.txt').write_bytes(b);raise
assert fact['status']=='PASS_GENUINE_ORIGINAL65_METADATA_BOUND_MACHINE_NOT_EXECUTED'
assert fact['actual65_metadata']['job_id']==actual['job_id']and fact['actual65_metadata']['all65_metadata_pairs']==65
assert fact['native']['bytes']==16777216 and fact['native']['sha256']=='91e7b3342cafa19afb03d7305831f6303d4e61dae1503b5ad1b42d7ef067896a'
assert len(files)==13 and fact['complete_legacy_to_current_machine_inverse']==38 and fact['complete_current_target_inverse']==8
launch=F.parse(files['LAUNCH.ready.json']);q=F.parse(files['REQUEST.ready.json'])
assert launch['args'][-1].encode()==files['CURRENT_MACHINE_READBACK.py']and launch['stdin'].encode()==files['REQUEST.ready.json']
assert launch['timeout_seconds']==600 and launch['memory_max_bytes']==4294967296 and launch['nice']==19
assert q['ready']is True and q['native']==fact['native']and q['full_SOURCE_admission']is None
for n in('CURRENT_MACHINE_READBACK.py','CURRENT_READONLY_MACHINE_BINDING.unbound.py'):ast.parse(files[n]);compile(files[n],n,'exec')
negative=[]
def mutate_case(name,record,path,value,fragment):
 row=actual[record];before=lookup[row['path']];document=F.parse(before);container=document
 envelope=None
 if 'content'in document:
  candidates=[x for x in document['content']if x['type']=='text'];assert len(candidates)==1;envelope=candidates[0];container=F.parse(envelope['text'])
 item=container
 for key in path[:-1]:item=item[key]
 old=item[path[-1]];item[path[-1]]=value
 if envelope is not None:envelope['text']=enc(container).decode()
 after=enc(document);bad=copy.deepcopy(packet);bad['actual_cold'][record]=dict(path=row['path'],**pin(after));lookup[row['path']]=after
 try:
  try:F.derive(read,bad)
  except (AssertionError,KeyError,ValueError,TypeError)as e:
   assert fragment in str(e),(name,str(e));negative.append(dict(name=name,record=record,path=path,before=old,after=value,whole_before=pin(before),whole_mutant=pin(after),rejected=True,error_type=type(e).__name__,error=str(e)))
  else:raise AssertionError('accepted actual-dependent mutant '+name)
 finally:lookup[row['path']]=before
mutate_case('cold-failure','report',['status'],'FAIL_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD','successful actual original65')
mutate_case('image-over-original-limit','report',['native','bytes'],16777217,'unchanged16MiB')
mutate_case('wrong-current-instruction-count','report',['source_counts','instructions'],211357,'exact smallint cold population')
mutate_case('wrong-source-verifier','report',['source_binding','sha256'],'0'*64,'actual original65 report binds')
mutate_case('unobserved65-environment','report',['original65_child_argv_cwd_env_runtime_observed'],False,'complete original smallint cold property')
mutate_case('inherited-native-identity','report',['previous_native_identity_inherited'],True,'exact smallint cold population')
mutate_case('65-process-population-truncated','build',['processes'],F.parse(lookup[actual['build']['path']])['processes'][:-1],'whole successful original build metadata')
mutate_case('raised-stack-budget','build',['limits','stack_path_bytes'],8384513,'whole successful original build metadata')
mutate_case('reused-cold-job','start',['reused'],True,'one actual original cold job')
mutate_case('timedout-cold-job','status',['timed_out'],True,'authoritative complete actual H cold terminal')
mutate_case('incomplete-actual-stdout','streams',['stdout','eof'],False,'complete exact archived cold stream')
assert len(negative)==11
O.mkdir(exist_ok=False)
for name,b in files.items():
 with(O/name).open('xb')as f:f.write(b)
 assert(O/name).read_bytes()==b
def save(n,x):
 b=x if type(x)is bytes else enc(x)
 with(O/n).open('xb')as f:f.write(b)
 return dict(name=n,**pin(b))
save('FACTORY_REQUEST.ready.json',packet)
save('FACTORY_ACTUAL.json',fact)
report=dict(schema='r54.smallint-classify.machine-factory-genuine-local-binding.v1',status='PASS_ACTUAL65_METADATA_FACTORY_ONLY',factory=pin(source),
 actual_job=actual['job_id'],actual_report=actual['report'],actual_build=actual['build'],actual_product=actual['product_readback'],
 input_origin='Whole immutable Git records; original build/product additionally have version-pinned H full readback. Logical staged paths were mapped explicitly for this pure local call.',
 native=fact['native'],image_headroom_bytes=0,outputs=fact['outputs'],negative_controls=negative,negative_count=len(negative),
 resource=dict(cpu_seconds=60,alarm_seconds=120,memory_max_bytes=536870912),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
 maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,H_process_started=False,machine_executed=False,native_executed=False,
 compiler_executed=False,linker_executed=False,full_SOURCE_admission=None,numerical_qualification=None)
rp=save('LOCAL_BINDING_CHECK.json',report)
save('EXACT_INPUT_SOURCES.json',[dict(path=path,**pin(b))for path,b in sorted(lookup.items())])
print(json.dumps(dict(status=report['status'],report=rp,output_files=len(files),native=report['native'],negative_controls=len(negative)),sort_keys=True))
