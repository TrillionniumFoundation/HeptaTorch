#!/usr/bin/env python3
import hashlib,io,json,os,stat,tarfile
from pathlib import Path
SRC=Path('/tmp/heptatorch-build-r57-current3070-f32-application-v1')
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 package=HERE/'package';package.mkdir(exist_ok=False)
 entries=sorted(SRC.rglob('*'));files=[];dirs={}
 assert entries and all(not p.is_symlink() for p in entries)
 for p in entries:
  if p.is_dir():dirs[p.relative_to(SRC).as_posix()]=stat.S_IMODE(p.stat().st_mode)
  else:assert stat.S_ISREG(p.lstat().st_mode)
 with tarfile.open(package/'payload.tar.xz','x:xz',preset=6,format=tarfile.PAX_FORMAT) as tf:
  for p in entries:
   if p.is_dir():continue
   a=p.lstat();b=p.read_bytes();z=p.lstat();assert ident(a)==ident(z) and len(b)==a.st_size
   name=p.relative_to(SRC).as_posix();assert not name.startswith('/') and '..' not in Path(name).parts
   ti=tarfile.TarInfo(name);ti.size=len(b);ti.mode=stat.S_IMODE(a.st_mode);ti.mtime=a.st_mtime_ns//1000000000;tf.addfile(ti,io.BytesIO(b))
   files.append(dict(path=str(p),member=name,mode=ti.mode,identity=ident(a),**pin(b)))
 assert len(files)==119
 for r in files:
  p=Path(r['path']);assert ident(p.lstat())==r['identity'] and pin(p.read_bytes())=={k:r[k] for k in ('bytes','sha256')}
 archive=pin((package/'payload.tar.xz').read_bytes())
 manifest=dict(schema='heptatorch.current3070.original-f32-three-step.complete119.v1',source_root=str(SRC),files=files,directories=dirs,archive=archive,total_files=len(files),total_bytes=sum(r['bytes'] for r in files),full_external_build_products_included=False,external_build_inputs_bound_by_original_complete_admission=True)
 save(package/'manifest.json',manifest)
 result=dict(status='PASS_CAPTURE_ALL119_ORIGINAL_FILES_AND_MODES',files=len(files),bytes=manifest['total_bytes'],directories=len(dirs),archive=archive,manifest=pin((package/'manifest.json').read_bytes()),native_executed=False,Torch_executed=False)
 save(HERE/'capture-report.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
