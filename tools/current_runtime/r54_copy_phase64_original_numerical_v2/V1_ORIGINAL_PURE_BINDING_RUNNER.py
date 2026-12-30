import hashlib,json,os,pathlib,resource,signal,stat,sys,time,traceback
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
FACTORY_PIN={'bytes': 31702, 'sha256': 'e401dd4f0f6d46ce9915397ab361c746892a9bd72e70f9d67e3ccf8a189dbd06'}
OUTPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-native-binding-actual-v1'
DERIVED_OUTPUTS=set(['COMPLETE_ACTUAL_REFERENCE_RELATIONS.json', 'COMPLETE_INPUT_READBACK.json', 'HANDOFF.json', 'NATIVE_REQUEST.ready.json', 'NATIVE_REQUEST_WHOLE_INVERSE.json'])
OUTPUTS=DERIVED_OUTPUTS|set(['FACTORY.py', 'FAILURE.json', 'REPORT.json', 'REQUEST.raw.json'])
def identity(path):
 s=path.lstat()
 return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,links=s.st_nlink,uid=s.st_uid,gid=s.st_gid,
             bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(row):
 need(isinstance(row,dict) and set(row)=={'path','bytes','sha256'},'closed complete read descriptor')
 path=pathlib.Path(row['path']);need(path.is_absolute() and path.resolve(strict=True)==path,'physical complete input')
 before=identity(path);need(stat.S_ISREG(before['mode']) and before['links']==1 and before['bytes']==row['bytes'] and 0<=row['bytes']<=1<<30,'single-link bounded whole input')
 with path.open('rb') as stream:raw=stream.read(row['bytes']+1)
 need(pin(raw)=={k:row[k] for k in ('bytes','sha256')} and identity(path)==before,'entire input bytes and stable nine-field identity')
 reads.append(dict(row=row,before=before,after=before));return raw
def alarm(signum,frame):raise TimeoutError('bounded pure reference binding')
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
def put(name,raw):
 need(name in OUTPUTS and isinstance(raw,bytes) and len(raw)<=8<<20,'closed complete output')
 path=out/name
 with path.open('xb') as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 need(path.read_bytes()==raw,'entire published output readback')
 return dict(path=str(path),**pin(raw))
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
signal.signal(signal.SIGALRM,alarm);signal.alarm(60)
raw_request=sys.stdin.buffer.read(262145);need(len(raw_request)<=262144,'bounded whole binding request')
q=json.loads(raw_request)
need(set(q)=={'schema','factory','request'} and q['schema']=='r54.smallint-classify.actual-reference-native-binding.runner.v1','closed runner request')
need(set(q['factory'])=={'bytes','sha256','whole_utf8'} and pin(q['factory']['whole_utf8'].encode())==FACTORY_PIN
     and {k:q['factory'][k] for k in ('bytes','sha256')}==FACTORY_PIN,'entire fixed pure factory source')
need(sys.version_info[:3]==(3,12,16) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'fixed isolated runner interpreter')
out=pathlib.Path(OUTPUT_ROOT);need(not out.exists() and not out.is_symlink() and out.parent.resolve(strict=True)==out.parent,'fresh independent binding output root')
need(q['request']['output']==str(out),'fixed pure factory output')
reads=[];phase='derive';sys.addaudithook(audit);started=time.monotonic()
try:
 namespace={'__name__':'pure_genuine_environment_binding','__file__':str(out/'FACTORY.py')}
 exec(compile(q['factory']['whole_utf8'],'fixed-pure-environment-factory','exec'),namespace)
 result=namespace['derive'](read,q['request'])
 need(set(result)=={'native_request','whole_inverse','actual_receipt_relations','complete_input_readback','native_entry','full_native_and_reference_predicates_executed','native_qualification','reference_qualification'},'closed endpoint factory result')
 need(result['full_native_and_reference_predicates_executed'] is False and result['native_qualification'] is None and result['reference_qualification'] is None,'data binding does not execute or qualify native')
 mapping={'native_request':'NATIVE_REQUEST.ready.json','whole_inverse':'NATIVE_REQUEST_WHOLE_INVERSE.json','actual_receipt_relations':'COMPLETE_ACTUAL_REFERENCE_RELATIONS.json','complete_input_readback':'COMPLETE_INPUT_READBACK.json'}
 products={name:result[key] for key,name in mapping.items()}
 need(all(type(value) is bytes for value in products.values()),'all complete product byte strings')
 native_row=dict(path=str(out/'NATIVE_REQUEST.ready.json'),**pin(products['NATIVE_REQUEST.ready.json']))
 products['HANDOFF.json']=enc(dict(schema='r54.smallint-classify.actual-reference-native-binding.handoff.v1',status='READY_ACTUAL_REFERENCE_ENDPOINTS_ONLY',native_request=native_row,native_entry=result['native_entry'],original_cases=731,original_calls=2193,added_cases=1068,added_calls=3204,complete_native_and_reference_predicates_executed=False,native_qualification=None,reference_qualification=None))
 need(set(products)==DERIVED_OUTPUTS and len(products)==5 and sum(map(len,products.values()))<=8<<20,'all five complete bounded pure products')
 phase='publish';out.mkdir(mode=0o700);written={name:put(name,data) for name,data in sorted(products.items())}
 put('FACTORY.py',q['factory']['whole_utf8'].encode());put('REQUEST.raw.json',raw_request)
 report=dict(schema='r54.smallint-classify.actual-reference-native-binding.actual.v1',status='PASS_ACTUAL_REFERENCE_ENDPOINT_BINDING_ONLY',
             files=written,complete_input_read_calls=len(reads),complete_readback=reads,factory=FACTORY_PIN,
             elapsed_seconds=time.monotonic()-started,resources=dict(cpu_seconds=30,alarm_seconds=60,memory_bytes=2<<30,outer_seconds=65),
             original_cases=731,original_calls=2193,added_cases=1068,added_calls=3204,
             numerical_inner_seconds=600,numerical_supervisor_seconds=610,Torch_executed=False,native_executed=False,
             reference_qualification=None,native_qualification=None)
 report_row=put('REPORT.json',enc(report))
 print(json.dumps(dict(status=report['status'],report=report_row,handoff=written['HANDOFF.json'],ready=written['NATIVE_REQUEST.ready.json'],reference_qualification=None,native_qualification=None),sort_keys=True),flush=True)
except BaseException:
 phase='publish'
 if not out.exists():out.mkdir(mode=0o700)
 put('FAILURE.json',enc(dict(status='FAIL_ACTUAL_REFERENCE_ENDPOINT_BINDING',traceback=traceback.format_exc(),
                           complete_input_reads=reads,reference_qualification=None,native_qualification=None)))
 raise
