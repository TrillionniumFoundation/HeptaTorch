import hashlib,json,os,stat,sys,tarfile,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=Path('/tmp/heptatorch_scope_original220_cold_v1')
REPO=ROOT.parent/'root_cold2073/extracted/workspace'
PATH=REPO/'tests/current_runtime_process.py'
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def signature(s):
 return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(path):
 before=path.lstat();assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
 raw=path.read_bytes();assert signature(path.lstat())==signature(before) and len(raw)==before.st_size
 return raw,dict(**pin(raw),mode=stat.S_IMODE(before.st_mode),physical=signature(before))
def dump(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
 with path.open('xb')as f:f.write(raw)
 return pin(raw)
def archive(result):
 rows={};paths={}
 for category,root in [('own-cold-v1',OUT/'own-cold-v1'),('cold-process-v1',OUT/'cold-process-v1')]:
  assert root.is_dir() and not root.is_symlink()
  for p in sorted(root.rglob('*')):
   st=p.lstat()
   if stat.S_ISDIR(st.st_mode):continue
   assert stat.S_ISREG(st.st_mode) and st.st_nlink==1
   name=category+'/'+p.relative_to(root).as_posix()
   raw,meta=read(p);rows[name]=meta;paths[name]=p
 for rel in ['derive-cold.py','run-cold-supervised.py','cold-source-v3/build.py','cold-source-v3/artifacts39.py','cold-source-v3/whole-inverse.json']:
  p=ROOT/rel;raw,meta=read(p);name='execution-source/'+rel;rows[name]=meta;paths[name]=p
 arc=OUT/'own-cold-complete.tar.xz'
 with tarfile.open(arc,'x:xz',preset=6)as tf:
  for name in sorted(rows):
   raw,meta=read(paths[name]);assert meta==rows[name]
   tf.add(paths[name],arcname=name,recursive=False)
 checked=[]
 with tarfile.open(arc,'r:xz')as tf:
  for member in tf:
   assert member.isreg() and member.name in rows and member.name not in checked
   raw=tf.extractfile(member).read()
   assert pin(raw)=={k:rows[member.name][k]for k in ('bytes','sha256','git_blob_sha1')}
   assert member.size==len(raw) and member.mode==rows[member.name]['mode']
   checked.append(member.name)
 assert checked==sorted(rows)
 for name,p in paths.items():
  _,now=read(p);assert now==rows[name]
 raw,archive_record=read(arc)
 manifest=dict(schema='heptatorch.original-saved220.own-cold-complete-archive.v1',members=rows,
  files=len(rows),bytes=sum(r['bytes']for r in rows.values()),archive=archive_record,
  complete_archive_reopened_every_member=True,original_files_unchanged=True,
  original_process=result,no_runtime_execution=True)
 manifest_pin=dump(OUT/'own-cold-complete-manifest.json',manifest)
 print(json.dumps(dict(process=result,archive=archive_record,manifest=manifest_pin,files=len(rows),
  bytes=manifest['bytes']),sort_keys=True),flush=True)
if __name__=='__main__':
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 raw=PATH.read_bytes()
 assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
 module=types.ModuleType('original_process_supervisor');module.__file__=str(PATH)
 exec(compile(raw,str(PATH),'exec'),module.__dict__)
 OUT.mkdir(exist_ok=True)
 directory=OUT/'cold-process-v1';directory.mkdir(exist_ok=False)
 command=[sys.executable,'-I','-S','-B',str(ROOT/'cold-source-v3/build.py')]
 result=module.execute(command,directory,2100,cwd=ROOT)
 assert PATH.read_bytes()==raw
 archive(result)
 raise SystemExit(result['exit_code'] if result['exit_code'] is not None else 125)

