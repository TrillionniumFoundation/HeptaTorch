#!/usr/bin/env python3
"""Single new cold execution; complete original outputs archived before return."""
import hashlib,json,os,stat,sys,tarfile,types
from pathlib import Path
ROOT=Path('/tmp/heptatorch_select_scatter60006_sixdtype_v2')
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def signature(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'regular original');b=p.read_bytes()
 need(signature(s)==signature(p.lstat())and len(b)==s.st_size,'stable original');return b
def dump(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'whole report');return pin(b)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated Python')
source=ROOT/'repository/tests/current_runtime_process.py';raw=read(source)
need(pin(raw)['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','original supervisor')
m=types.ModuleType('original_scatter_cold_supervisor');m.__file__=str(source)
exec(compile(raw,str(source),'exec',dont_inherit=True,optimize=0),m.__dict__)
supervision=ROOT/'cold-supervision-v1';supervision.mkdir()
argv=[sys.executable,'-I','-S','-B',str(ROOT/'cold-v1/build.py'),
 '--source-report-sha256','79e5b63bf8fa183b1c0506820b814efe1df2d7c0a52a56b4a99c328191e9a793',
 '--cold-source-lock-sha256','1d0eb5c3a425ec90f52b8f849eae0d8eb81fbcc5220ea33914807f8eabc9fb04']
receipt=m.execute(argv,supervision,2400,cwd=ROOT/'repository')
sealed=ROOT/'sealed-cold-v1';sealed.mkdir()
files={}
for directory in ('own-cold-v1','cold-supervision-v1','cold-v1'):
 d=ROOT/directory
 if not d.exists():continue
 for p in sorted(d.rglob('*')):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):continue
  b=read(p);name=str(p.relative_to(ROOT))
  files[name]=dict(**pin(b),mode=stat.S_IMODE(s.st_mode),physical=list(signature(s)))
archive=sealed/'complete-cold.tar.xz'
with archive.open('xb')as stream:
 with tarfile.open(fileobj=stream,mode='w:xz',format=tarfile.PAX_FORMAT,preset=6)as tf:
  for name in files:tf.add(ROOT/name,arcname=name,recursive=False)
seen=set()
with tarfile.open(archive,'r:xz')as tf:
 for member in tf:
  need(member.isfile()and member.name in files and member.name not in seen,'exact ordinary archive census')
  original=files[member.name];b=tf.extractfile(member).read()
  need(pin(b)=={k:original[k]for k in ('bytes','sha256','git_blob_sha1')}and member.mode==original['mode'],'full member readback')
  need(pin(read(ROOT/member.name))==pin(b),'original file unchanged');seen.add(member.name)
need(seen==set(files),'every original file')
ap=pin(read(archive))
manifest=dict(schema='heptatorch.select-scatter60006.sixdtype-own-cold-archive.v2',archive=ap,members=files,
 member_count=len(files),member_bytes=sum(x['bytes']for x in files.values()),full_readback=True,
 original_supervisor=receipt,source_sha256='a3db78b30af433974d357309e38810144ea5c16c607f892eff353436f8073df0',
 native_executed=False,Torch_executed=False)
mp=dump(sealed/'manifest.json',manifest)
summary=dict(status='ARCHIVED_ORIGINAL_COLD',outer=receipt,archive=ap,manifest=mp,
 member_count=len(files),member_bytes=manifest['member_bytes'])
if (ROOT/'own-cold-v1/report.json').exists():
 b=read(ROOT/'own-cold-v1/report.json');summary['original_report']=pin(b)
 report=json.loads(b);summary['cold_status']=report['status'];summary['native']=report.get('native')
dump(sealed/'summary.json',summary)
print(json.dumps({k:v for k,v in summary.items()if k!='outer'},sort_keys=True))
need(receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']
 and not any(receipt.get(k)for k in ('forced_cleanup','execution_error','cleanup_errors','running_descendants_after_cleanup')),
 'single original cold process succeeded')
