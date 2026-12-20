"""Use already reserved persistent space; fsync complete inputs and each original case."""
from pathlib import Path
import gzip,hashlib,json,os,stat,struct,subprocess,time,traceback
ROOT=Path(__file__).resolve().parent
JOURNAL=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-public61ee-full480-v1/c84-reshape36-reserved-v1.hcj')
CAPACITY=64*1024*1024
PY='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1;b=p.read_bytes();assert ident(s)==ident(p.lstat());return b,s
class Journal:
 def __init__(self):
  reservation=json.loads((ROOT/'source-inputs/reservation.json').read_bytes())['next_journal_reserved'];assert reservation['path']==str(JOURNAL)and reservation['bytes']==CAPACITY and ident(JOURNAL.lstat())==reservation['physical']
  self.fd=os.open(JOURNAL,os.O_RDWR|os.O_NOFOLLOW);assert os.read(self.fd,16)==b'HTCUST01'+struct.pack('<Q',CAPACITY)
  while True:
   b=os.read(self.fd,1024*1024)
   if not b:break
   assert not any(b),'reserved journal already contains data; do not replay an unknown attempt'
  self.offset=16;self.files={};self.records=[]
 def record(self,kind,meta,payload):
  m=enc(meta);stored=gzip.compress(payload,compresslevel=1,mtime=0);header=kind+struct.pack('<QQ',len(m),len(stored));body=header+m+stored;data=body+hashlib.sha256(body).digest()+b'HCEND001';limit=CAPACITY if kind==b'DONE'else CAPACITY-1048576;assert self.offset+len(data)<=limit,'reserved journal capacity exceeded'
  start=self.offset;os.lseek(self.fd,start,os.SEEK_SET);view=memoryview(data)
  while view:n=os.write(self.fd,view);assert n>0;view=view[n:]
  self.offset+=len(data);self.records.append(dict(kind=kind.decode(),offset=start,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
 def add(self,p):
  name=p.relative_to(ROOT).as_posix();raw,s=whole(p);row=dict(path=name,original_path=str(p),mode=stat.S_IMODE(s.st_mode),physical=ident(s),raw=pin(raw),encoding='gzip')
  if name in self.files:assert self.files[name]==row,'previously captured immutable input changed';return
  self.record(b'DATA',row,raw);self.files[name]=row
 def note(self,value):self.record(b'NOTE',value,b'');os.fsync(self.fd)
 def close(self,value):
  value=dict(value,files=len(self.files),file_paths=sorted(self.files),record_count_before_terminal=len(self.records),used_bytes_before_terminal=self.offset);self.record(b'DONE',value,b'');os.fsync(self.fd);os.ftruncate(self.fd,self.offset);os.fsync(self.fd);os.close(self.fd);return dict(value,journal=pin(JOURNAL.read_bytes()),reserved_capacity=CAPACITY)
def main():
 os.umask(0o022);journal=Journal();journal.note(dict(schema='f64strided3949.original84-36.durable-journal.v1',root=str(ROOT),scope='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED',original_phase_timeout_seconds=1200,additional_outer_timeout_seconds=None,reserved_capacity=CAPACITY))
 for p in sorted(ROOT.rglob('*')):
  if p.is_file():journal.add(p)
 os.fsync(journal.fd);O=ROOT/'collection-v1';O.mkdir(exist_ok=False);captured=False;done=set();last=0;started=time.monotonic();failure=None
 def scan():
  nonlocal captured
  preparation=ROOT/'preparation.json'
  if preparation.exists()and not captured:
   try:r=json.loads(preparation.read_bytes())
   except ValueError:return
   assert r['status']=='PASS_C_SINGLE_COLD_WITNESS_AND_FROZEN_SOURCE_ONLY'
   for directory in('package','fixed-reference','input-custody'):
    for p in sorted((ROOT/directory).rglob('*')):
     if p.is_file():journal.add(p)
   for name in('preparation.json','preflight-source-check.json','preflight-current-witness.json'):journal.add(ROOT/name)
   marker=dict(status='COMPLETE_INPUT_CUSTODY_DURABLE',preparation=pin(preparation.read_bytes()),input_custody=r['input_custody']);journal.note(marker)
   with(ROOT/'custody-ready.json').open('xb')as f:f.write(enc(marker));f.flush();os.fsync(f.fileno())
   journal.add(ROOT/'custody-ready.json');os.fsync(journal.fd);captured=True
  if not captured:return
  for short,count in(('84',84),('36',36)):
   for index in range(count):
    key=(short,index)
    if key in done:continue
    folder=ROOT/('native'+short+'-v1/observation')/('case-%03d'%index);names=('result.json','transport.json','frames.json','requests.frames.bin','responses.frames.bin','stderr.bin','stdout-after-eof.bin')
    if not all((folder/n).is_file()for n in names):continue
    try:
     for name in('result.json','transport.json','frames.json'):json.loads((folder/name).read_bytes())
    except(OSError,ValueError):continue
    for name in names:journal.add(folder/name)
    journal.note(dict(stage='COMPLETE_ORIGINAL_CASE_DURABLE',population=short,index=index,files=[(folder/n).relative_to(ROOT).as_posix()for n in names]));done.add(key)
 argv=[PY,'-I','-S','-B',str(ROOT/'phase-runner.py')]
 with(O/'stdout').open('xb')as out,(O/'stderr').open('xb')as err:
  process=subprocess.Popen(argv,cwd=ROOT,stdout=out,stderr=err,start_new_session=True);journal.note(dict(stage='STARTED',pid=process.pid,argv=argv))
  try:
   while process.poll()is None:
    scan()
    if len(done)//16>last:last=len(done)//16;print(json.dumps(dict(durable_cases=len(done),expected_cases=120,journal_used_bytes=journal.offset),sort_keys=True),flush=True)
    time.sleep(0.25)
   code=process.wait();scan()
  except BaseException:failure=traceback.format_exc();process.wait();code=1
  out.flush();err.flush()
 try:
  for p in sorted(ROOT.rglob('*')):
   if p.is_file():journal.add(p)
 except BaseException:failure=(failure or'')+traceback.format_exc();code=1
 results={}
 for short in('84','36'):
  p=ROOT/('compare'+short+'-v1/report.json')
  if p.exists():
   r=json.loads(p.read_bytes());results[short]={k:r[k]for k in('status','cases','passed','failed','differences','frames','snapshots','fields','negative_controls')}
 if code==0:assert len(done)==120 and len(results)==2 and all(r['status']=='PASS_SINGLE_COLD_ORIGINAL_NUMERICAL_FUNCTIONS'and r['failed']==0 and r['differences']==0 for r in results.values())
 report=dict(schema='f64strided3949.original84-36.complete-durable-collection.v1',exit_code=code,elapsed_seconds=time.monotonic()-started,pid=process.pid,durable_cases=len(done),expected_cases=120,input_custody_durable=captured,scope='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED',original_phase_timeout_seconds=1200,additional_outer_timeout_seconds=None,original_case_files_modified=False,results=results,collection_error=failure,paired_qualification_granted=False,public_entry_qualification_granted=False,old_physical_qualification_transferred=False,original35_qualified=False)
 final=journal.close(report);print(json.dumps({k:v for k,v in final.items()if k!='file_paths'},sort_keys=True),flush=True);return code
if __name__=='__main__':raise SystemExit(main())
