import pathlib,json,sys,hashlib,resource,signal,os,ast,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=time.monotonic();cpu=time.process_time()
raw=sys.stdin.buffer.read();q=json.loads(raw)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
roots=[pathlib.Path(x)for x in q['roots']]
assert len(roots)==2 and all(not p.exists()and not p.is_symlink()for p in roots)
for p in roots:p.mkdir(parents=False,exist_ok=False)
rows=[];copies={}
for x in q['files']:
 p=pathlib.Path(x['path']);assert sum(p.is_relative_to(r)for r in roots)==1
 if 'copy_from'in x:
  source=pathlib.Path(x['copy_from']);assert source.is_file()and not source.is_symlink();s=source.stat();b=source.read_bytes();assert source.stat()==s;copies[str(source)]=(s,b)
 else:b=x['text'].encode()
 assert pin(b)==x['pin']
 if p.suffix=='.py':ast.parse(b);compile(b,str(p),'exec')
 put(p,b);rows.append(dict(path=str(p),content=pin(b)))
for p,(s,b)in copies.items():assert pathlib.Path(p).stat()==s and pathlib.Path(p).read_bytes()==b
report=dict(status='PASS_CREATE_ONLY_BOTH_DD860_APPLICATION_CONTROL_SETS',files=rows,files_count=len(rows),input=pin(raw),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),native_started=False,reference_started=False,machine_reexecuted=False)
assert report['CPU_seconds']<=10 and report['wall_seconds']<=15
out=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
for root in roots:put(root/'MATERIALIZATION_REQUEST.json',raw);put(root/'MATERIALIZATION_REPORT.json',out)
print(json.dumps(dict(status=report['status'],files=len(rows),report=pin(out),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],no_application_started=True)),flush=True)
