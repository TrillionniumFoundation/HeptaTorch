import sys,json,hashlib,pathlib,os,ast,time,resource,signal
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
b=sys.stdin.buffer.read(1048577);assert len(b)<=1048576 and hashlib.sha256(b).hexdigest()==sys.argv[1]
q=json.loads(b);root=pathlib.Path(q['root']);assert str(root)=='/home/qq/HeptaTorch-work/source-adagrad-f64-step-and-lease-r71-v3' and not root.exists()
for p in root.parents:assert not p.is_symlink()
rows=[]
for x in q['files']:
 p=pathlib.PurePosixPath(x['path']);assert not p.is_absolute()and '..'not in p.parts
 a=x['raw'].encode();assert pin(a)==x['content']
 if p.suffix=='.py':ast.parse(a);compile(a,str(p),'exec')
for role in ('source_parent','source_entry','client_parent'):
 p=pathlib.Path(q[role]);assert p.exists()and all(not x.is_symlink()for x in(p,*p.parents))
root.mkdir()
for x in q['files']:
 p=root/x['path'];p.parent.mkdir(parents=True,exist_ok=True);a=x['raw'].encode()
 with p.open('xb')as f:assert f.write(a)==len(a);f.flush();os.fsync(f.fileno())
 assert pin(p.read_bytes())==x['content'];rows.append(dict(path=str(p),content=x['content']))
with(root/'MATERIALIZATION_REQUEST.json').open('xb')as f:f.write(b)
r=dict(status='PASS_COMPLETE_CREATE_ONLY_FROZEN_CONTROLS',packet=pin(b),files=rows,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,native_executed=False,compiler_executed=False,Torch_executed=False)
assert r['CPU_seconds']<=10 and r['wall_seconds']<=15
rb=(json.dumps(r,sort_keys=True,indent=2)+'\n').encode()
with(root/'MATERIALIZATION_REPORT.json').open('xb')as f:f.write(rb)
print(json.dumps(dict(status=r['status'],report=pin(rb),CPU_seconds=r['CPU_seconds'],wall_seconds=r['wall_seconds'])),flush=True)
