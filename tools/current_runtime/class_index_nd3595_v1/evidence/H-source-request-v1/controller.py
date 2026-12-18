"""Create-only complete source materialization and ordinary isolated HIA source check."""
import ast,gzip,hashlib,json,os,pathlib,stat,subprocess,sys,time
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(v,m):
    if not v: raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,expected=None):
    p=pathlib.Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary single-link input '+str(p))
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in FIELDS),'stable complete input '+str(p))
    if expected is not None:need(pin(b)==expected,'whole input pin '+str(p))
    return b
def save(p,b,mode=0o644):
    p=pathlib.Path(p)
    with p.open('xb') as f:f.write(b)
    os.chmod(p,mode);need(read(p)==b,'complete physical output '+str(p))
    return pin(b)
def jout(p,q):return save(p,(json.dumps(q,sort_keys=True,indent=2)+'\n').encode())
payload_path=pathlib.Path('/tmp/HeptaTorch-class-index-nd3613-source-frozen-payload-v1.json')
payload_raw=read(payload_path,dict(bytes=216751,sha256='62fb6b2579377ea9f597a636927dc225de2d58ad1d1f09c503db60d5bcf48c5b'))
need(stat.S_IMODE(payload_path.lstat().st_mode)==0o600,'original atomic payload mode')
cfg=json.loads(payload_raw);need(cfg['schema']=='heptatorch.class-index-nd.frozen-source-payload.v1','exact source payload schema')
root=pathlib.Path(cfg['root']);root.mkdir(parents=False,exist_ok=False)
repository=root/'repository';package=repository/'tools/current_runtime/class_index_nd3595_v1';package.mkdir(parents=True,exist_ok=False)
parent=read(cfg['parent_path'],cfg['parent'])
materialized={}
for name,row in sorted(cfg['files'].items()):
    need(pathlib.PurePosixPath(name).name==name and name not in ('.','..'),'flat complete source package')
    raw=row['content'].encode();need(pin(raw)==dict(bytes=row['bytes'],sha256=row['sha256']),'frozen source '+name)
    if name.endswith('.py'):ast.parse(raw,filename=name)
    save(package/name,raw);materialized[name]=pin(raw)
need(len(materialized)==13,'all thirteen complete source inputs')
jout(root/'materialization.json',dict(status='PASS_COMPLETE_13_SOURCE_FILES',files=materialized,parent=cfg['parent'],payload=pin(payload_raw),native_executed=False,Torch_executed=False))
command=['/usr/bin/python3','-I','-S','-B',str(package/'compose.py'),'--parent',cfg['parent_path'],'--output',str(root/'source')]
jout(root/'source-request.json',dict(argv=command,cwd=str(repository),timeout_seconds=2400,complete_source_inputs=materialized))
started=time.monotonic()
try:
    proc=subprocess.run(command,cwd=repository,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=2400,check=False)
    elapsed=time.monotonic()-started
    stdout,stderr,code=proc.stdout,proc.stderr,proc.returncode
except subprocess.TimeoutExpired as e:
    stdout=e.stdout or b'';stderr=e.stderr or b'';code=124;elapsed=time.monotonic()-started
save(root/'source.stdout',stdout);save(root/'source.stderr',stderr)
terminal=dict(returncode=code,elapsed_seconds=elapsed,stdout=pin(stdout),stderr=pin(stderr),complete_streams=True,timed_out=(code==124),argv=command)
jout(root/'source-terminal.json',terminal)
if stdout:sys.stdout.buffer.write(stdout);sys.stdout.buffer.flush()
if stderr:sys.stderr.buffer.write(stderr);sys.stderr.buffer.flush()
need(code==0,'complete original source gate exit0')
proof_raw=read(root/'source/source-admission.json');proof=json.loads(proof_raw)
need(proof['status']=='PASS_COMPLETE_CLASS_INDEX_SPATIAL_SOURCE_ONLY' and proof['functions']==3613 and len(proof['negative_controls'])==19,'all actual source gates and controls')
candidate=read(root/'source/aggregate.hepta',proof['source'])
for name,row in cfg['files'].items():need(read(package/name)==row['content'].encode(),'whole source unchanged '+name)
need(read(cfg['parent_path'],cfg['parent'])==parent,'whole physical parent unchanged')
need(read(payload_path)==payload_raw,'whole source payload unchanged')
packed=gzip.compress(proof_raw,compresslevel=9,mtime=0);save(root/'source/source-admission.json.gz',packed)
report=dict(schema='heptatorch.class-index-nd.source-controller.v1',status='PASS_COMPLETE_SPATIAL_SOURCE_CONTROLLER',source=pin(candidate),functions=3613,source_admission=pin(proof_raw),source_admission_gzip=pin(packed),source_terminal=terminal,source_inputs=materialized,parent=cfg['parent'],all_inputs_unchanged=True,native_executed=False,Torch_executed=False,process_memory_accessed=False,numerically_qualified=False)
jout(root/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
