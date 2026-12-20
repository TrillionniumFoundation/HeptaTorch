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
 parser=argparse.ArgumentParser(allow_abbrev=False)
 parser.add_argument('--control',required=True,type=Path)
 parser.add_argument('--archive',required=True,type=Path)
 parser.add_argument('--artifact',required=True,type=Path,action='append')
 parser.add_argument('--timeout',required=True,type=int,choices=(1200,1260,4980))
 parser.add_argument('command',nargs=argparse.REMAINDER)
 a=parser.parse_args();argv=a.command[1:]if a.command[:1]==['--']else a.command
 assert argv and Path(argv[0]).is_absolute()
 assert all(p.is_absolute()for p in[a.control,a.archive,*a.artifact])
 a.control.mkdir(parents=True,exist_ok=False);a.archive.mkdir(parents=True,exist_ok=False)
 src=Path(__file__).resolve().parent/'original-supervisor.py';raw=src.read_bytes()
 assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 spec=importlib.util.spec_from_file_location('archived_original_supervisor',src)
 P=importlib.util.module_from_spec(spec);exec(compile(raw,str(src),'exec'),P.__dict__)
 inputs={v:pin(Path(v).read_bytes())for v in argv if Path(v).is_absolute()and Path(v).is_file()}
 write(a.control/'controller.executed.py',Path(__file__).read_bytes())
 write(a.control/'supervisor.executed.py',raw)
 write(a.control/'request.json',dict(argv=argv,cwd=str(a.control),timeout_seconds=a.timeout,input_files=inputs,artifacts=[str(p)for p in a.artifact]))
 receipt=P.execute(argv,a.control,a.timeout,cwd=a.control,mirror_stderr=False)
 after={v:pin(Path(v).read_bytes())for v in inputs}
 healthy=bool(receipt.get('started'))and receipt.get('exit_code')==0 and receipt.get('stdout_EOF')is True and receipt.get('stderr_EOF')is True and not receipt.get('timed_out',False)and not receipt.get('forced_cleanup',False)and not receipt.get('running_descendants_after_cleanup')and after==inputs
 write(a.control/'terminal.json',dict(receipt=receipt,input_files_after=after,all_inputs_unchanged=after==inputs))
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
 write(a.archive/'result.json',dict(status='PASS'if healthy else'FAIL_PROCESS_WITH_COMPLETE_ARCHIVE',exit_code=receipt.get('exit_code'),elapsed_seconds=receipt.get('elapsed_seconds'),stderr_bytes=receipt.get('stderr_bytes'),members=len(rows),archive=archive_pin))
 print((a.archive/'result.json').read_text(),flush=True)
 return 0 if healthy else 1

if __name__=='__main__':raise SystemExit(main())
