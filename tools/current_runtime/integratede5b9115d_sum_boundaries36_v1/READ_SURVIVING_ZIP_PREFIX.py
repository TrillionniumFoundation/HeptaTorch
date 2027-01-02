#!/usr/bin/env python3
"""Recover only complete CRC-checked local ZIP members from nine exact saved parts."""
import base64,hashlib,json,os,struct,zlib
from pathlib import Path,PurePosixPath
S=Path('/workspace/library-files/heptatorch-execution-cp175/precision/f32-sum-boundary-v1')
T=Path('/tmp/heptatorch-sum36-surviving-transport-v1')
O=Path('/tmp/heptatorch-sum36-recovered-prefix-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 raw=(S/'OBSERVED_TEMPORARY_RESET.json').read_bytes();history=json.loads(raw);parts=history['surviving_partial_transport'];assert len(parts)==9;data=bytearray();transport=[]
 for i,w in enumerate(parts):
  name='part-%04d.json'%i;p=T/name;b=p.read_bytes();assert pin(b)=={k:w[k]for k in ('bytes','sha256','git_blob_sha')};j=json.loads(b);v=base64.b64decode(j['base64'],validate=True);assert j['offset']==len(data)and pin(v)=={k:j[k]for k in ('bytes','sha256','git_blob_sha')}and len(v)==131072;data.extend(v);transport.append(dict(part=name,whole_original=pin(b),decoded=pin(v),offset=j['offset']))
 assert len(data)==9*131072 and not O.exists();O.mkdir();position=0;rows=[];total=0;incomplete=None;seen=set()
 while position<len(data):
  if len(data)-position<30:incomplete=dict(offset=position,reason='incomplete local header',available=len(data)-position);break
  sig,version,flags,method,mtime,mdate,crc,compressed,plain,nlen,xlen=struct.unpack_from('<I5H3I2H',data,position);assert sig==0x04034b50 and flags in(0,2048)and method in(0,8)and nlen>0 and plain<=8388608
  body=position+30+nlen+xlen
  if body>len(data):incomplete=dict(offset=position,reason='incomplete name or extra',available=len(data)-position);break
  name=bytes(data[position+30:position+30+nlen]).decode('utf-8');rel=PurePosixPath(name);assert not rel.is_absolute()and'..'not in rel.parts and name not in seen;end=body+compressed
  if end>len(data):incomplete=dict(offset=position,member=name,reason='incomplete compressed member; no bytes published for it',compressed_bytes=compressed,available_compressed_bytes=len(data)-body,expected_plain_bytes=plain);break
  c=bytes(data[body:end])
  if method==0:v=c;assert compressed==plain
  else:
   z=zlib.decompressobj(-15);v=z.decompress(c,plain+1);assert len(v)==plain and z.eof and not z.unconsumed_tail and not z.unused_data;assert z.flush()==b''
  assert len(v)==plain and zlib.crc32(v)&0xffffffff==crc;total+=plain;assert total<=67108864;put(O/'complete-members'/name,v);rows.append(dict(member=name,header_offset=position,compressed_offset=body,compressed_bytes=compressed,compressed_sha256=hashlib.sha256(c).hexdigest(),CRC32=crc,**pin(v)));seen.add(name);position=end
 assert incomplete is not None
 report=dict(schema='heptatorch.D5.sum36.exact-surviving-ZIP-prefix-readback.v1',status='PASS_COMPLETE_MEMBERS_ONLY_FROM_EXACT_SURVIVING_PREFIX',history=pin(raw),transport=transport,prefix=pin(bytes(data)),complete_members=len(rows),complete_member_bytes=total,rows=rows,incomplete_next_member=incomplete,original_complete_archive_not_recovered=True,central_directory_not_available=True,missing_transport_indices=list(range(9,22)),old_model_native_Torch_not_replayed=True,new_physical_outputs_do_not_inherit_original_entities=True)
 put(S/'SURVIVING_PREFIX_READBACK.json',enc(report));print(json.dumps({k:report[k]for k in ('status','complete_members','complete_member_bytes','incomplete_next_member')}))
if __name__=='__main__':main()
