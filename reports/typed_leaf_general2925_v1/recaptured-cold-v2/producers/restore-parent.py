#!/usr/bin/env python3
"""Stream the complete saved 2912 cold archive into a new physical namespace."""
import gzip,hashlib,json,os,stat,tarfile,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
ARCHIVE=ROOT/'HeptaTorch_FiveAxis2912_FirstCold_Complete55Objects_Originals_v1.zip'
OUT=ROOT/'restored2912'
EXPECTED='e8f9597fbe243278ca6e6cb295ceb6f5a62d366e124b6c3e0fee896224b8e7b5'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return dict(bytes=p.stat().st_size,sha256=h)
def read(f,dst=None):
 h=hashlib.sha256();n=0
 for b in iter(lambda:f.read(1048576),b''):
  h.update(b);n+=len(b)
  if dst is not None:dst.write(b)
 return dict(bytes=n,sha256=h.hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
before=pin(ARCHIVE);need(before==dict(bytes=19050116,sha256=EXPECTED),'complete saved ZIP')
need(os.getxattr(ARCHIVE,'user.library-file-id').decode()=='libfile_fde3_f-95a15c6dcda48191ab80d9c047ff2871_8da960a3c0b48191a74898256d846263','Library identity')
need(os.getxattr(ARCHIVE,'user.library-file-version')==b'0','saved version')
OUT.mkdir(exist_ok=False)
with zipfile.ZipFile(ARCHIVE) as z:
 names=z.namelist();need(len(names)==5 and len(set(names))==5,'five exact ZIP members')
 vername=next(n for n in names if n.endswith('.verification.json'))
 v=json.loads(z.read(vername));manname=v['manifest']['name'];gzname=v['tar_gzip']['name']
 zip_rows={}
 for n in names:
  with z.open(n) as f:zip_rows[n]=read(f)
 need(zip_rows[manname]=={k:v['manifest'][k] for k in ('bytes','sha256')},'whole manifest')
 need(zip_rows[gzname]=={k:v['tar_gzip'][k] for k in ('bytes','sha256')},'whole gzip')
 raw=z.read(manname);rows=[json.loads(x) for x in raw.splitlines()]
 need(len(rows)==333 and len({r['path'] for r in rows})==333,'complete 333-entry manifest')
 need(sum(r['type']=='file' for r in rows)==311 and sum(r['bytes'] for r in rows)==110620949,'complete file population')
 need(all(r['type'] in ('directory','file') for r in rows),'original has no links')
 (ROOT/'original-parent-manifest.jsonl').write_bytes(raw)
 count=0
 with z.open(gzname) as compressed:
  with gzip.GzipFile(fileobj=compressed,mode='rb') as gz:
   with tarfile.open(fileobj=gz,mode='r|') as tf:
    for ti in tf:
     need(count<len(rows),'no extra tar entries');r=rows[count]
     path=PurePosixPath(ti.name)
     need(not path.is_absolute() and '..' not in path.parts and str(path)==r['path'],'safe exact path')
     need(ti.mode==r['mode'],'exact mode')
     target=OUT.joinpath(*path.parts)
     if r['type']=='directory':
      need(ti.isdir(),'directory type');target.mkdir(parents=True,exist_ok=False);os.chmod(target,r['mode'])
     else:
      need(ti.isfile() and ti.size==r['bytes'],'regular exact size')
      target.parent.mkdir(parents=True,exist_ok=True)
      with target.open('xb') as f:got=read(tf.extractfile(ti),f)
      need(got=={k:r[k] for k in ('bytes','sha256')},'whole original file '+r['path']);os.chmod(target,r['mode'])
     count+=1
   need(count==len(rows),'exact tar EOF count')
   while gz.read(1048576):pass
  while compressed.read(1048576):pass
 need(z.testzip() is None,'whole ZIP CRC')
 restored=[]
 for r in rows:
  p=OUT/r['path'];s=p.lstat();need(stat.S_IMODE(s.st_mode)==r['mode'],'restored mode')
  if r['type']=='file':need(pin(p)=={k:r[k] for k in ('bytes','sha256')},'second complete restored read')
  else:need(stat.S_ISDIR(s.st_mode),'restored directory')
  restored.append(dict(archive_path=r['path'],original_source_path=r['source_path'],restored_path=str(p),type=r['type'],bytes=r['bytes'],sha256=r.get('sha256'),mode=r['mode'],device=s.st_dev,inode=s.st_ino))
 need(pin(ARCHIVE)==before,'archive unchanged')
 save(ROOT/'restored-parent-path-map.json',restored)
 report=dict(status='PASS_COMPLETE_SAVED2912_COLD_ARCHIVE_NEW_PHYSICAL_RESTORATION',archive=before,zip_members=zip_rows,tar_entries=count,files=311,raw_file_bytes=110620949,all_SHA_mode_type_CRC_EOF=True,original_producer_failure_preserved=v['archive_producer_terminal'],new_physical_paths=True,old_absolute_path_binding_not_transferred=True,new_native_or_Torch_execution=False)
 save(ROOT/'parent-restoration.json',report)
 print(json.dumps({k:report[k] for k in ('status','tar_entries','files','raw_file_bytes')}))
