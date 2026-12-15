import hashlib,json,os,stat,types
from pathlib import Path
R=Path('/tmp/heptatorch_select_scatter60006_sixdtype_v2')
P=Path('/tmp/heptatorch_scope_public_gap2379_v1')
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def sig(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,sha=None):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 b=p.read_bytes();assert sig(p.lstat())==sig(s) and len(b)==s.st_size
 assert sha is None or identity(b)['sha256']==sha
 return b
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 with os.fdopen(fd,'wb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b and stat.S_IMODE(p.lstat().st_mode)==mode
def save(p,value):
 b=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();put(p,b);return identity(b)
m=types.ModuleType('sixdtype_cold');m.__file__=str(R/'cold-v1/build.py')
raw=read(R/'cold-v1/build.py','5d1952e00431bc6eb9177e907d070db7ee6bbd850129a3a33276974eed024869')
exec(compile(raw,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
for name,sha in [('cold-v1/artifacts43.py','7438a3a79319110bb6a3ca91edaade83aca60837a8fbdf269d3955c08890c634'),
('cold-v1/whole-inverse.json','5a8e7deef1411d2b19377fc030866f6d8636cf5a4ee781fdb1f191e3d1707e68')]:read(R/name,sha)
copied={}
for name,sha in m.FIXED.items():
 dst=R/'repository'/name
 if not dst.exists():
  src=P/'repository'/name;s=src.lstat();b=read(src,sha);put(dst,b);assert sig(src.lstat())==sig(s)
 read(dst,sha);copied[str(dst.relative_to(R))]=identity(read(dst))
tools={}
for name,sha in m.TOOLS.items():
 src=P/'tools'/name;s=src.lstat();b=read(src,sha);put(R/'tools'/name,b,0o500)
 assert sig(src.lstat())==sig(s)
 tools[name]=dict(**identity(b),original_path=str(src),original_before=sig(s),original_after=sig(src.lstat()),
                 new_path=str(R/'tools'/name),new_physical=sig((R/'tools'/name).lstat()))
inv=json.loads(read(R/'cold-v1/whole-inverse.json'))
for name in ['build','reader']:
 row=inv[name];v=row['after']
 for e in reversed(row['edits']):
  assert v.count(e['after'])==e['count'];v=v.replace(e['after'],e['before'])
 assert v==row['before']
paths=['cold-v1/build.py','cold-v1/artifacts43.py','source-lock.json','source-v1/report.json','source-v1/partition/manifest.json']+['repository/'+x for x in m.FIXED]+['tools/'+x for x in m.TOOLS]
assert len(paths)==len(set(paths))==17
for name in paths:
 if name.endswith('.py'):compile(read(R/name),str(R/name),'exec',dont_inherit=True,optimize=0)
proof=m.module(R/'cold-v1/artifacts43.py','sixdtype_reader').proof(R/'repository')
lock=dict(schema='heptatorch.select-scatter60006.sixdtype-frozen-cold-source.v2',
files={p:identity(read(R/p)) for p in sorted(paths)},source=identity(read(R/'generated-v1/aggregate.hepta')),
objects=43,tool_processes=44,artifacts=135,new_native=None,
original_tool_transport={'bytes':3172916,'git_blob_sha1':'f949272949adcb64843a9d144ea57519d7a1d993','sha256':'afe221e35d09143f3185914b0f83200eadec93d8195e3ee3b7831f98dc14781c'},
current_independent_tool_copies=tools)
lp=save(R/'cold-v1/lock.json',lock)
report=dict(status='FROZEN_NOT_EXECUTED',lock=lp,whole_inverse=True,AST=True,copies=copied,tools=tools,
original_reader_proof=proof,compiler_executed=False,native_executed=False,prior_f32_qualification_inherited=False)
rp=save(R/'cold-v1/freeze-report.json',report)
print(json.dumps(dict(status=report['status'],lock=lp,report=rp),sort_keys=True))
