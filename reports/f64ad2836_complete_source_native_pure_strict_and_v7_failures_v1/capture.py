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
ROOT=Path('/tmp/heptatorch-f64ad2836-complete-source-native-pure-strict-and-v7-failures-v1');ROOT.mkdir(exist_ok=False)
roots={
 'runtime2836':Path('/tmp/heptatorch-root-f64ad-v8-runtime-v1'),
 'source-v7':Path('/workspace/scratch/26f138161a0c/HeptaTorch-r56-f64ad/successor-v7'),
 'source-v8':Path('/workspace/scratch/26f138161a0c/HeptaTorch-r56-f64ad/successor-v8'),
 'failed-v7-runtime-v2':Path('/tmp/heptatorch-root-f64ad-v7-runtime-v2'),
 'failed-v7-empty-preflight-v1':Path('/tmp/heptatorch-root-f64ad-v7-runtime-v1'),
 'pure-source':Path('/tmp/heptatorch-r3-f64ad2836-pure48-source-v1'),
 'pure48':Path('/tmp/heptatorch-r3-f64ad2836-pure48-v1'),
 'strict-source':Path('/tmp/heptatorch-r3-f64ad2836-strict48-source-v1'),
 'strict48':Path('/tmp/heptatorch-r3-f64ad2836-strict48-v1'),
 'strict-actual-process':Path('/tmp/heptatorch-r3-f64ad2836-strict48-actual-v1'),
 'reference-relocation':Path('/tmp/heptatorch-r3-f64ad2836-reference48-relocated-v1'),
 'authority':Path('/tmp/heptatorch-r3-f64ad2836-qualification-authority-v1'),
}
selected={};directories=[]
for label,root in roots.items():
 need(root.is_dir() and not root.is_symlink(),'all explicitly selected roots exist')
 for p in [root]+sorted(root.rglob('*')):
  need(not p.is_symlink(),'no symlinks')
  rel=label+('/'+p.relative_to(root).as_posix() if p!=root else '')
  if p.is_file():selected[rel]=p
  elif p.is_dir():
   st=p.lstat();directories.append(dict(path=rel,original_path=str(p),mode=stat.S_IMODE(st.st_mode)))
  else:raise ValueError('nonordinary selected path '+str(p))
originals={str(p) for p in selected.values()};dependencies={};build=roots['runtime2836']/'paired-v8/native-first'
for directory in ('native-first','native-second'):
 body=json.loads((roots['runtime2836']/'paired-v8'/directory/'build.json').read_bytes())
 for path,want in body['inputs'].items():
  old=dependencies.setdefault(path,want);need(old==want,'same two-cold input pins')
strict=json.loads((roots['strict48']/'report.json').read_bytes())
for path,want in strict['inputs'].items():
 old=dependencies.setdefault(path,{k:want[k] for k in ('bytes','sha256')})
 need({k:old[k] for k in ('bytes','sha256')}=={k:want[k] for k in ('bytes','sha256')},'same strict/build dependency pins')
for index,(path,want) in enumerate(sorted(dependencies.items())):
 b,st=read(path);need(pin(b)=={k:want[k] for k in ('bytes','sha256')},'whole actual build and strict dependency')
 if path not in originals:
  selected['complete-dependencies/%04d-%s'%(index,Path(path).name)]=Path(path);originals.add(path)
directories.append(dict(path='complete-dependencies',original_path=None,mode=0o755))

rows=[];objects={};archive=ROOT/'payload.tar.xz'
with tarfile.open(archive,'w:xz',preset=6) as tar:
 for rel,p in sorted(selected.items()):
  b,s=read(p);q=pin(b);obj='objects/'+q['sha256']
  if obj not in objects:
   ti=tarfile.TarInfo(obj);ti.size=len(b);ti.mode=0o600;ti.uid=ti.gid=0;ti.mtime=0;tar.addfile(ti,io.BytesIO(b));objects[obj]=q
  rows.append(dict(path=rel,original_path=str(p),object=obj,mode=stat.S_IMODE(s.st_mode),original_identity=[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns],**q))
for row in rows:
 b,s=read(row['original_path']);need(pin(b)=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(s.st_mode)==row['mode'],'all originals unchanged')
manifest=dict(schema='heptatorch.complete-physical-content-addressed-capsule-with-directories.v2',directories=directories,complete_build_and_strict_dependency_pins=dependencies,members=rows,objects=objects,files=len(rows),logical_bytes=sum(r['bytes'] for r in rows),unique_files=len(objects),unique_bytes=sum(r['bytes'] for r in objects.values()),archive=pin(archive.read_bytes()),all_original_bytes_and_modes_saved=True)
save(ROOT/'manifest.json',manifest)
# Independent restoration begins with every original root denied by audit.
denied=[str(x.resolve()) for x in roots.values()]+[str(x.resolve()) for x in selected.values()];audit={'original_open_attempts':0}
def audit_hook(event,args):
 if event=='open' and args and isinstance(args[0],(str,bytes,os.PathLike)):
  path=os.path.abspath(os.fsdecode(args[0]))
  if any(path==x or path.startswith(x+'/') for x in denied):
   audit['original_open_attempts']+=1;raise RuntimeError('independent restore cannot read original '+path)
sys.addaudithook(audit_hook)
manifest2=json.loads((ROOT/'manifest.json').read_bytes());need(manifest2==manifest,'complete manifest roundtrip')
need(pin(archive.read_bytes())==manifest['archive'],'entire compressed archive')
restored=ROOT/'restored';restored.mkdir()
for row in sorted(manifest['directories'],key=lambda x:len(Path(x['path']).parts)):
 rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'safe exact directory path')
 dest=restored/rel;dest.mkdir(parents=True,exist_ok=True);dest.chmod(row['mode'])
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
need({p.relative_to(restored).as_posix() for p in restored.rglob('*') if p.is_dir()}=={x['path'] for x in manifest['directories']},'exact restored directory census including original empty preflight')
for d in manifest['directories']:need(stat.S_IMODE((restored/d['path']).lstat().st_mode)==d['mode'],'every original directory mode restored')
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
report=dict(status='PASS_ALL_SELECTED_ORIGINAL_FILES_BYTES_MODES_AND_COMPLETE_OWNERS_RESTORED',files=len(rows),directories=len(directories),explicit_original_empty_preflight_preserved=(restored/'failed-v7-empty-preflight-v1').is_dir(),complete_build_and_strict_dependencies=len(dependencies),logical_file_bytes=manifest['logical_bytes'],unique_files=len(objects),unique_bytes=manifest['unique_bytes'],archive=manifest['archive'],manifest=pin((ROOT/'manifest.json').read_bytes()),frame_files=framefiles,Owner_endpoints=endpoints,unique_physical_Owner_archives=len(owners),logical_Owner_bytes=logical,original_read_audit=audit,source_native_rerun=False,independent_fixed_Torch_numerical_join=False)
save(ROOT/'restore-report.json',report);print(json.dumps(report),flush=True)
