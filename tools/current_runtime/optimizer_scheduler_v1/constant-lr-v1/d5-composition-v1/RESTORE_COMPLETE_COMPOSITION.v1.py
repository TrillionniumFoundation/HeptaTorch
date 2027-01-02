#!/usr/bin/env python3
"""Restore all frozen D5 ConstantLR source/client16 bytes; run no model or native code."""
import argparse,base64,binascii,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def safe(s):
 p=PurePosixPath(s);assert s==p.as_posix()and not p.is_absolute()and '..'not in p.parts and '\\'not in s
 return p
def main():
 a=argparse.ArgumentParser();a.add_argument('--frozen',type=Path,required=True);a.add_argument('--output',type=Path,required=True);x=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(90);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();assert x.output.is_absolute()and not x.output.exists();x.output.mkdir(parents=True)
 raw=(x.frozen/'INDEX.json').read_bytes();assert pin(raw)=={'bytes': 9970, 'sha256': 'd59cace27d38e8635159c16776c058cdc13234081320eaca4db95f7de7da183a', 'git_blob_sha': 'a859d0d7a87a31cc1a6727e474421d93af9a207d'};index=json.loads(raw);parts=[];offset=0
 for i,row in enumerate(index['parts']):
  raw=(x.frozen/safe(row['path'])).read_bytes();assert pin(raw)==row['content'];p=json.loads(raw)
  assert p['index']==row['index']==i and p['offset']==row['offset']==offset
  b=base64.b64decode(p['base64'],validate=True);assert pin(b)==p['content']==row['decoded'];parts.append(b);offset+=len(b)
 carrier=b''.join(parts);del parts;assert pin(carrier)==index['archive'];tail=struct.unpack_from('<IHHHHIIH',carrier,len(carrier)-22)
 assert tail[:5]==(0x06054b50,0,0,162,162)and tail[-1]==0 and tail[5]+tail[6]==len(carrier)-22
 with zipfile.ZipFile(io.BytesIO(carrier))as z:
  infos=z.infolist();assert len(infos)==len(set(z.namelist()))==162 and z.start_dir==tail[6]
  mb=z.read('MANIFEST.json');assert pin(mb)==index['manifest'];m=json.loads(mb);records={r['path']:r for r in m['records']};assert len(records)==161 and set(z.namelist())==set(records)|{'MANIFEST.json'}
  cursor=0
  for zi in sorted(infos,key=lambda v:v.header_offset):
   safe(zi.filename);assert zi.header_offset==cursor and not zi.is_dir()and zi.flag_bits==0
   h=struct.unpack_from('<IHHHHHIIIHH',carrier,cursor);assert h[0]==0x04034b50 and h[2]==0 and h[3]==zi.compress_type and (h[6],h[7],h[8])==(zi.CRC,zi.compress_size,zi.file_size)
   ns=cursor+30;assert carrier[ns:ns+h[9]]==zi.filename.encode();cs=ns+h[9]+h[10];ce=cs+zi.compress_size;assert ce<=z.start_dir;c=carrier[cs:ce]
   if zi.compress_type==8:
    d=zlib.decompressobj(-15);b=d.decompress(c,zi.file_size+1)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
   else:assert zi.compress_type==0;b=c
   assert len(b)==zi.file_size and binascii.crc32(b)&0xffffffff==zi.CRC and z.read(zi.filename)==b
   if zi.filename=='MANIFEST.json':assert b==mb
   else:
    r=records[zi.filename];assert pin(b)==r['content']and '%08x'%zi.CRC==r['CRC32'];mode=int(r['physical']['st_mode']);assert stat.S_ISREG(mode)and zi.external_attr>>16==mode
    p=x.output/'restored'/safe(zi.filename);put(p,b);os.chmod(p,stat.S_IMODE(mode));assert pin(p.read_bytes())==r['content']
   cursor=ce
  assert cursor==z.start_dir;assert sum(i.file_size for i in infos)==index['expanded_bytes'];put(x.output/'ORIGINAL_MANIFEST.json',mb)
 p=x.output/'restored/source-recovery-v2/result/package';profile=json.loads((p/'PROFILE.json').read_bytes());wanted={**profile['files'],profile['builder']['path']:profile['builder'],profile['stack_inspector']['path']:profile['stack_inspector']}
 assert len(wanted)==112 and {q.relative_to(p).as_posix()for q in p.rglob('*')if q.is_file()}==set(wanted)|{'PROFILE.json'}
 for name,row in wanted.items():assert {k:pin((p/safe(name)).read_bytes())[k]for k in('bytes','sha256')}=={k:row[k]for k in('bytes','sha256')}
 elapsed,total=time.monotonic()-start,time.process_time()-cpu;assert elapsed<=90 and total<=60
 report=dict(schema='heptatorch.constantlr.d5-complete162-independent-readback.v1',status='PASS_COMPLETE162_BYTES',archive=index['archive'],manifest=index['manifest'],logical_files=161,ZIP_members=162,expanded_bytes=index['expanded_bytes'],all_CRC_SHA_Git_DEFLATE_EOF_full_readback=True,all113_source_files_equal=True,CPU_seconds=total,wall_seconds=elapsed,limits=dict(CPU=60,wall=90,AS=512<<20),original_physical_identity_inherited=False,parent_original_physical_identity_not_reconstructed=True,model_native_Torch_executed=False)
 put(x.output/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
