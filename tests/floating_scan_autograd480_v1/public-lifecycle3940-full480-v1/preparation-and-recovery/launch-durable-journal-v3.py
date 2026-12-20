"""Run unchanged480/25 phases with durable storage reserved before producers start."""
from pathlib import Path
import gzip,hashlib,json,os,stat,struct,subprocess,sys,time,traceback
HERE=Path(__file__).resolve().parent
ROOT=Path('/run/heptatorch-public61ee-full480-v3')
JOURNAL=HERE/'actual-v3-complete-custody.hcj'
CAPACITY=64*1024*1024
PY='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1
 b=p.read_bytes();assert ident(s)==ident(p.lstat());return b,s
class Journal:
 def __init__(self):
  self.fd=os.open(JOURNAL,os.O_RDWR|os.O_CREAT|os.O_EXCL,0o600)
  os.posix_fallocate(self.fd,0,CAPACITY);self.offset=16;self.files={};self.records=[]
  os.write(self.fd,b'HTCUST01'+struct.pack('<Q',CAPACITY));os.fsync(self.fd)
  d=os.open(HERE,os.O_RDONLY|os.O_DIRECTORY)
  try:os.fsync(d)
  finally:os.close(d)
 def record(self,kind,meta,payload):
  mb=enc(meta);stored=gzip.compress(payload,compresslevel=1,mtime=0);head=kind+struct.pack('<QQ',len(mb),len(stored));digest=hashlib.sha256(head+mb+stored).digest();data=head+mb+stored+digest+b'HCEND001'
  assert self.offset+len(data)<=CAPACITY-1048576,'durable journal capacity exceeded before writing'
  start=self.offset;os.lseek(self.fd,start,os.SEEK_SET);view=memoryview(data)
  while view:
   n=os.write(self.fd,view);assert n>0;view=view[n:]
  self.offset+=len(data);self.records.append(dict(kind=kind.decode(),offset=start,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()));return start
 def add(self,p,name=None):
  relative=name or p.relative_to(ROOT).as_posix();b,s=whole(p);row=dict(path=relative,original_path=str(p),mode=stat.S_IMODE(s.st_mode),physical=ident(s),raw=pin(b),encoding='gzip')
  if relative in self.files:
   assert self.files[relative]==row,'previously captured immutable file changed';return
  self.record(b'DATA',row,b);self.files[relative]=row
 def sync(self):os.fsync(self.fd)
 def note(self,value):self.record(b'NOTE',value,b'');self.sync()
 def close(self,report):
  report=dict(report,files=len(self.files),file_paths=sorted(self.files),record_count_before_terminal=len(self.records),used_bytes_before_terminal=self.offset)
  self.record(b'DONE',report,b'');self.sync();os.ftruncate(self.fd,self.offset);os.fsync(self.fd);os.close(self.fd)
  report.update(journal=pin(JOURNAL.read_bytes()),reserved_capacity=CAPACITY);return report
def main():
 os.umask(0o022);journal=Journal();O=ROOT/'collection-v3';O.mkdir(exist_ok=False);argv=[PY,'-I','-S','-B',str(ROOT/'run-phases-v1.py')]
 journal.note(dict(schema='public61ee.complete-durable-journal.v1',root=str(ROOT),argv=argv,phase_timeouts_seconds=[1200,1200],additional_outer_timeout_seconds=None,reserved_capacity=CAPACITY,scope='CURRENT_PUBLIC61EE_EXPLICIT_SUCCESSOR'))
 for p in sorted(HERE.iterdir()):
  if p.is_file()and p.suffix in('.py','.json'):journal.add(p,'external-source/'+p.name)
 for folder in('controller','observer','pure'):
  for p in sorted((ROOT/folder).rglob('*')):
   if p.is_file():journal.add(p)
 for name in('preparation.json','prepare.py','run-phases-v1.py','basis-run-phases-v1.py','phase-runner-inverse.json'):journal.add(ROOT/name)
 journal.sync();done=set();last=0;started=time.monotonic();captured_inputs=False;failure=None
 def scan():
  nonlocal captured_inputs
  report=ROOT/'native-actual-v1/current-physical-admission.json'
  if report.is_file()and not captured_inputs:
   try:admission=json.loads(report.read_bytes())
   except ValueError:return
   assert admission['status']=='PASS_CURRENT_SUCCESSOR_COMPLETE_PHYSICAL_ADMISSION'
   for p in sorted((ROOT/'native-actual-v1/input-custody').rglob('*')):
    if p.is_file():journal.add(p)
   journal.add(report)
   for p in sorted((ROOT/'native-actual-v1/original').rglob('*')):
    if p.is_file():journal.add(p)
   journal.note(dict(stage='COMPLETE_INPUT_CUSTODY_DURABLE',input_custody=admission['input_custody']));captured_inputs=True
  if not captured_inputs:return
  for index in range(480):
   if index in done:continue
   directory=ROOT/'native-actual-v1/native'/('case-%03d'%index);names=('result.json','transport.json','frames.json','requests.frames.bin','responses.frames.bin','stderr.bin','stdout-after-eof.bin')
   if not all((directory/n).is_file()for n in names):continue
   try:
    for name in('result.json','transport.json','frames.json'):json.loads((directory/name).read_bytes())
   except (OSError,ValueError):continue
   for name in names:journal.add(directory/name)
   journal.note(dict(stage='COMPLETE_ORIGINAL_CASE_DURABLE',index=index,files=[(directory/n).relative_to(ROOT).as_posix()for n in names]));done.add(index)
 with(O/'stdout').open('xb')as out,(O/'stderr').open('xb')as err:
  process=subprocess.Popen(argv,cwd=ROOT,stdout=out,stderr=err,start_new_session=True);journal.note(dict(stage='STARTED',pid=process.pid,argv=argv))
  try:
   while process.poll()is None:
    scan()
    if len(done)//32>last:last=len(done)//32;print(json.dumps(dict(durable_cases=len(done),total=480,journal_used_bytes=journal.offset),sort_keys=True),flush=True)
    time.sleep(0.5)
   code=process.wait();scan()
  except BaseException:
   failure=traceback.format_exc();process.wait();code=1
  out.flush();err.flush()
 try:
  for p in sorted(ROOT.rglob('*')):
   if p.is_file():journal.add(p)
 except BaseException:failure=(failure or'')+traceback.format_exc();code=1
 counts={}
 for n in('native-actual-v1/report.json','pure-actual-v1/report.json'):
  p=ROOT/n
  if p.exists():
   r=json.loads(p.read_bytes());counts[n]={k:r[k]for k in('status','cases','frames','replayed_cases','replayed_frames')if k in r}
 if code==0:assert len(done)==480 and all(r['status']=='PASS'for r in counts.values())and len(counts)==2
 report=dict(schema='public61ee.complete-durable-collection.v3',exit_code=code,elapsed_seconds=time.monotonic()-started,pid=process.pid,durable_cases=len(done),expected_cases=480,input_custody_durable=captured_inputs,scope='CURRENT_PUBLIC61EE_EXPLICIT_SUCCESSOR',phase_timeout_seconds=1200,additional_outer_timeout_seconds=None,original_case_files_modified=False,results=counts,collection_error=failure,original35_qualified=False)
 final=journal.close(report);print(json.dumps({k:v for k,v in final.items()if k!='file_paths'},sort_keys=True),flush=True);return code
if __name__=='__main__':raise SystemExit(main())
