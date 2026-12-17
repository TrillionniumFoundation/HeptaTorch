#!/usr/bin/env python3
import sys,os,json,hashlib,stat,tarfile,io,gzip
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,'regular single-link '+str(p))
 b=p.read_bytes();z=p.lstat();need(all(getattr(s,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'whole stable '+str(p));return b,s
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
ROOT=Path('/data/heptatorch-typed-rankn2821-reference48-complete-capsule-v1');ROOT.mkdir(exist_ok=False)
roots={'reference48':Path('/data/heptatorch-typed-rankn2821-reference48-v1')}
selected={}
for label,root in roots.items():
 for p in sorted(root.rglob('*')):
  need(not p.is_symlink(),'no symlinks')
  if p.is_file():selected[label+'/'+p.relative_to(root).as_posix()]=p
suite_path=roots['reference48']/'actual-v1/report.json'
suite_raw=read(suite_path)[0];need(pin(suite_raw)==dict(bytes=15833,sha256="2b1281d99ab759270e2691f28aafb9c0ca2469009eddd8809b42e1f5277e0a74"),'complete actual successful48 suite')
suite=json.loads(suite_raw);need(suite['status']=='PASS_COMPLETE_FIXED_TORCH48_AND_FULL_CUSTODY','actual48 completed')
for original,want in suite['fixed_sources'].items():
 p=Path(original);need(pin(read(p)[0])=={k:want[k] for k in ('bytes','sha256')},'whole original fixed source')
 selected['fixed_torch_ci_v2/'+p.name]=p
environment=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json')
need(pin(read(environment)[0])==suite['environment'],'whole original actual environment')
selected['environment.json']=environment
rows=[];objects={};archive=ROOT/'payload.tar.xz'
with tarfile.open(archive,'w:xz',preset=6) as tar:
 for rel,p in sorted(selected.items()):
  b,s=read(p);q=pin(b);obj='objects/'+q['sha256']
  if obj not in objects:
   ti=tarfile.TarInfo(obj);ti.size=len(b);ti.mode=0o600;ti.uid=ti.gid=0;ti.mtime=0;tar.addfile(ti,io.BytesIO(b));objects[obj]=q
  rows.append(dict(path=rel,original_path=str(p),object=obj,mode=stat.S_IMODE(s.st_mode),original_identity=[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns],**q))
for row in rows:
 b,s=read(row['original_path']);need(pin(b)=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(s.st_mode)==row['mode'],'all originals unchanged')
manifest=dict(schema='heptatorch.complete-physical-content-addressed-capsule.v1',members=rows,objects=objects,files=len(rows),logical_bytes=sum(r['bytes'] for r in rows),unique_files=len(objects),unique_bytes=sum(r['bytes'] for r in objects.values()),archive=pin(archive.read_bytes()),all_original_bytes_and_modes_saved=True)
save(ROOT/'manifest.json',manifest)
# Independent restoration begins with every original root denied by audit.
denied=[str(x.resolve()) for x in roots.values()]+[str(environment.resolve()),str(Path(next(iter(suite['fixed_sources']))).parent.resolve())];audit={'original_open_attempts':0}
def audit_hook(event,args):
 if event=='open' and args and isinstance(args[0],(str,bytes,os.PathLike)):
  path=os.path.abspath(os.fsdecode(args[0]))
  if any(path==x or path.startswith(x+'/') for x in denied):
   audit['original_open_attempts']+=1;raise RuntimeError('independent restore cannot read original '+path)
sys.addaudithook(audit_hook)
manifest2=json.loads((ROOT/'manifest.json').read_bytes());need(manifest2==manifest,'complete manifest roundtrip')
need(pin(archive.read_bytes())==manifest['archive'],'entire compressed archive')
restored=ROOT/'restored';restored.mkdir()
byobj={}
for row in manifest['members']:byobj.setdefault(row['object'],[]).append(row)
seen=set()
with tarfile.open(archive,'r:xz') as tar:
 for ti in tar:
  need(ti.isfile() and ti.name in objects and ti.name not in seen and ti.size==objects[ti.name]['bytes'],'exact archive member')
  seen.add(ti.name);b=tar.extractfile(ti).read();need(pin(b)==objects[ti.name],'whole archive member')
  for row in byobj[ti.name]:
   rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'safe exact member path')
   dest=restored/rel;dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open('xb') as h:h.write(b)
   dest.chmod(row['mode'])
need(seen==set(objects),'all unique object bodies restored')
lookup={r['original_path']:restored/r['path'] for r in rows};actual=[]
for r in rows:
 p=restored/r['path'];b,s=read(p);need(pin(b)=={k:r[k] for k in ('bytes','sha256')} and stat.S_IMODE(s.st_mode)==r['mode'],'every original byte and mode restored');actual.append(r['path'])
need({p.relative_to(restored).as_posix() for p in restored.rglob('*') if p.is_file()}==set(actual),'exact restored census')
owners={};endpoints=logical=framefiles=0
for r in rows:
 if r['path'].endswith('/frames.json'):
  frames=json.loads((restored/r['path']).read_bytes());framefiles+=1
  for frame in frames:
   for side in ('before','after'):
    row=frame[side];a=row['archive'];p=lookup[a['path']];compressed=read(p)[0]
    need(pin(compressed)=={k:a[k] for k in ('bytes','sha256')},'every physical Owner gzip referenced')
    key=(a['sha256'],row['raw']['sha256'])
    if key not in owners:
     raw=gzip.decompress(compressed);need(pin(raw)==row['raw'] and len(raw)==row['length'],'whole original logical Owner');owners[key]=len(raw)
    need(owners[key]==row['length'],'every Owner endpoint whole length');endpoints+=1;logical+=row['length']
need(audit['original_open_attempts']==0,'zero original reads')
report=dict(status='PASS_ALL_SELECTED_ORIGINAL_FILES_BYTES_MODES_AND_COMPLETE_OWNERS_RESTORED',files=len(rows),logical_file_bytes=manifest['logical_bytes'],unique_files=len(objects),unique_bytes=manifest['unique_bytes'],archive=manifest['archive'],manifest=pin((ROOT/'manifest.json').read_bytes()),frame_files=framefiles,Owner_endpoints=endpoints,unique_physical_Owner_archives=len(owners),logical_Owner_bytes=logical,original_read_audit=audit,source_native_rerun=False,independent_fixed_Torch_numerical_join=False)
save(ROOT/'restore-report.json',report);print(json.dumps(report),flush=True)

import base64
publication=ROOT/'publication';publication.mkdir()
manifest_body=(ROOT/'manifest.json').read_bytes()
(publication/'manifest.json').write_bytes(manifest_body)
rows=[]
for number,offset in enumerate(range(0,archive.stat().st_size,300000)):
 with archive.open('rb') as h:h.seek(offset);raw=h.read(300000)
 body=base64.b64encode(raw)+b'\n';name='payload.%03d.b64'%number;(publication/name).write_bytes(body)
 rows.append(dict(name=name,offset=offset,decoded=pin(raw),text=pin(body)))
save(publication/'parts.json',dict(schema='heptatorch.complete-archive-base64-parts.v1',whole=pin(archive.read_bytes()),parts=rows))
(publication/'restore-report.json').write_bytes((ROOT/'restore-report.json').read_bytes())
print(json.dumps(dict(publication=str(publication),files=[dict(name=q.name,**pin(q.read_bytes())) for q in sorted(publication.iterdir())])),flush=True)
