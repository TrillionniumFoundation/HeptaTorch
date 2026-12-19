#!/usr/bin/env python3
"""Archive every completed fixed scan480 original; no Torch or native producer."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,stat,tarfile
SOURCE=Path('/tmp/HeptaTorch-floating-scan-ad480-fixed-reference-H-v1')
OUTPUT=Path('/tmp/HeptaTorch-floating-scan-ad480-reference-originals-H-v1')
OUTER=(29229,'bc2b302364dae948d73619ccd94ed53098c386937139aa4b59d95df2c38d8db6')
DATA=(10241724,'a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2')
CUSTODY=(13179663,'e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea')
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,'ordinary original');b=p.read_bytes()
 need(identity(s)==identity(p.lstat()) and len(b)==s.st_size,'stable whole original');return b,identity(s)
def pair(b):return(len(b),hashlib.sha256(b).hexdigest())
def main():
 os.umask(0o022);need(not OUTPUT.exists(),'fresh archive root')
 paths=sorted(SOURCE.rglob('*'));need(not any(p.is_symlink()for p in paths),'no symlink');paths=[p for p in paths if p.is_file()]
 expected={'actual-provenance/scan-ad-report.json','actual-provenance/report.json','complete-private-before.json','complete-private-after.json','complete-source-gate.json','process/request-intent.json','process/runner.json','process/runner.stdout','process/runner.stderr','report.json'}
 need({p.relative_to(SOURCE).as_posix()for p in paths}==expected,'all ten exact original files')
 rows=[];blobs={};raws={}
 for p in paths:
  b,i=read(p);q=pin(b);name=p.relative_to(SOURCE).as_posix();rows.append(dict(path=name,**q,mode=stat.S_IMODE(i[2]),identity=i));blobs.setdefault(q['sha256'],b);raws[name]=b
 need(pair(raws['report.json'])==OUTER and pair(raws['actual-provenance/scan-ad-report.json'])==DATA,'whole actual data and outer identity')
 need(pair(raws['complete-private-before.json'])==CUSTODY and raws['complete-private-before.json']==raws['complete-private-after.json'],'complete original before/after custody')
 q=json.loads(raws['report.json']);d=json.loads(raws['actual-provenance/scan-ad-report.json']);p=json.loads(raws['actual-provenance/report.json'])
 need(q['status']=='PASS_FIXED_TORCH_SCAN_AD_PUBLIC480_AND_FULL_CUSTODY' and (q['cases'],q['snapshots'],q['successful_backward'],q['saved_error_count'])==(480,5976,928,16),'all actual observations')
 need(q['entire_before_after_custody_equal'] and q['lock_released_before_native_join'] and q['all_inputs_unchanged'],'original complete run gates')
 need(d['actual_process']==p['actual_process'] and d['original_eleven_report']==pin(raws['actual-provenance/report.json']) and d['source_manifest']==q['source_manifest'],'same actual proven process')
 need(p['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES' and d['audit']==d['original_audit']=={'process_attempts':0},'unchanged actual original eleven and process audit')
 need(len(d['rows'])==480 and sum(r['snapshot_count']for r in d['rows'])==5976 and sum(r['successful_backward']for r in d['rows'])==928 and sum(r['saved_error_count']for r in d['rows'])==16,'all row census')
 need(all(r['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION' and r['error'] is None and not r['warnings']for r in d['rows']),'every actual reference row')
 manifest=dict(schema='heptatorch.fixed-scan480.complete-originals.v1',source=str(SOURCE),original_job='1a2900fd892-774e-9b57',original_request_digest='4c49180987b5741647ea07eb893adffac53777c7a5e3ffb804be921431034a27',files=rows,blobs={h:pin(b)for h,b in sorted(blobs.items())},original_files=len(rows),unique_blobs=len(blobs),original_bytes=sum(r['bytes']for r in rows),cases=480,snapshots=5976,successful_backward=928,Saved_errors=16,outer=pin(raws['report.json']),mathematics=pin(raws['actual-provenance/scan-ad-report.json']))
 mr=enc(manifest);buf=io.BytesIO()
 with tarfile.open(fileobj=buf,mode='w',format=tarfile.PAX_FORMAT)as tar:
  for name,b in [('manifest.json',mr)]+[('blobs/'+h,b)for h,b in sorted(blobs.items())]:
   t=tarfile.TarInfo(name);t.size=len(b);t.mode=0o644;t.mtime=0;t.uid=t.gid=0;t.uname=t.gname='';tar.addfile(t,io.BytesIO(b))
 tr=buf.getvalue();gz=gzip.compress(tr,compresslevel=9,mtime=0);need(gzip.decompress(gz)==tr,'whole gzip CRC and raw bytes')
 with tarfile.open(fileobj=io.BytesIO(tr),mode='r:')as tar:
  need([m.name for m in tar.getmembers()]==['manifest.json']+['blobs/'+h for h in sorted(blobs)],'exact archive members')
  need(tar.extractfile('manifest.json').read()==mr,'whole manifest')
  for h,b in blobs.items():need(tar.extractfile('blobs/'+h).read()==b,'all complete blob bytes')
 for r in rows:
  b,i=read(SOURCE/r['path']);need(pin(b)==dict(bytes=r['bytes'],sha256=r['sha256']) and i==r['identity'],'all original full bytes and identity reread')
 OUTPUT.mkdir();(OUTPUT/'chunks').mkdir()
 def save(p,b):
  with p.open('xb')as f:f.write(b)
  p.chmod(0o644);need(p.read_bytes()==b,'output whole readback')
 save(OUTPUT/'complete-originals.tar.gz',gz);save(OUTPUT/'manifest.json',mr)
 chunks=[]
 for i,off in enumerate(range(0,len(gz),49152)):
  raw=gz[off:off+49152];text=base64.b64encode(raw);name=f'chunks/{i:04d}.base64';save(OUTPUT/name,text)
  chunks.append(dict(path=name,offset=off,decoded=pin(raw),**pin(text),git_blob=hashlib.sha1(b'blob '+str(len(text)).encode()+b'\0'+text).hexdigest()))
 index=dict(schema='heptatorch.complete-binary-transport.v1',archive=pin(gz),tar=pin(tr),manifest=pin(mr),chunks=chunks)
 save(OUTPUT/'transport-index.json',enc(index))
 report=dict(status='PASS_ALL_TEN_SCAN480_ORIGINALS_ARCHIVED',archive=pin(gz),tar=pin(tr),manifest=pin(mr),files=10,unique_blobs=len(blobs),cases=480,snapshots=5976,successful_backward=928,Saved_errors=16,all_original_files_reread=True,all_archive_members_byte_equal=True,old_reference_reexecuted=False,Torch_executed=False,native_executed=False,original35_qualified=False,original_Owner_tables_qualified=False)
 save(OUTPUT/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
