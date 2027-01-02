#!/usr/bin/env python3
"""Read-only capture of already-completed mean SOURCE controls, full inverse proofs, and raw process records."""
import os,stat,json,hashlib,zipfile,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
R=Path('/home/qq/HeptaTorch-work/source-f32-rankn-mean-on5af9-r72-v1')
O=R/'source-core-custody-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def version(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 return [str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
assert not O.exists()
start=time.monotonic();rows=[];selected=[]
for p in sorted(R.rglob('*')):
 if not p.is_file():continue
 assert not p.is_symlink()
 name=str(p.relative_to(R));v=version(p);b=p.read_bytes();assert version(p)==v
 include='/package/' not in name and '/client/' not in name
 if name.endswith('/package/PROFILE.json'):include=True
 row=dict(path=name,content=pin(b),mode=stat.S_IMODE(p.stat().st_mode),physical_version_decimal=v,raw_in_archive=include)
 rows.append(row)
 if include:selected.append(row)
O.mkdir()
manifest=enc(dict(schema='heptatorch.mean-source.actual-core-custody.v1',root=str(R),all_observed_files=rows,raw_scope='all controls, source process streams/requests/terminals, full inverse relations, ENTRY, profiles and reports; other candidate source/client bytes remain in original package and are exactly specified by complete inverses',native_or_reference_reexecuted=False))
save(O/'MANIFEST.json',manifest)
with zipfile.ZipFile(O/'complete.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for row in selected+[dict(path='CAPTURE_MANIFEST.json',mode=0o644)]:
  b=manifest if row['path']=='CAPTURE_MANIFEST.json' else (R/row['path']).read_bytes()
  i=zipfile.ZipInfo(row['path'],(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|row['mode'])<<16;i.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
actual=[]
with zipfile.ZipFile(O/'complete.zip') as z:
 for i in z.infolist():
  b=z.read(i);got=pin(b)
  if i.filename=='CAPTURE_MANIFEST.json':assert b==manifest
  else:assert got==next(x['content'] for x in selected if x['path']==i.filename)
  actual.append(dict(path=i.filename,content=got,mode=(i.external_attr>>16)&0o777,CRC32=f'{i.CRC:08x}'))
for row in rows:
 p=R/row['path'];assert version(p)==row['physical_version_decimal'] and pin(p.read_bytes())==row['content']
b=(O/'complete.zip').read_bytes()
report=dict(schema='heptatorch.mean-source.actual-core-capture-result.v1',status='PASS',ZIP=pin(b),ZIP_members=len(actual),expanded_bytes=sum(x['content']['bytes'] for x in actual),all_observed_files=len(rows),captured_files=len(selected),manifest=pin(manifest),members=actual,CPU_seconds=time.process_time(),wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),no_programs_from_archive_executed=True)
save(O/'REPORT.json',enc(report));print(json.dumps(report))
