#!/usr/bin/env python3
"""Archive all original reference/native/read-only outcomes without replay."""
import base64,hashlib,json,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.stat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()
 return tuple(getattr(s,k)for k in('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
 out=Path('/tmp/heptatorch-exponential-lr-complete-custody-v1');assert not out.exists();files=sorted(p for p in R.rglob('*')if p.is_file()and'__pycache__'not in p.parts);out.mkdir();rows=[]
 archive=out/'ORIGINAL_COMPLETE.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for p in files:
   before=physical(p);b=p.read_bytes();assert physical(p)==before;n=p.relative_to(R).as_posix();x=zipfile.ZipInfo(n,(2026,12,16,0,0,0));x.external_attr=(before[2]&0xffff)<<16;x.compress_type=zipfile.ZIP_DEFLATED;z.writestr(x,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
   rows.append(dict(path=n,content=pin(b),physical_decimal=[str(v)for v in before]))
 raw=archive.read_bytes()
 with zipfile.ZipFile(archive)as z:
  assert len(z.infolist())==len(rows)==len(set(z.namelist()))
  for row,x in zip(rows,z.infolist()):
   assert row['path']==x.filename;b=z.read(x);assert pin(b)==row['content'];p=R/x.filename;assert p.read_bytes()==b and[str(v)for v in physical(p)]==row['physical_decimal']
   off=x.header_offset;assert raw[off:off+4]==b'PK\x03\x04';nl,el=struct.unpack_from('<HH',raw,off+26);at=off+30+nl+el;d=zlib.decompressobj(-15);body=d.decompress(raw[at:at+x.compress_size])+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and body==b and zlib.crc32(body)&0xffffffff==x.CRC
 parts=[]
 for i,at in enumerate(range(0,len(raw),131072)):
  b=raw[at:at+131072];name='parts/part-%04d.json'%i;pb=enc(dict(schema='heptatorch.lossless-base64-transport.v1',index=i,offset=at,decoded=pin(b),base64=base64.b64encode(b).decode()));put(out/name,pb);parts.append(dict(path=name,content=pin(pb),decoded=pin(b),index=i,offset=at))
 assert b''.join(base64.b64decode(json.loads((out/p['path']).read_bytes())['base64'],validate=True)for p in parts)==raw
 report=dict(schema='heptatorch.exponential-lr.twelve-complete-original-custody.v1',status='PASS_ALL_ORIGINAL_FILES_AND_COMPLETE_TRANSPORT',archive=pin(raw),members=rows,parts=parts,complete_members=len(rows),complete_bytes=sum(r['content']['bytes']for r in rows),original_reference65961_status='PASS_12_105',original_native70492_status='FAIL_10_PASS_2_FAIL_91_STAGES',original_native70492_not_replayed=True,new_native4824_status='PASS_12_105',new_native_VM_Torch_executed=False,all_ZIP_CRC_SHA_DEFLATE_EOF_and_original_bytes_equal=True,all_original_physical_observations_unchanged=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,wall=90,AS=536870912))
 assert report['CPU_seconds']<=60 and report['wall_seconds']<=90
 put(out/'INDEX.json',enc(report));print(json.dumps(dict(status=report['status'],archive=report['archive'],members=len(rows),parts=len(parts),complete_bytes=report['complete_bytes'],CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'])),flush=True)
if __name__=='__main__':main()
