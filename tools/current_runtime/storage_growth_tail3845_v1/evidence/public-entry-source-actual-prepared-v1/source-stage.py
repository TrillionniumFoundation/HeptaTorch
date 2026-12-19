from pathlib import Path,PurePosixPath
import ast,hashlib,importlib.util,json,os,stat,sys
ROOT=Path('/tmp/HeptaTorch-storage-growth3845-portable-source-H-v1')
PARENT_REPOSITORY=Path('/tmp/HeptaTorch-public3844-entry-H-v3/repository')
TEMPLATE=Path('/tmp/HeptaTorch-storage-growth3845-complete-admission-H-v1/package')
NAMESPACE='tools/current_runtime/storage_growth_tail3845_v1/'
TEMPLATE_PREFIX=NAMESPACE+'admission-prepared-v1/package/'
CANDIDATE=dict(bytes=243214,sha256='f6c1513a559cea318cf8d2abfffdd2cb76005156f6c0a46578afcb8d376f2e25')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as stream:stream.write(raw)
 path.chmod(420);need(path.read_bytes()==raw,'whole source copy')
def read(path,want):
 before=path.lstat();need(stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==420,'whole fixed source mode')
 raw=path.read_bytes();need(ident(before)==ident(path.lstat())and len(raw)==before.st_size and pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole stable frozen source')
 return raw,ident(before)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'source producer isolated')
payload=json.load(sys.stdin);need(set(payload)=={'files'}and len(payload['files'])==18,'all18 new public source files')
new={NAMESPACE+n:body.encode()for n,body in payload['files'].items()}
need(pin(new[NAMESPACE+'portable-retain800/candidate.json'])==CANDIDATE,'whole new candidate')
config=json.loads(new[NAMESPACE+'portable-retain800/candidate.json']);need(len(config['repository_inputs'])==726,'whole726 sources')
os.umask(0o022);ROOT.mkdir(parents=True,exist_ok=False);repo=ROOT/'repository';repo.mkdir();sources={}
for row in config['repository_inputs']:
 name=row['path'];rel=PurePosixPath(name);need(not rel.is_absolute()and'..'not in rel.parts and str(rel)==name,'closed source relative path')
 if name in new:
  raw=new[name];origin=None
 elif name.startswith(TEMPLATE_PREFIX):
  origin=TEMPLATE/name[len(TEMPLATE_PREFIX):];raw,identity=read(origin,row)
 else:
  origin=PARENT_REPOSITORY/name;raw,identity=read(origin,row)
 need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and row['mode']==420,'every whole candidate source')
 need(hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()==row['git_blob'],'every actual fixed Git blob')
 save(repo/name,raw);sources[name]=dict(**pin(raw),source_path=str(origin)if origin else'bounded-original-stdin',source_physical=identity if origin else None,target_physical=ident((repo/name).lstat()),physical_identity_transfer_granted=False)
for name,raw in new.items():
 if not(repo/name).exists():save(repo/name,raw)
 else:need((repo/name).read_bytes()==raw,'same exact provided source')
 if name.endswith('.py'):ast.parse(raw)
for name,row in sources.items():
 if row['source_path']!='bounded-original-stdin':
  raw,physical=read(Path(row['source_path']),row);need(physical==row['source_physical']and raw==(repo/name).read_bytes(),'every original whole physical source unchanged')
save(ROOT/'source-installation.json',encoded(dict(status='PASS_WHOLE726_ORIGINAL_SOURCE_BYTES_AND_SEPARATE_TARGET_IDENTITIES',repository_inputs=726,new_source_files=18,files=sources,native_executed=False,Torch_executed=False)))
supervisor=repo/config['entry_paths']['supervisor'];raw,identity=read(supervisor,SUPERVISOR)
spec=importlib.util.spec_from_file_location('portable3845_source_original_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
control=ROOT/'source-control';control.mkdir()
argv=[sys.executable,'-I','-S','-B',str(repo/NAMESPACE/'portable-source-proof-v1/check_source.py'),'--repository',str(repo),'--output',str(ROOT/'source-report.json')]
save(control/'request-intent.json',encoded(dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200,original_supervisor=SUPERVISOR)))
terminal=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False);save(control/'terminal.json',encoded(terminal))
need(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0
 and not any(terminal.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete original source phase')
raw=(ROOT/'source-report.json').read_bytes();result=json.loads(raw)
need(result['status']=='PASS_COMPLETE_PUBLIC_SOURCE_AND_ALL_ORIGINAL_ORCHESTRATOR_INVERSES_ONLY'and result['repository_inputs']==726 and result['complete175_template_gate']['source_files']==175,'whole source result')
print(json.dumps(dict(status=result['status'],report=pin(raw),source_files=726,terminal=dict(exit_code=terminal['exit_code'],stdout_bytes=terminal['stdout_bytes'],stderr_bytes=terminal['stderr_bytes'],timeout_seconds=1200),native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
