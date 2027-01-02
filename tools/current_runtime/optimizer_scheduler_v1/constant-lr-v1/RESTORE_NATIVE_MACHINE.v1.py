#!/usr/bin/env python3
"""Restore all completed ConstantLR native65 and MACHINE64 evidence; execute no model or native."""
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
 raw=(x.frozen/'INDEX.json').read_bytes();assert pin(raw)=={'bytes': 23658, 'sha256': '7bada7e590c92c6c618464d62547486d9f1e0c65ab8935ccdb108b39f463a8bf', 'git_blob_sha': '7866310e89bedb79289d56c37b01dec359e30e22'};index=json.loads(raw);parts=[];offset=0
 for i,row in enumerate(index['parts']):
  raw=(x.frozen/safe(row['path'])).read_bytes();assert pin(raw)==row['content'];p=json.loads(raw)
  assert p['index']==row['index']==i and p['offset']==row['offset']==offset
  b=base64.b64decode(p['base64'],validate=True);assert pin(b)==p['content']==row['decoded'];parts.append(b);offset+=len(b)
 carrier=b''.join(parts);del parts;assert pin(carrier)==index['archive'];tail=struct.unpack_from('<IHHHHIIH',carrier,len(carrier)-22)
 assert tail[:5]==(0x06054b50,0,0,241,241)and tail[-1]==0 and tail[5]+tail[6]==len(carrier)-22
 with zipfile.ZipFile(io.BytesIO(carrier))as z:
  infos=z.infolist();assert len(infos)==len(set(z.namelist()))==241 and z.start_dir==tail[6]
  mb=z.read('MANIFEST.json');assert pin(mb)==index['manifest'];m=json.loads(mb);records={r['path']:r for r in m['records']};assert len(records)==240 and set(z.namelist())==set(records)|{'MANIFEST.json'}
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
 p=x.output/'restored/native-v1/cold';build=json.loads((p/'build.json').read_bytes());report=json.loads((p.parent/'REPORT.json').read_bytes())
 assert build['status']=='PASS_NATIVE_BUILD_ONLY'and report['status']=='PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY'and len(build['units'])==64 and len(build['processes'])==65 and build['objects_reused']is False
 objects=[]
 for unit,process in zip(build['units'],build['processes'][:64]):
  source=(p/(unit['name']+'.hepta')).read_bytes();obj=(p/(unit['name']+'.o')).read_bytes()
  assert pin(source)['sha256']==unit['source_sha256']==process['input_sha256']and len(source)==process['input_bytes']
  assert pin(obj)['sha256']==unit['object_sha256']==process['stdout_sha256']and len(obj)==unit['object_bytes']==process['stdout_bytes']
  assert process['started']and process['exit_code']==0 and process['stdout_EOF']and process['stderr_EOF']and process['stderr_bytes']==0 and process['elapsed_seconds']<=120
  objects.append(obj)
 request=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(b))+b for b in objects);assert request==(p/'link.request.bin').read_bytes()
 image=(p/'heptatorch').read_bytes();assert pin(image)['sha256']==build['native_sha256']=='09b50984c09cd7378b2c0999b3f2aacd4d44378a8191f7bb6fce73abf6f6a61e'and len(image)==build['native_bytes']==16363520
 m=x.output/'restored/machine-v1/controls/result';mr=json.loads((m/'REPORT.json').read_bytes());assert mr['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and mr['units_decoded']==64 and mr['imported_call_occurrences']==27457
 packed=(m/'COMPLETE64_MACHINE_STACK_PROOF.json.zlib').read_bytes();d=zlib.decompressobj();body=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
 assert {k:pin(body)[k]for k in('bytes','sha256')}==mr['complete_machine_proof']['decoded']
 elapsed,total=time.monotonic()-start,time.process_time()-cpu;assert elapsed<=90 and total<=60
 report=dict(schema='heptatorch.constantlr.complete241-independent-readback.v1',status='PASS_COMPLETE241_BYTES',archive=index['archive'],manifest=index['manifest'],logical_files=240,ZIP_members=241,expanded_bytes=index['expanded_bytes'],all_CRC_SHA_Git_DEFLATE_EOF_full_readback=True,all64_objects_and_original_link_request_equal=True,CPU_seconds=total,wall_seconds=elapsed,limits=dict(CPU=60,wall=90,AS=512<<20),original_physical_identity_inherited=False,original_native65_session=67065,original_MACHINE64_session=13546,model_native_Torch_executed=False)
 put(x.output/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
