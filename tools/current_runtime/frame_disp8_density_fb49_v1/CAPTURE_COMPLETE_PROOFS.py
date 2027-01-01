#!/usr/bin/env python3
"""Capture complete actual density proof bytes and original physical identities."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-density-fb49-v1')
FILES={**{f'actual-v{i}/COMPLETE_ALL64_DENSITY.jsonl.gz':(508,'08375ef803bb366e926edbd4a5b16629c541d0eae15130a2f056349000d2c047') for i in (1,2)},**{f'actual-v{i}/COMPLETE_ALL64_DENSITY.jsonl.gz':(2115017,'b464262085c3e128e9071a47315a05672a118c96c21468aabc5224a628993d9c') for i in (3,4)}}
FIELDS=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 assert p.is_absolute() and not any(q.is_symlink() for q in (p,*p.parents))
 with p.open('rb') as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
 fields=lambda s:[getattr(s,k) for k in FIELDS]
 assert fields(a)==fields(z)==fields(p.lstat()) and len(b)==a.st_size
 if w:assert (len(b),hashlib.sha256(b).hexdigest())==tuple(w)
 return b,{'path':str(p),'nine_fields':fields(a),'mode':stat.S_IMODE(a.st_mode),**pin(b)}
def put(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return pin(b)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 assert resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19
 signal.alarm(90);start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True,exist_ok=False);rows=[];bodies={}
 for name,want in FILES.items():
  b,r=read(ROOT/name,want);r['name']=name;rows.append(r);bodies.setdefault(r['sha256'],b)
 assert len(bodies)==2 and (ROOT/rows[0]['name']).read_bytes()==(ROOT/rows[1]['name']).read_bytes() and (ROOT/rows[2]['name']).read_bytes()==(ROOT/rows[3]['name']).read_bytes()
 entries=[]
 for index,(sha,b) in enumerate(sorted(bodies.items())):
  z=zlib.decompressobj(31);decoded=z.decompress(b,25571677);assert z.eof and not z.unused_data and not z.unconsumed_tail
  complete=sha=='b464262085c3e128e9071a47315a05672a118c96c21468aabc5224a628993d9c'
  if complete:assert len(decoded)==25571676 and hashlib.sha256(decoded).hexdigest()=='06b42128ab2c58dfcac67183d94867113f6ff0b2f9664bea147e2645049e85a0' and decoded.count(b'\n')==4723
  else:assert decoded.count(b'\n')==1
  parts=[]
  for ordinal,offset in enumerate(range(0,len(b),196608)):
   chunk=b[offset:offset+196608];name=f'body-{index:02d}-part-{ordinal:04d}.json';raw=enc({'schema':'heptatorch.density-proof.part.v1','body_sha256':sha,'index':ordinal,'offset':offset,'decoded':pin(chunk),'base64':base64.b64encode(chunk).decode()})
   parts.append({'name':name,'index':ordinal,'offset':offset,'decoded':pin(chunk),'encoded':put(a.output/name,raw)})
  entries.append({'body_index':index,'complete_census_content':complete,'original_bytes':pin(b),'decoded_bytes':pin(decoded),'lines':decoded.count(b'\n'),'parts':parts,'part_count':len(parts)})
 for r in rows:assert read(Path(r['path']),FILES[r['name']])[1]=={k:v for k,v in r.items() if k!='name'}
 obj={'schema':'heptatorch.density-proof.complete-transport.v1','original_files':rows,'unique_bodies':entries,'part_bytes':196608,'logical_files':4,'unique_body_count':2,'complete_primary_actual_session':52365,'earlier_actual_failed_sessions':[53530,44668,71567],'primary_report':{'bytes':288146,'sha256':'cec21c3270c7b1c8ff08b7bb590e55e871f8f112d123c60b2f79363adb900de9'},'full_current_native_delivery':'ec446fa6492b913c0719b3f36087039b3f3d2ec7','original_programs_executed':False,'old_failed_statuses_preserved':True}
 ip=put(a.output/'INDEX.json',enc(obj))
 report={'status':'PASS_COMPLETE_CENSUS_PROOF_TRANSPORT','index':ip,'logical_files':4,'unique_body_count':2,'parts':sum(x['part_count'] for x in entries),'whole_before_after_equal':True,'all_gzip_CRC_and_EOF':True,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start,'limits':{'CPU_seconds':60,'wall_seconds':90,'AS_bytes':536870912,'nice':19},'native_or_compiler_executed':False}
 assert report['CPU_seconds']<=60 and report['wall_seconds']<=90
 rp=put(a.output/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps({'status':report['status'],'report':rp,'index':ip,'parts':report['parts']},sort_keys=True))
if __name__=='__main__':main()
