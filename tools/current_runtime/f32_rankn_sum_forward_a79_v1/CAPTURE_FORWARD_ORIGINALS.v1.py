#!/usr/bin/env python3
"""Capture immutable originals with complete byte-level deduplication."""
import argparse, base64, hashlib, json, os, resource, signal, stat, time, zipfile
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def file_pin(p):
 size=p.stat().st_size;sha=hashlib.sha256();git=hashlib.sha1(b'blob '+str(size).encode()+b'\0');count=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):sha.update(b);git.update(b);count+=len(b)
 need(count==size,'whole file size');return dict(bytes=count,sha256=sha.hexdigest(),git_blob_sha=git.hexdigest())
def equal_files(a,b):
 with a.open('rb')as x,b.open('rb')as y:
  while True:
   u=x.read(1048576);v=y.read(1048576)
   if u!=v:return False
   if not u:return True
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive output');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole exclusive output readback')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--record',type=Path,required=True);a=ap.parse_args()
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 def expire(*unused):raise TimeoutError('original 45 second capture alarm')
 signal.signal(signal.SIGALRM,expire);signal.setitimer(signal.ITIMER_REAL,45)
 root=a.root.resolve();need(root.is_dir()and not root.is_symlink(),'existing original root');a.output.mkdir(parents=True,exist_ok=False);a.record.mkdir(parents=True,exist_ok=False)
 files=[]
 for p in sorted(root.rglob('*')):
  rel=p.relative_to(root)
  if '__pycache__'in rel.parts or rel.parts[0].startswith('custody-'):continue
  need(not p.is_symlink(),'no symlink originals')
  if p.is_file():files.append(p)
 need(files,'complete source and actual originals')
 rows=[];unique={}
 for p in files:
  before=physical(p);content=file_pin(p);need(before==physical(p),'stable original complete read');key=content['sha256'];name='content/'+key
  if key in unique:need(equal_files(p,unique[key]),'whole duplicate equality, not hash assumption')
  else:unique[key]=p
  rows.append(dict(relative=p.relative_to(root).as_posix(),content=content,physical_decimal_strings=before,archive_member=name,mode=stat.S_IMODE(p.stat().st_mode)))
 manifest={'schema':'heptatorch.rankn-forward.complete-originals-census.v1','root':str(root),'files':rows,'file_count':len(rows),'unique_content_count':len(unique),'original_bytes':sum(x['content']['bytes']for x in rows),'excluded_reproducible_directories':['__pycache__','custody-*'],'physical_identity_is_historical_and_not_inherited_on_restore':True}
 raw=enc(manifest);put(a.record/'ORIGINALS_CENSUS.json',raw);archive=a.output/'complete.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
  z.writestr('ORIGINALS_CENSUS.json',raw)
  for key,p in unique.items():
   zi=zipfile.ZipInfo('content/'+key,date_time=(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(0o100600<<16)
   with p.open('rb')as src,z.open(zi,'w')as dst:
    for b in iter(lambda:src.read(1048576),b''):need(dst.write(b)==len(b),'whole archive member write')
  need(z.namelist()==['ORIGINALS_CENSUS.json']+['content/'+k for k in unique],'exact member order')
 verified=0
 with zipfile.ZipFile(archive)as z:
  need(len(z.infolist())==len(unique)+1 and len(set(z.namelist()))==len(unique)+1,'complete unique member set');need(z.read('ORIGINALS_CENSUS.json')==raw,'whole raw census')
  for key,p in unique.items():
   with z.open('content/'+key)as saved,p.open('rb')as original:
    while True:
     x=saved.read(1048576);y=original.read(1048576);need(x==y,'whole archive inverse and CRC readback')
     if not x:break
   verified+=1
 for row in rows:
  p=root/row['relative'];need(physical(p)==row['physical_decimal_strings']and file_pin(p)==row['content'],'all originals complete final re-read')
 chunk_size=131072;parts=[]
 with archive.open('rb')as f:
  index=0;offset=0
  while True:
   b=f.read(chunk_size)
   if not b:break
   item={'schema':'heptatorch.exact-byte-transport.v1','index':index,'offset':offset,'content':pin(b),'base64':base64.b64encode(b).decode()};pr=enc(item);name='part-%03d.json'%index;put(a.output/name,pr);parts.append(dict(name=name,content=pin(pr),decoded=pin(b),offset=offset));index+=1;offset+=len(b)
 archive_pin=file_pin(archive);need(offset==archive_pin['bytes'],'all archive bytes partitioned');parts_pin=hashlib.sha256();readback=0
 for part in parts:
  pr=(a.output/part['name']).read_bytes();need(pin(pr)==part['content'],'whole transport file');item=json.loads(pr);b=base64.b64decode(item['base64'],validate=True);need(pin(b)==part['decoded']and item['offset']==readback,'exact transport inverse');parts_pin.update(b);readback+=len(b)
 need(readback==archive_pin['bytes']and parts_pin.hexdigest()==archive_pin['sha256'],'whole archive transport inverse')
 index={'schema':'heptatorch.rankn-forward.complete-capsule-index.v1','archive':archive_pin,'archive_path':str(archive),'originals_census':pin(raw),'files':len(rows),'unique_contents':len(unique),'members':len(unique)+1,'parts':parts,'complete_archive_CRC_and_original_byte_inverse':True,'no_model_native_or_Torch_execution':True};put(a.record/'INDEX.json',enc(index))
 report={'schema':'heptatorch.rankn-forward.complete-originals-capture-result.v1','status':'PASS_COMPLETE_BYTE_CUSTODY_ONLY','archive':archive_pin,'census':pin(raw),'index':pin(enc(index)),'files':len(rows),'unique_content_files':verified,'original_bytes':manifest['original_bytes'],'parts':len(parts),'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start,'configured_CPU':list(resource.getrlimit(resource.RLIMIT_CPU)),'configured_AS':list(resource.getrlimit(resource.RLIMIT_AS)),'nice':os.nice(0),'limits':dict(CPU_seconds=30,alarm_seconds=45,AS_bytes=268435456),'every_original_before_after_equal':True,'complete_archive_and_all_parts_readback_equal':True,'application_or_source_qualification_upgraded':False}
 need(report['CPU_seconds']<=30 and report['wall_seconds']<=45,'original capture resource gate');put(a.record/'REPORT.json',enc(report));signal.setitimer(signal.ITIMER_REAL,0);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
