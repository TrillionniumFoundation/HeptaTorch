#!/usr/bin/env python3
"""Lossless core custody: actual v6 source, fresh65 records, full MACHINE proof and native signed6."""
import base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
W=Path(__file__).resolve().parent;O=W/'v6-core-capsule-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def same(b,w):assert all(pin(b)[k]==w[k]for k in ('bytes','sha256'))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
 start=time.monotonic();assert not O.exists();O.mkdir();files={}
 def add(p):assert p.is_file()and not p.is_symlink();files[p.relative_to(W).as_posix()]=p
 for p in (W/'actual-source-v6').rglob('*'):
  if p.is_file()and('package'not in p.relative_to(W/'actual-source-v6').parts or p.name=='PROFILE.json'):add(p)
 for p in (W/'actual-native-signed6-v1').rglob('*'):
  if p.is_file():add(p)
 for p in (W/'compact-native-v3/machine-v1').rglob('*'):
  if p.is_file():add(p)
 N=W/'compact-native-v3/native6ced6faa-typed-steplr-disp8-local-v1'
 for n in ['REPORT.json','cold/build.json','cold/compiler.stderr','cold/link.stderr']:
  if(N/n).is_file():add(N/n)
 for n in ['compact-native-v3/PREPARATION_REPORT.json','compact-native-v3/COMPLETE_COMPILER_AND_CONTROL_RELATION.json','compact-native-v3/prepared/ENTRY.py','compact-native-v3/prepared/package/PROFILE.json']:
  add(W/n)
 for root in [W/'client-scheduler-v3',W/'native-signed6-controls-v1',W/'native-signed6-binding-v1']:
  for p in root.rglob('*'):
   if p.is_file() and '__pycache__' not in p.parts:add(p)
 for base,field in [(W/'actual-source-v6/result','relation'),(W/'compact-native-v3/machine-v1/controls/result','complete_machine_proof')]:
  r=json.loads((base/'REPORT.json').read_bytes());q=r[field];p=base/('COMPLETE_SOURCE_RELATION.json.zlib'if field=='relation'else'COMPLETE64_MACHINE_STACK_PROOF.json.zlib');b=p.read_bytes();same(b,q['encoded'if field=='relation'else'compressed']);d=zlib.decompressobj();v=d.decompress(b)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail;same(v,q['decoded']);json.loads(v)
 census=[];archive=O/'ORIGINAL_CORE.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for n,p in sorted(files.items()):
   s=p.stat();b=p.read_bytes();a=p.stat();assert stat.S_ISREG(s.st_mode)and(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)
   x=zipfile.ZipInfo(n,(2026,12,16,0,0,0));x.compress_type=zipfile.ZIP_DEFLATED;x.external_attr=(s.st_mode&0xffff)<<16;z.writestr(x,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
   census.append(dict(path=n,content=pin(b),physical_decimal=[str(v)for v in(s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]))
 raw=archive.read_bytes()
 with zipfile.ZipFile(archive)as z:
  assert len(z.infolist())==len(census)==len(set(z.namelist()))
  for r,x in zip(census,z.infolist()):
   assert x.filename==r['path'];b=z.read(x);assert pin(b)==r['content']and files[x.filename].read_bytes()==b
   off=x.header_offset;assert raw[off:off+4]==b'PK\x03\x04';nl,el=struct.unpack_from('<HH',raw,off+26);at=off+30+nl+el;d=zlib.decompressobj(-15);v=d.decompress(raw[at:at+x.compress_size])+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and v==b and zlib.crc32(v)&0xffffffff==x.CRC
 parts=[]
 for i,at in enumerate(range(0,len(raw),131072)):
  b=raw[at:at+131072];name='parts/part-%04d.json'%i;body=enc(dict(schema='heptatorch.lossless-base64-transport.v1',index=i,offset=at,decoded=pin(b),base64=base64.b64encode(b).decode()));put(O/name,body);parts.append(dict(path=name,content=pin(body),decoded=pin(b),offset=at,index=i))
 assert b''.join(base64.b64decode(json.loads((O/r['path']).read_bytes())['base64'],validate=True)for r in parts)==raw
 index=dict(schema='heptatorch.steplr.v6-source-native-machine-client-native6.core-custody.v1',archive=pin(raw),members=census,parts=parts,complete_members=len(census),complete_bytes=sum(r['content']['bytes']for r in census),all_ZIP_CRC_SHA_DEFLATE_EOF_and_original_bytes_equal=True,full_source_relation_and_full_machine_proof_included=True,complete_native_objects_and_image_included=False,native_image_and_objects_still_bound_by_original_build_and_machine_reports=True,new_native_VM_Torch_execution=False,observed_elapsed_seconds=time.monotonic()-start)
 put(O/'INDEX.json',enc(index));print(json.dumps(dict(status='PASS_COMPLETE_CORE_EVIDENCE_CUSTODY',index=pin(enc(index)),archive=pin(raw),members=len(census),parts=len(parts))),flush=True)
if __name__=='__main__':main()
