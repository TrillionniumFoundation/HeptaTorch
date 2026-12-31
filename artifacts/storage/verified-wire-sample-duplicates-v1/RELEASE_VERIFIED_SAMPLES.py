#!/usr/bin/env python3
"""Release only complete historical wire samples already preserved in verified Git."""
import base64,hashlib,json,os,resource,signal,stat,struct,sys,time,zlib
from pathlib import Path
ROOT=Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1')
CUSTODY=ROOT/'wire-custody-recovered-v1'
OUT=Path('/dev/shm/heptatorch-root-wire-sample-release-v1')
EXPECTED={
 'MANIFEST.json':(420019,'6f66c5680f7b8824612f3c2f88a824b2a6025e9422e102f8d56b86a20c7b12b7','81fa57b40ef0b364eea8d2afdcff7a19c08c6f58'),
 'PART000.json':(558807,'669f0976cba725dd69b2fe3a326ed5a2e76bbfabeaa722376768e28459c5c2b3','10bf131c2de10172e7d33c082734806fcae32242'),
 'VERIFY_REPORT.json':(439,'eecc6e930162f1eaa43c7baa3dcafc777ce2687ce7424ea4c0314a7f21183e22','5ca4df73c3b57c53568c158287c4d7ba6c50fb33')}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def ver(s):return {k:getattr(s,'st_'+k)for k in('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')}
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode),'ordinary file')
 with p.open('rb')as f:
  pre=os.fstat(f.fileno());b=f.read();post=os.fstat(f.fileno())
 need(ver(a)==ver(pre)==ver(post)==ver(p.lstat()),'stable exact physical file')
 return b,ver(a)
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,o):
 b=enc(o)
 with(OUT/name).open('xb')as f:f.write(b)
 need((OUT/name).read_bytes()==b,'complete output');return pin(b)
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
signal.signal(signal.SIGALRM,lambda a,b:(_ for _ in()).throw(TimeoutError('45 second cleanup verification bound')));signal.alarm(45)
started=time.monotonic();OUT.mkdir(exist_ok=True);original={}
for name,(length,sha,gsha)in EXPECTED.items():
 raw,version=read(CUSTODY/name);need(pin(raw)==dict(bytes=length,sha256=sha,git_blob_sha=gsha),'fixed whole Git-preserved transport '+name);original[name]=raw
m=json.loads(original['MANIFEST.json']);part=json.loads(original['PART000.json']);packed=base64.b64decode(part['data_base64'],validate=True)
need(part['index']==0 and part['offset']==0 and {k:pin(packed)[k]for k in('bytes','sha256')}==m['packed'],'complete original packed bytes')
d=zlib.decompressobj();body=d.decompress(packed,m['container']['bytes']+1);body+=d.flush()
need(d.eof and not d.unused_data and not d.unconsumed_tail and {k:pin(body)[k]for k in('bytes','sha256')}==m['container'],'single complete original zlib container')
need(body[:8]==b'HTWIRE01'and struct.unpack_from('<Q',body,8)[0]==m['unique_count']==680,'complete exact original container')
at=16;found={}
for i in range(680):
 need(at+40<=len(body),'whole container header');size=struct.unpack_from('<Q',body,at)[0];sha=body[at+8:at+40].hex();at+=40
 raw=body[at:at+size];at+=size;need(len(raw)==size and hashlib.sha256(raw).hexdigest()==sha and sha not in found,'whole unique payload');found[sha]=raw
need(at==len(body),'container EOF')
need(len(m['members'])==m['members_count']==1464,'original logical member count')
rows=[];all_members=[]
prefix='wire-recovered-actual-v1/samples/'
for r in m['members']:
 name=r['name'];need(not name.startswith('/')and '..'not in Path(name).parts,'original relative path');raw=found[r['sha256']]
 need(pin(raw)==dict(bytes=r['bytes'],sha256=r['sha256'],git_blob_sha=r['git_blob_sha1']),'every complete original payload binding')
 if name.startswith(prefix):
  p=ROOT/name;actual,version=read(p);need(actual==raw and version['nlink']==1,'whole unique-link sample duplicate')
  need(p.parent==ROOT/prefix and p.suffix in('.json','.stdout','.stderr'),'only original historical samples')
  rows.append(dict(path=str(p),name=name,**pin(raw),version=version,allocated_bytes=p.stat().st_blocks*512))
 all_members.append(dict(name=name,bytes=r['bytes'],sha256=r['sha256'],git_blob_sha=r['git_blob_sha1']))
need(len(rows)==1344 and {p.name for p in(ROOT/prefix).iterdir()}=={Path(r['path']).name for r in rows},'exact original sample directory population')
before=os.statvfs(ROOT);report=dict(schema='heptatorch.root.complete-Git-wire-duplicate-release-preflight.v1',whole_Git_archive_inputs=[dict(name=n,**pin(b))for n,b in original.items()],compressed=m['packed'],container=m['container'],whole_original_members_checked=len(all_members),complete_original_payload_bytes=sum(r['bytes']for r in all_members),only_sample_duplicates=rows,sample_paths=len(rows),sample_bytes=sum(r['bytes']for r in rows),sample_allocated_bytes=sum(r['allocated_bytes']for r in rows),unchanged_retained_paths=['wire-custody-recovered-v1','wire-recovered-actual-v1/images','wire-recovered-actual-v1/inputs','wire-recovered-actual-v1/INPUTS.json','wire-recovered-actual-v1/COMPLETE_SAMPLES.json','wire-recovered-actual-v1/REPORT.json','restored'],free_bytes_before=before.f_bavail*before.f_frsize,elapsed_seconds=time.monotonic()-started,native_or_model_executed=False)
if len(sys.argv)==1:
 p=put('PREFLIGHT.json',report);print(json.dumps(dict(status='PASS_FULL1464_PAYLOADS_AND1344_EXACT_DUPLICATES',preflight=p,paths=len(rows),bytes=report['sample_bytes'],allocated_bytes=report['sample_allocated_bytes'],free_bytes=report['free_bytes_before'],elapsed_seconds=report['elapsed_seconds'])))
elif len(sys.argv)==3 and sys.argv[1]=='--release':
 baseline_raw=(OUT/'PREFLIGHT.json').read_bytes();need(pin(baseline_raw)['git_blob_sha']==sys.argv[2],'root full-Git-preserved preflight');baseline=json.loads(baseline_raw)
 need(rows==baseline['only_sample_duplicates'],'all complete original sample identities unchanged since Git preservation')
 for r in rows:
  p=Path(r['path']);raw,version=read(p);need(version==r['version']and pin(raw)=={k:r[k]for k in('bytes','sha256','git_blob_sha')},'immediate same whole duplicate')
  p.unlink();need(not p.exists(),'sample duplicate released')
 need(not list((ROOT/prefix).iterdir()),'only proven sample directory empty')
 for n,b in original.items():need(read(CUSTODY/n)[0]==b,'all complete original compressed Git-backed sources retained')
 after=os.statvfs(ROOT);result=dict(schema='heptatorch.root.complete-Git-wire-duplicate-release-result.v1',original_preflight=pin(baseline_raw),only_original_sample_duplicates_removed=len(rows),logical_bytes_removed=sum(r['bytes']for r in rows),allocated_bytes_removed=sum(r['allocated_bytes']for r in rows),all_complete_original_Git_archive_inputs_retained=True,retained_images_sources_inputs_and_reports=True,free_bytes_after=after.f_bavail*after.f_frsize,elapsed_seconds=time.monotonic()-started,native_or_model_executed=False)
 p=put('RESULT.json',result);print(json.dumps(dict(status='RELEASED_ONLY_VERIFIED_HISTORICAL_SAMPLE_DUPLICATES',result=p,**result)))
else:raise ValueError('unsupported arguments')
