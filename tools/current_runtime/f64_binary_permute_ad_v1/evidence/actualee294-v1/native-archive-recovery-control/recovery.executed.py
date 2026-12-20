"""Run one actual stage and persist every output before reporting completion."""
from pathlib import Path
import argparse,gzip,hashlib,importlib.util,io,json,os,stat,sys,tarfile

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb')as f:
  f.write(b);f.flush();os.fsync(f.fileno())
def identity(p):
 s=p.stat();return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode))
def main():
 from types import SimpleNamespace
 B=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1/scan-view-integration-v1/f64-binary-permute-v1')
 a=SimpleNamespace(control=B/'native-control-v1',archive=B/'native-archive-recovered-v1',artifact=[Path('/run/heptatorch-lifecycle-recovery-v1/native-f64-binary-permute-v1'),B/'native-archive-v1',B/'archive-recovery-control-v1'])
 a.archive.mkdir(exist_ok=False);a.artifact[-1].mkdir(exist_ok=False)
 terminal=json.loads((a.control/'terminal.json').read_text());receipt=terminal['receipt']
 assert receipt['exit_code']==0 and terminal['all_inputs_unchanged'] is True
 assert receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
 assert not receipt.get('timed_out') and not receipt.get('forced_cleanup') and not receipt.get('running_descendants_after_cleanup')
 for name,expected in terminal['input_files_after'].items():assert pin(Path(name).read_bytes())==expected,name
 healthy=True
 write(a.artifact[-1]/'recovery.executed.py',Path(__file__).read_bytes())
 write(a.artifact[-1]/'request.json',dict(schema='heptatorch.archive-recovery.v1',original_process_succeeded=True,original_archive_complete=False,original_archive_failure='ENOSPC observed by root at outer tool boundary',native_replayed=False,original_control=str(a.control),original_partial_archive=str(a.artifact[1]),artifact=str(a.artifact[0])))
 roots=[('control',a.control)]+[('artifact-'+str(i),p)for i,p in enumerate(a.artifact)]
 population={}
 for prefix,root in roots:
  assert root.is_dir()and not root.is_symlink()
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink()
   if p.is_file():
    assert stat.S_ISREG(p.stat().st_mode)
    population[prefix+'/'+p.relative_to(root).as_posix()]=(p,identity(p))
 archive=a.archive/'complete-originals.tar.gz';rows=[]
 with archive.open('xb')as output:
  with gzip.GzipFile(fileobj=output,mode='wb',mtime=0,compresslevel=6)as z:
   with tarfile.open(fileobj=z,mode='w|',format=tarfile.PAX_FORMAT)as tar:
    for name,(p,physical)in population.items():
     assert identity(p)==physical
     b=p.read_bytes();assert identity(p)==physical
     info=tarfile.TarInfo(name);info.size=len(b);info.mode=physical[-1]
     tar.addfile(info,io.BytesIO(b));rows.append(dict(path=name,source=str(p),mode=physical[-1],physical=physical,**pin(b)))
  output.flush();os.fsync(output.fileno())
 expected={r['path']:r for r in rows};seen=set()
 with tarfile.open(archive,'r:gz')as tar:
  for m in tar:
   assert m.isfile()and m.name in expected and m.name not in seen
   row=expected[m.name];b=tar.extractfile(m).read()
   assert pin(b)=={k:row[k]for k in('bytes','sha256')}and m.mode==row['mode']
   seen.add(m.name)
 with gzip.open(archive,'rb')as z:
  while z.read(1024*1024):pass
 assert seen==set(expected)
 for row in rows:
  p=Path(row['source'])
  assert identity(p)==tuple(row['physical'])
  assert pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}
 current={prefix+'/'+p.relative_to(root).as_posix()for prefix,root in roots for p in root.rglob('*')if p.is_file()}
 assert current==set(expected)
 archive_pin=pin(archive.read_bytes())
 write(a.archive/'index.json',dict(schema='heptatorch.complete-stage-originals.v1',archive=archive_pin,members=rows,member_count=len(rows),original_bytes=sum(r['bytes']for r in rows),process_success=healthy,complete_member_readback=True,complete_population_unchanged=True,native_replayed_by_archive=False))
 write(a.archive/'result.json',dict(status='PASS_ARCHIVE_RECOVERY_ORIGINAL_PROCESS_ONLY'if healthy else'FAIL_PROCESS_WITH_COMPLETE_ARCHIVE',exit_code=receipt.get('exit_code'),elapsed_seconds=receipt.get('elapsed_seconds'),stderr_bytes=receipt.get('stderr_bytes'),members=len(rows),archive=archive_pin))
 print((a.archive/'result.json').read_text(),flush=True)
 return 0 if healthy else 1

if __name__=='__main__':raise SystemExit(main())
