#!/usr/bin/env python3
"""Preserve both failed preparations and the final complete preparation, without reruns."""
import base64,binascii,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def physical(p):
 s=p.stat();return [str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(90);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time();out=R/'preparation-custody-v1';out.mkdir(exist_ok=False)
 paths=[p for p in R.iterdir()if p.is_file()and p.suffix in('.py','.json','.txt')]
 for n in('controls-v1','controls-v2','controls-v3','failures'):paths.extend(p for p in(R/n).rglob('*')if p.is_file())
 assert len(paths)==len(set(paths))and all(not p.is_symlink()for p in paths);rows=[];archive=out/'PREPARATION_HISTORY.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in sorted(paths):
   before=physical(p);b=p.read_bytes();assert physical(p)==before;name=p.relative_to(R).as_posix();mode=int(before[2]);assert stat.S_ISREG(mode)
   rows.append(dict(path=name,original_path=str(p),content=pin(b),physical_decimal_strings=before,CRC32='%08x'%(binascii.crc32(b)&0xffffffff)))
   zi=zipfile.ZipInfo(name);zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=mode<<16;z.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  manifest=enc(dict(schema='heptatorch.d7.complete-preparation-history.v1',records=rows,failed_sessions=[39105,79718],successful_preparation_session=71853,no_new_native_Torch_VM_execution=True));z.writestr('MANIFEST.json',manifest)
 carrier=archive.read_bytes();cursor=0
 with zipfile.ZipFile(archive)as z:
  assert set(z.namelist())=={r['path']for r in rows}|{'MANIFEST.json'}and len(z.namelist())==len(rows)+1
  for zi in sorted(z.infolist(),key=lambda i:i.header_offset):
   assert zi.header_offset==cursor and zi.flag_bits==0;h=struct.unpack_from('<IHHHHHIIIHH',carrier,cursor);assert h[0]==0x04034b50 and h[2]==0 and(h[3],h[6],h[7],h[8])==(zi.compress_type,zi.CRC,zi.compress_size,zi.file_size);begin=cursor+30+h[-2]+h[-1];end=begin+zi.compress_size;c=carrier[begin:end]
   if zi.compress_type==8:
    d=zlib.decompressobj(-15);b=d.decompress(c,zi.file_size+1)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
   else:assert zi.compress_type==0;b=c
   assert len(b)==zi.file_size and binascii.crc32(b)&0xffffffff==zi.CRC and z.read(zi.filename)==b
   if zi.filename=='MANIFEST.json':assert b==manifest
   else:
    row=next(r for r in rows if r['path']==zi.filename);p=Path(row['original_path']);assert pin(b)==row['content']and p.read_bytes()==b and physical(p)==row['physical_decimal_strings']
   cursor=end
  assert cursor==z.start_dir
 parts=[];joined=hashlib.sha256();count=0
 for i,offset in enumerate(range(0,len(carrier),393216)):
  b=carrier[offset:offset+393216];raw=enc(dict(schema='heptatorch.complete-byte-part.v1',index=i,offset=offset,content=pin(b),base64=base64.b64encode(b).decode()));name='parts/part-%04d.json'%i;put(out/name,raw);assert base64.b64decode(json.loads(raw)['base64'],validate=True)==b;joined.update(b);count+=len(b);parts.append(dict(path=name,index=i,offset=offset,content=pin(raw),decoded=pin(b)))
 assert count==len(carrier)and joined.hexdigest()==pin(carrier)['sha256'];index=dict(schema='heptatorch.d7.preparation-history-index.v1',status='PASS_COMPLETE_BYTES_ONLY',archive=pin(carrier),manifest=pin(manifest),ZIP_members=len(rows)+1,expanded_bytes=sum(r['content']['bytes']for r in rows)+len(manifest),parts=parts,original_failed_preparations_preserved=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,wall=90,AS=512<<20))
 assert index['CPU_seconds']<=60 and index['wall_seconds']<=90;put(out/'INDEX.json',enc(index));put(out/'MANIFEST.json',manifest);signal.alarm(0);print(json.dumps(index,sort_keys=True))
if __name__=='__main__':main()
