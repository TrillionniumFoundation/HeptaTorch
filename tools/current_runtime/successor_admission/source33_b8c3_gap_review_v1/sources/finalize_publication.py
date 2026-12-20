"""Seal publication rows after complete data-only fresh restoration."""
from pathlib import Path
import hashlib,json,os,stat
P=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-scan480-source33-b8c3-publication-v1/repository/tools/current_runtime/successor_admission/source33_b8c3_gap_review_v1");Q=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-scan480-source33-b8c3-publication-v1")
def sha(b):return hashlib.sha256(b).hexdigest()
def oid(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def read(p):
 s=p.lstat();b=p.read_bytes();t=p.lstat()
 assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns)
 return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o644);assert read(p)==b
verified=[]
for version in ('v1','v2'):
 control=Q/('portable-readback-'+version+'-control');actual=Q/('portable-readback-'+version)
 terminal=json.loads(read(control/'terminal.json'));report=json.loads(read(actual/'report.json'))
 assert terminal['exit_code']==0 and not terminal['timed_out']and terminal['stdout_eof']and terminal['stderr_eof']and terminal['stderr_bytes']==0
 assert report['status']=='PASS_COMPLETE_STATIC_PACKAGE_BYTES'and report['originals']==84 and report['extra_historical_Git_sources']==11
 assert len(report['restored_files'])==(95 if version=='v1' else 102)
 if version=='v2':assert report['followup_receipt_count']==7
 records=[]
 for src,name in [(actual/'report.json','report.json')]+[(control/n,n)for n in('request.json','stdout','stderr','terminal.json')]:
  b=read(src);target=P/'verification'/version/name;write(target,b);records.append(dict(path=target.relative_to(P).as_posix(),bytes=len(b),sha256=sha(b)))
 runner=Q/('run_portable_readback.py'if version=='v1'else'run_portable_readback_v2.py');b=read(runner);write(P/'verification'/version/'controller.py',b)
 verified.append(dict(version=version,exit_code=0,elapsed_seconds=terminal['elapsed_seconds'],memory_max_bytes=268435456,
                      restored_files=len(report['restored_files']),files=records,source33_executed=False,native_executed=False,Torch_executed=False))
write(P/'PORTABLE_VERIFICATION.json',enc(dict(schema='heptatorch.source33.data-restoration-summary.v1',scope='Complete data readers only; no archived source proof executed.',runs=verified)))
files=[]
for p in sorted(P.rglob('*')):
 if not p.is_file():continue
 b=read(p);p.chmod(0o644)
 files.append(dict(path=p.relative_to(P).as_posix(),bytes=len(b),sha256=sha(b),git_blob_sha1=oid(b),mode=0o644))
assert all(r['path']!='publication-manifest.json'for r in files)
manifest=dict(schema='heptatorch.source33.gap-review-publication-manifest.v1',namespace='tools/current_runtime/successor_admission/source33_b8c3_gap_review_v1',
 review_base='9982f03a9a9f01bfe53734df2e58419a7b6debe1',files=files,files_excluding_this_manifest=len(files),
 bytes_excluding_this_manifest=sum(r['bytes']for r in files),source33_executed=False,native_executed=False,Torch_executed=False)
m=enc(manifest);write(P/'publication-manifest.json',m)
files.append(dict(path='publication-manifest.json',bytes=len(m),sha256=sha(m),git_blob_sha1=oid(m),mode=0o644))
namespace=manifest['namespace']
rows=[dict(r,relative=r['path'],path=namespace+'/'+r['path'],source=str(P/r['path']))for r in sorted(files,key=lambda x:x['path'])]
write(Q/'prepared-rows.json',enc(rows))
summary=dict(namespace=namespace,files=len(rows),bytes=sum(r['bytes']for r in rows),manifest_bytes=len(m),manifest_sha256=sha(m),
 manifest_git_blob=oid(m),prepared_rows=str(Q/'prepared-rows.json'),portable_restoration_v2_files=102,source33_qualified=False)
write(Q/'publication-summary.json',enc(summary));print(json.dumps(summary,sort_keys=True))
