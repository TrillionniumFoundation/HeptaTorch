#!/usr/bin/env python3
"""Run once under the original process supervisor; retain every output and re-read every archive member."""
import argparse,hashlib,json,os,resource,stat,sys,tarfile,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE=HERE.parent
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def sig(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single link')
 raw=path.read_bytes();need(sig(a)==sig(path.lstat())and len(raw)==a.st_size,'stable full input')
 return raw,dict(**pin(raw),physical=sig(a),mode=stat.S_IMODE(a.st_mode))
def dump(path,obj):
 raw=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with path.open('xb')as f:f.write(raw)
 return pin(raw)
def archive(out,result):
 rows={};paths={}
 for category,root in [('native',out/'native'),('process',out/'process'),('execution-source',HERE)]:
  if not root.exists():continue
  need(root.is_dir()and not root.is_symlink(),'original output directory')
  for p in sorted(root.rglob('*')):
   s=p.lstat()
   if stat.S_ISDIR(s.st_mode):continue
   raw,meta=read(p);name=category+'/'+p.relative_to(root).as_posix()
   need(name not in rows,'unique member');rows[name]=meta;paths[name]=p
 target=out/'complete.tar.xz'
 with tarfile.open(target,'x:xz',preset=6)as tf:
  for name in sorted(rows):
   _,now=read(paths[name]);need(now==rows[name],'original member physically unchanged')
   tf.add(paths[name],arcname=name,recursive=False)
 seen=[]
 with tarfile.open(target,'r:xz')as tf:
  for m in tf:
   need(m.isreg()and m.name in rows and m.name not in seen,'exact regular archive census')
   raw=tf.extractfile(m).read();want=rows[m.name]
   need(pin(raw)=={k:want[k]for k in ('bytes','sha256','git_blob_sha1')}and m.mode==want['mode'],'whole archive member')
   seen.append(m.name)
 need(seen==sorted(rows),'all members completely re-read')
 for name,p in paths.items():need(read(p)[1]==rows[name],'all original member identities unchanged')
 _,arc=read(target)
 record=dict(schema='heptatorch.select-scatter60006.sixdtype-finite.archive.v2',members=rows,files=len(rows),
  bytes=sum(r['bytes']for r in rows.values()),archive=arc,whole_archive_member_reread=True,
  original_files_unchanged=True,original_process=result)
 receipt=dump(out/'complete-manifest.json',record)
 print(json.dumps(dict(process=result,archive=arc,manifest=receipt,files=len(rows),bytes=record['bytes']),sort_keys=True),flush=True)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated original driver')
 p=argparse.ArgumentParser();p.add_argument('--build',required=True);p.add_argument('--output-root',required=True);p.add_argument('--replay')
 a=p.parse_args();build=Path(a.build).resolve(strict=True)
 out=Path(a.output_root).absolute();need(out.parent.resolve(strict=True)==out.parent and not out.exists(),'fresh canonical output')
 need(os.statvfs(out.parent).f_bavail*os.statvfs(out.parent).f_frsize>=512<<20,'unchanged512MiB output capacity')
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
 resource.setrlimit(resource.RLIMIT_CPU,(1800,1800));resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
 out.mkdir();(out/'process').mkdir()
 original=HERE/'original-process.py';raw,_=read(original)
 need(pin(raw)['bytes']==9586 and pin(raw)['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','exact original process supervisor')
 m=types.ModuleType('select_scatter60006_original_process');m.__file__=str(original);exec(compile(raw,str(original),'exec'),m.__dict__)
 lock_sha='a7e580f174a44c4bcc6c9e0c54c23e485b1035d135df86da83cc90b47aa8bd0c'
 gate=HERE/'qualification'
 need(pin(read(gate/'source-lock.json')[0])['sha256']==lock_sha,'complete frozen130 accepted and48 separate six-dtype control gate lock')
 common=['--repository',str(PACKAGE/'repository'),'--source-package',str(PACKAGE),'--build-report',str(build/'native/build.json'),'--source-lock-sha256',lock_sha]
 if a.replay is None:
  command=[sys.executable,'-I','-S','-B',str(gate/'qualify.py'),*common,'--binary',str(build/'native/heptatorch'),'--output',str(out/'native')]
 else:
  (out/'native').mkdir()
  command=[sys.executable,'-I','-S','-B',str(gate/'replay.py'),*common,'--execution',str(Path(a.replay).resolve(strict=True)),'--output',str(out/'native/report.json')]
 result=m.execute(command,out/'process',2400,cwd=HERE)
 need(read(original)[0]==raw,'original supervisor unchanged')
 archive(out,result)
 return result['exit_code']if result['exit_code']is not None else 125
if __name__=='__main__':raise SystemExit(main())
