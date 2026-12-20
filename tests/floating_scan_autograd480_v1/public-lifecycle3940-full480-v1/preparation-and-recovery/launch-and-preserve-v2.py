"""Run unchanged per-phase1200 producer/pure scripts with durable per-case custody."""
from pathlib import Path
import hashlib,json,os,stat,subprocess,sys,time
HERE=Path(__file__).resolve().parent;ROOT=HERE/'actual-v2'
PY='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def synced(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1
 b=p.read_bytes();fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:assert ident(os.fstat(fd))==ident(s);os.fsync(fd)
 finally:os.close(fd)
 assert ident(p.lstat())==ident(s);return dict(path=str(p),mode=stat.S_IMODE(s.st_mode),physical=ident(s),**pin(b))
def main():
 os.umask(0o022);O=ROOT/'collection-v1';O.mkdir(exist_ok=False);D=ROOT/'durable-cases';D.mkdir();argv=[PY,'-I','-S','-B',str(ROOT/'run-phases-v1.py')];save(O/'request.json',enc(dict(argv=argv,cwd=str(ROOT),phase_timeouts_seconds=[1200,1200],additional_outer_timeout_seconds=None,observer_and_pure_source_unchanged=True)))
 done=set();started=time.monotonic();last=0
 def scan():
  for index in range(480):
   if index in done:continue
   root=ROOT/'native-actual-v1/native'/('case-%03d'%index)
   names=('result.json','transport.json','frames.json','requests.frames.bin','responses.frames.bin','stderr.bin','stdout-after-eof.bin')
   if not all((root/n).is_file()for n in names):continue
   try:json.loads((root/'result.json').read_bytes());json.loads((root/'transport.json').read_bytes());json.loads((root/'frames.json').read_bytes())
   except (ValueError,OSError):continue
   rows=[synced(root/n)for n in names];save(D/('case-%03d.json'%index),enc(dict(index=index,status='WHOLE_ORIGINAL_CASE_FILES_FSYNCED',files=rows)));done.add(index)
 with(O/'stdout').open('xb')as out,(O/'stderr').open('xb')as err:
  process=subprocess.Popen(argv,cwd=ROOT,stdout=out,stderr=err,start_new_session=True)
  save(O/'started.json',enc(dict(pid=process.pid,argv=argv,cwd=str(ROOT))))
  while process.poll()is None:
   scan()
   if len(done)//32>last:last=len(done)//32;print(json.dumps(dict(durable_cases=len(done),total=480),sort_keys=True),flush=True)
   time.sleep(0.5)
  code=process.wait();scan();out.flush();err.flush();os.fsync(out.fileno());os.fsync(err.fileno())
 for p in sorted(ROOT.rglob('*')):
  if p.is_file():synced(p)
 receipt=dict(schema='public61ee.full480-durable-collection.v1',exit_code=code,elapsed_seconds=time.monotonic()-started,pid=process.pid,durable_cases=len(done),expected_cases=480,all_outputs_on_persistent_filesystem=True,original_case_files_modified=False,phase_timeout_seconds=1200,additional_outer_timeout_seconds=None,stdout=pin((O/'stdout').read_bytes()),stderr=pin((O/'stderr').read_bytes()),scope='CURRENT_PUBLIC61EE_EXPLICIT_SUCCESSOR',native_or_pure_results_not_inferred=True)
 save(O/'terminal.json',enc(receipt));print(json.dumps(receipt,sort_keys=True),flush=True);return code
if __name__=='__main__':raise SystemExit(main())
