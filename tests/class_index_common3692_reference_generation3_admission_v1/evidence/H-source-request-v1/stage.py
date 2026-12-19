import ast,gzip,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary full input')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'complete stable input');return b
def write(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as stream:stream.write(b)
    p.chmod(mode);need(read(p)==b,'full new source write and reread')
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated flags')
compressed=read(Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/generation3-reference-source-payload-v1.json.gz'));need(pin(compressed)=={'bytes': 153059, 'sha256': '2ce6dcdf94d6e41adc139a0f7d0c37891d954d4fe157d224ac6dfc9e4e9ef225'},'entire create-only payload')
raw=gzip.decompress(compressed);need(pin(raw)=={'bytes': 792726, 'sha256': '6872ddd69ca3148fcf76350949309f5a2413ad2194aca8273ded70c8d553a203'},'full decompressed source payload');v=json.loads(raw)
root=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/admission-source-v1');need(not root.exists() and not root.is_symlink(),'fresh independent source root');root.mkdir()
source=root/'source'
need(len(v['source_files'])==88,'all88 frozen source files')
for name,text in v['source_files'].items():
    p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,'normalized whole source name');write(source/p,text.encode())
    if name.endswith('.py'):ast.parse(text,filename=name)
need(pin(read(source/'source-lock.json'))==v['source_lock'],'whole frozen source lock')
lock=json.loads(read(source/'source-lock.json'));need(set(v['source_files'])==set(lock['files'])|{'source-lock.json'},'complete closed source population')
for name,want in lock['files'].items():need(pin(read(source/name))==want and stat.S_IMODE((source/name).lstat().st_mode)==0o644,'full source bytes and mode')
process=root/'current_runtime_process.py';write(process,v['original_process_source'].encode())
need(pin(read(process))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire unchanged original supervisor')
spec=importlib.util.spec_from_file_location('generation3_original_source_process',process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
directory=root/'source-process';directory.mkdir()
argv=[sys.executable,'-I','-S','-B','-u',str(source/'source_check.py'),'--report',str(root/'source-admission.json')]
write(root/'source-request.json',enc(dict(argv=argv,cwd=str(root),timeout_seconds=300)))
terminal=P.execute(argv,directory,300,cwd=root,mirror_stderr=False);write(directory/'terminal.json',enc(terminal),0o600)
bad=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and terminal['timeout_seconds']==300 and not any(terminal.get(k) for k in bad),'all complete original source process gates')
for channel in ('stdout','stderr'):need(pin(read(directory/('runner.'+channel)))==dict(bytes=terminal[channel+'_bytes'],sha256=terminal[channel+'_sha256']),'all original source streams')
proof=read(root/'source-admission.json');q=json.loads(proof)
need(q['status']=='PASS_COMPLETE_ORIGINAL_ELEVEN_GENERATION3_REFERENCE_SOURCE_ONLY' and q['files']==88 and len(q['negative_controls'])==6 and all(x['status']=='REJECTED' for x in q['negative_controls']) and q['source_only'] and not q['physical_rebind_executed'] and not q['numerical_qualification_granted'],'entire actual new source gate and retained scope')
for name,text in v['source_files'].items():need(read(source/name)==text.encode(),'all88 whole source rereads')
need(read(process)==v['original_process_source'].encode() and read(Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/generation3-reference-source-payload-v1.json.gz'))==compressed,'whole input payload and original supervisor stable')
report=dict(schema='heptatorch.ND192.generation3.actual-source-process.v1',status='PASS_ORIGINAL_SUPERVISED_COMPLETE88_REFERENCE_SOURCE',source_proof=pin(proof),source_proof_mode=stat.S_IMODE((root/'source-admission.json').lstat().st_mode),source_lock=v['source_lock'],process=terminal,files=88,original_source_timeout=300,physical_rebind_executed=False,Torch_executed=False,native_executed=False,numerical_qualification_granted=False)
write(root/'report.json',enc(report),0o600);print(json.dumps(dict(status=report['status'],source_proof=report['source_proof'],source_proof_mode=report['source_proof_mode'],report=pin(read(root/'report.json'))),sort_keys=True),flush=True)
