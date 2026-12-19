import gzip,hashlib,io,json,os,stat,tarfile,time
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-public-tensor-inspection172-native-H-v2')
OUT=Path('/tmp/HeptaTorch-public-tensor-inspection172-complete-failure-readback-H-v1')
PINNED={'report.json':(30025,'549c2f592ccb15644cd4bd7d7b0eaca2744f9253cd6c3c32135f28657a8d2c48'),'native/report.json':(1766886,'742d982e284d9d98fa918b78cf6a571e955636a7943e1b21e58eca59fe8b5687')}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return {k:getattr(s,k)for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')}
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size<=67108864
 with p.open('rb')as f:b=f.read(s.st_size+1)
 assert len(b)==s.st_size and ident(s)==ident(p.lstat())
 return b,ident(s)
def inventory():
 result={}
 for p in ROOT.rglob('*'):
  assert not p.is_symlink()
  if p.is_file():result[p.relative_to(ROOT).as_posix()]=p
  else:assert p.is_dir()
 return result
OUT.mkdir(parents=True,exist_ok=False)
started=time.monotonic();paths=inventory();assert len(paths)<20000
records={};total=0
for name,p in paths.items():
 raw,physical=read(p);total+=len(raw);assert total<=536870912
 records[name]=dict(**pin(raw),mode=stat.S_IMODE(physical['st_mode']),physical=physical)
 for key,wanted in PINNED.items():
  if name==key:assert (len(raw),pin(raw)['sha256'])==wanted
assert set(PINNED)<=set(records)
native=json.loads(read(ROOT/'native/report.json')[0]);wrapper=json.loads(read(ROOT/'report.json')[0])
scalars={k:v for k,v in native.items()if isinstance(v,(str,int,float,bool))or v is None}
failed=[]
def walk(obj,path):
 if isinstance(obj,dict):
  if obj.get('status')=='FAIL' and any(k in obj for k in ('error','finish_error','index','name','case')):
   failed.append(dict(path=path,record=obj))
  for k,v in obj.items():walk(v,path+'/'+str(k))
 elif isinstance(obj,list):
  for i,v in enumerate(obj):walk(v,path+'/'+str(i))
walk(native,'')
summary=dict(schema='heptatorch.public-inspection172.original-failure-readback.v1',original_output=str(ROOT),
 original_job_id='1a28d467859-774e-7be8',original_request_digest='e45ab38d6bc98488835ccdda6f18e350b3d5c00b8f234fb149cac0fcb11b68dc',
 original_wrapper_status=wrapper.get('status'),native_keys=sorted(native),native_scalars=scalars,
 failed_records=failed,native_report=records['native/report.json'],wrapper_report=records['report.json'],
 native_executed=False,Torch_executed=False,qualification_transferred=False)
summary_raw=dump(summary);(OUT/'diagnosis.json').write_bytes(summary_raw)
manifest=dump(dict(schema='heptatorch.complete-public-output-archive.v1',root=str(ROOT),files=records,
 original_native_report=PINNED['native/report.json'],whole_reports_and_raw_public_streams=True,
 native_executed=False,Torch_executed=False,Owner_capture_executed=False))
tarpath=OUT/'complete-original-failure.tar'
with tarfile.open(tarpath,'w',format=tarfile.PAX_FORMAT)as tar:
 def add(name,raw,mode):
  info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=''
  tar.addfile(info,io.BytesIO(raw))
 add('archive-manifest.json',manifest,0o644)
 for name in sorted(records):
  raw,physical=read(paths[name]);assert pin(raw)=={k:records[name][k]for k in ('bytes','sha256')}and physical==records[name]['physical']
  add('files/'+name,raw,records[name]['mode'])
assert set(inventory())==set(records)
for name,p in paths.items():
 raw,physical=read(p);assert pin(raw)=={k:records[name][k]for k in ('bytes','sha256')}and physical==records[name]['physical']
seen=set()
with tarfile.open(tarpath,'r:')as tar:
 for member in tar:
  assert member.isfile()and member.name not in seen and not member.name.startswith('/')and '..'not in member.name.split('/')
  seen.add(member.name);raw=tar.extractfile(member).read()
  if member.name=='archive-manifest.json':assert raw==manifest
  else:
   wanted=records[member.name.removeprefix('files/')]
   assert pin(raw)=={k:wanted[k]for k in ('bytes','sha256')}and member.mode==wanted['mode']
assert len(seen)==len(records)+1
archive=OUT/'complete-original-failure.tar.gz'
with tarpath.open('rb')as src,archive.open('xb')as dst:
 with gzip.GzipFile(fileobj=dst,filename='',mode='wb',compresslevel=6,mtime=0)as gz:
  while True:
   chunk=src.read(1048576)
   if not chunk:break
   gz.write(chunk)
def filepin(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  while True:
   b=f.read(1048576)
   if not b:break
   n+=len(b);h.update(b)
 return dict(bytes=n,sha256=h.hexdigest())
report=dict(status='PASS_COMPLETE_ORIGINAL_FAILED_RUN_CUSTODY',original_files=len(records),archive_members=len(seen),
 archive=dict(path=str(archive),**filepin(archive)),uncompressed_tar=filepin(tarpath),
 diagnosis=dict(path=str(OUT/'diagnosis.json'),**pin(summary_raw)),native_scalars=scalars,failed_records=len(failed),
 input_inventory_rechecked=True,all_original_bytes_and_modes_verified=True,elapsed_seconds=time.monotonic()-started,
 original_wrapper_status=wrapper.get('status'),original_run_remains_FAILED=True,native_executed=False,Torch_executed=False,
 Owner_capture_executed=False,qualification_transferred=False)
(OUT/'report.json').write_bytes(dump(report));print(json.dumps(report,sort_keys=True),flush=True)
