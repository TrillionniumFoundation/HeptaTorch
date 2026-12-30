import hashlib,json,os,pathlib,resource,signal,stat,sys,time,traceback
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
FACTORY_PIN={'bytes': 36829, 'sha256': 'dc49adab77b50560d7e494ae7ba53a31266e641df08f8cac84b182c36be4701c'}
OUTPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-probe-reference-binding-actual-v1'
DERIVED_OUTPUTS=set(['copy112-legacy.REQUEST.ready.json', 'copy112-legacy.LAUNCH.ready.json', 'copy112-current.REQUEST.ready.json', 'copy112-current.LAUNCH.ready.json', 'copy112-matching.REQUEST.ready.json', 'copy112-matching.LAUNCH.ready.json', 'fixed208-legacy.REQUEST.ready.json', 'fixed208-legacy.LAUNCH.ready.json', 'fixed208-current.REQUEST.ready.json', 'fixed208-current.LAUNCH.ready.json', 'COMPLETE_REFERENCE_BINDING.json', 'READY_WHOLE_INVERSES.json', 'HANDOFF.json'])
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
need(set(q)=={'schema','factory','request'} and q['schema']=='r54.page-stack.probe-reference-binding.runner.v1','closed runner request')
need(set(q['factory'])=={'bytes','sha256','whole_utf8'} and pin(q['factory']['whole_utf8'].encode())==FACTORY_PIN
     and {k:q['factory'][k] for k in ('bytes','sha256')}==FACTORY_PIN,'entire fixed pure factory source')
need(sys.version_info[:3]==(3,12,16) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'fixed isolated runner interpreter')
out=pathlib.Path(OUTPUT_ROOT);need(not out.exists() and not out.is_symlink() and out.parent.resolve(strict=True)==out.parent,'fresh independent binding output root')
need(q['request']['output']==str(out),'fixed pure factory output')
reads=[];phase='derive';sys.addaudithook(audit);started=time.monotonic()
try:
 namespace={'__name__':'pure_genuine_environment_binding','__file__':str(out/'FACTORY.py')}
 exec(compile(q['factory']['whole_utf8'],'fixed-pure-environment-factory','exec'),namespace)
 products=namespace['derive'](read,q['request'])
 need(type(products)is dict and set(products)==DERIVED_OUTPUTS and len(products)==13,'all thirteen full current reference/ready products')
 need(all(type(value)is bytes for value in products.values())and sum(map(len,products.values()))<=8<<20,'original complete8MiB pure-product bound')
 proof=json.loads(products['COMPLETE_REFERENCE_BINDING.json'])
 need(proof['status']=='PASS_COMPLETE_ORIGINAL_REFERENCE_READBACK_ONLY'and proof['full_original_validate_reference_used']is True
  and proof['no_worker_or_comparator_or_native_invoked']is True and proof['qualification']is None,'full original reference validator only, no inherited native qualification')
 native_roles=['copy112-legacy','copy112-current','copy112-matching','fixed208-legacy','fixed208-current']
 for role in native_roles:
  rq=json.loads(products[role+'.REQUEST.ready.json']);launch=json.loads(products[role+'.LAUNCH.ready.json'])
  need(rq['ready']is True and rq['role']==role and launch['stdin']==products[role+'.REQUEST.ready.json'].decode(),'same exact bound role and complete inline request')
  need(launch['timeout_seconds']==420 and launch['memory_max_bytes']==4<<30 and launch['nice']==19,'unchanged explicit native host resources')
 phase='publish';out.mkdir(mode=0o700);written={name:put(name,data) for name,data in sorted(products.items())}
 put('FACTORY.py',q['factory']['whole_utf8'].encode());put('REQUEST.raw.json',raw_request)
 report=dict(schema='r54.page-stack.probe-reference-binding.actual.v1',status='PASS_COMPLETE_PROBE_REFERENCE_BINDING_ONLY',
             files=written,complete_input_read_calls=len(reads),complete_readback=reads,factory=FACTORY_PIN,
             elapsed_seconds=time.monotonic()-started,resources=dict(cpu_seconds=30,alarm_seconds=60,memory_bytes=2<<30,outer_seconds=65),
             original_fixed208_cases=208,new_copy112_cases=112,native_roles=native_roles,
             original_worker_seconds=330,original_comparator_seconds=30,original_native_replay_seconds=10,Torch_executed=False,native_executed=False,
             reference_qualification=None,native_qualification=None)
 report_row=put('REPORT.json',enc(report))
 print(json.dumps(dict(status=report['status'],report=report_row,handoff=written['HANDOFF.json'],ready_launches={role:written[role+'.LAUNCH.ready.json']for role in native_roles},reference_qualification=None,native_qualification=None),sort_keys=True),flush=True)
except BaseException:
 phase='publish'
 if not out.exists():out.mkdir(mode=0o700)
 put('FAILURE.json',enc(dict(status='FAIL_COMPLETE_PROBE_REFERENCE_BINDING',traceback=traceback.format_exc(),
                           complete_input_reads=reads,reference_qualification=None,native_qualification=None)))
 raise
