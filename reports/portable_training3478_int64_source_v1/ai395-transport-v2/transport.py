#!/usr/bin/env python3
"""Restore exactly44 published source inputs; execute no restored program."""
import hashlib,json,os,shutil,stat,sys,time,traceback,urllib.request
from pathlib import Path
PRIOR_ROOT=Path('/tmp/heptatorch-e891-ai395-source-inputs-c10d-v1')
ROOT=Path('/tmp/heptatorch-e891-ai395-source-inputs-http-c10d-v2')
REFS={'f7797bf6aede98e5e3ee6067277a278a5300d0c7','56e03613804e667beff33c3c358cb8608c21a09a','938874cdcff092fb6aae131d0570ff8f56d41ce2'}
GROUPS={'tools/current_runtime/portable_training3478_source_v1':15,'tools/current_runtime/portable_training3478_cold_v1':6,'tools/current_runtime/portable_training3478_int64_source_v1':5,'tools/current_runtime/typed_overlap_training3478_int64_argument_v1':18}
PREFIX='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o644);assert p.read_bytes()==b
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return dict(path=str(p),**pin(b),git_blob=git(b),mode=stat.S_IMODE(s.st_mode),device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
manifest_url=PREFIX+'0eed51343a919fdf15775ef25a3b4135dfda0519/reports/portable_training3478_int64_source_v1/source-v1/ai395-source-deployment-inputs.json'
request=urllib.request.Request(manifest_url,headers={'User-Agent':'HeptaTorch-Fixed-Source-Transport/2'})
with urllib.request.urlopen(request,timeout=20)as response:
 assert response.geturl()==manifest_url;raw=response.read(26171)
assert pin(raw)==dict(bytes=26170,sha256='b870764fce13fb6cb4df7ccaa196c05ff35dba5f56059c9de80eab82d4348397')
assert git(raw)=='031cc206a9e45930b5c506c057865aacd3a0d80e'
manifest=json.loads(raw);rows=manifest['files']
assert manifest['schema']=='heptatorch.e891.complete-portable-source-deployment.v1'
assert len(rows)==44 and len({r['path']for r in rows})==44 and sum(r['bytes']for r in rows)==13563539
counts={g:0 for g in GROUPS}
for r in rows:
 p=Path(r['path']);assert not p.is_absolute()and all(x not in('.','..','')for x in p.parts)and '\\'not in r['path']
 group=next((g for g in GROUPS if r['path'].startswith(g+'/')),None);assert group is not None;counts[group]+=1
 assert r['ref']in REFS and r['url']==PREFIX+r['ref']+'/'+r['path']
 assert type(r['bytes'])is int and 0<r['bytes']<=1048576 and r['mode']==0o644
assert counts==GROUPS
assert not PRIOR_ROOT.exists()and not PRIOR_ROOT.is_symlink(),'prior uncertain workload output must remain absent'
ROOT.mkdir(mode=0o700,exist_ok=False)
report=dict(schema='heptatorch.e891.ai395.fixed-input-transport.v1',status='RUNNING',source_program_executed=False,native_executed=False,Torch_executed=False,files={})
started=time.monotonic()
try:
 report['manifest']=save(ROOT/'deployment-inputs.json',raw)
 report['free_bytes_before']=shutil.disk_usage(ROOT).free
 assert report['free_bytes_before']>=21*(1<<30),'original initial disk floor'
 for i,r in enumerate(rows):
  remaining=600-(time.monotonic()-started);assert remaining>0,'whole transport deadline'
  req=urllib.request.Request(r['url'],headers={'User-Agent':'HeptaTorch-Fixed-Source-Transport/1'})
  with urllib.request.urlopen(req,timeout=min(30,remaining))as response:
   assert response.geturl()==r['url'];data=response.read(r['bytes']+1)
  if pin(data)!={k:r[k]for k in('bytes','sha256')}or git(data)!=r['git_blob']:
   save(ROOT/'refused'/('input-%03d.bin'%i),data);raise AssertionError('whole input mismatch '+r['path'])
  report['files'][r['path']]=save(ROOT/'repository'/r['path'],data)
 assert {p.relative_to(ROOT/'repository').as_posix()for p in(ROOT/'repository').rglob('*')if p.is_file()}==set(report['files'])
 for row in report['files'].values():
  p=Path(row['path']);s=p.lstat();b=p.read_bytes()
  assert pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_blob']
  assert stat.S_IMODE(s.st_mode)==row['mode']and s.st_dev==row['device']and s.st_ino==row['inode']and s.st_mtime_ns==row['mtime_ns']and s.st_ctime_ns==row['ctime_ns']and s.st_nlink==1
 report['free_bytes_after']=shutil.disk_usage(ROOT).free
 assert report['free_bytes_after']>=20*(1<<30),'original running disk floor'
 assert not PRIOR_ROOT.exists()and not PRIOR_ROOT.is_symlink(),'no late original output accepted'
 report['status']='PASS_COMPLETE44_FIXED_INPUT_TRANSPORT_ONLY'
except BaseException:
 report.update(status='FAIL_FIXED_INPUT_TRANSPORT',error=traceback.format_exc());raise
finally:
 report['elapsed_seconds']=time.monotonic()-started
 save(ROOT/'report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
 print(json.dumps({k:report[k]for k in('status','elapsed_seconds','source_program_executed','native_executed')},sort_keys=True))
