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
ROOT=Path('/tmp/heptatorch-typed2821-original146-complete-capsule-v1');ROOT.mkdir(exist_ok=False)
roots={'original146':Path("/tmp/heptatorch-typed2821-original146-regression-v1")}
selected={}
for label,root in roots.items():
 for p in sorted(root.rglob('*')):
  need(not p.is_symlink(),'no symlinks')
  if p.is_file():selected[label+'/'+p.relative_to(root).as_posix()]=p
build=Path('/tmp/heptatorch-typed-rankn2821-r3-explicit-v2/paired-v1/native-first')
for name in ('build.json','runtime.hepta','heptatorch'):selected['exact2821-build/'+name]=build/name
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
denied=[str(x.resolve()) for x in roots.values()]+[str(build.resolve())];audit={'original_open_attempts':0}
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
