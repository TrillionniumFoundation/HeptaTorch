#!/usr/bin/env python3
"""Lossless whole-file interning of three immutable StepLR build roots.

The archive contains every regular file under compact-native-v1/v2/v3,
including the original compiler refusal and both successful fresh builds.
No compiler, linker, HIA VM, native image or Torch is executed.
"""
import base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
W=Path(__file__).resolve().parent
ROOTS=('compact-native-v1','compact-native-v2','compact-native-v3')
EXPECTED_REPORTS={
 'compact-native-v2/native20a0762a-typed-steplr-disp8-local-v1/REPORT.json':(226459,'9f0af6f23c9ae40c650e7e316cd23ad1a07126f04342b4b7a11f88ba5d107800'),
 'compact-native-v3/native6ced6faa-typed-steplr-disp8-local-v1/REPORT.json':(226468,'8783d82cf6ff1607bf4406c2d1a1394171b2a1893616f3db4b9434f485cf7aae')}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()
 return tuple(getattr(s,k)for k in('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_FSIZE,(67108864,67108864));signal.alarm(90)
 start,cpu=time.monotonic(),time.process_time();out=W/'complete-three-native-custody-v1';assert not out.exists()
 free=os.statvfs(W);assert free.f_bavail*free.f_frsize>=134217728
 for name,want in EXPECTED_REPORTS.items():b=(W/name).read_bytes();assert(len(b),pin(b)['sha256'])==want
 files=[]
 for name in ROOTS:
  root=W/name;assert root.is_dir()and not root.is_symlink()
  for p in root.rglob('*'):
   assert not p.is_symlink()
   if p.is_file():files.append(p)
 files.sort();assert len(files)==len(set(files));out.mkdir();rows=[];unique={}
 for p in files:
  identity=physical(p);b=p.read_bytes();assert physical(p)==identity;content=pin(b);key=content['sha256'];n=p.relative_to(W).as_posix()
  if key in unique:
   prior=unique[key];assert prior['content']==content and Path(prior['donor']).read_bytes()==b
  else:unique[key]=dict(content=content,donor=str(p),roles=[])
  unique[key]['roles'].append(n);rows.append(dict(path=n,body='bodies/'+key,content=content,physical_decimal=[str(x)for x in identity]))
 manifest=dict(schema='heptatorch.steplr.complete-three-native-roots.interned.v1',roots=list(ROOTS),entities=rows,complete_original_files=len(rows),complete_original_bytes=sum(x['content']['bytes']for x in rows),unique_body_count=len(unique),unique_body_bytes=sum(x['content']['bytes']for x in unique.values()),interning_requires_full_byte_equality=True,physical_observations_are_historical_not_restored_process_qualification=True)
 mb=enc(manifest);archive=out/'COMPLETE_ORIGINAL_BODIES.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for key,item in sorted(unique.items()):
   b=Path(item['donor']).read_bytes();assert pin(b)==item['content'];x=zipfile.ZipInfo('bodies/'+key,(2026,12,16,0,0,0));x.compress_type=zipfile.ZIP_DEFLATED;x.external_attr=0o100600<<16;z.writestr(x,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
   assert z.fp.tell()<=50331648,'new evidence archive byte cap'
  x=zipfile.ZipInfo('MANIFEST.json',(2026,12,16,0,0,0));x.compress_type=zipfile.ZIP_DEFLATED;x.external_attr=0o100600<<16;z.writestr(x,mb,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 raw=archive.read_bytes();assert len(raw)<=50331648;byname={x['path']:x for x in rows};checked=[]
 with zipfile.ZipFile(archive)as z:
  assert len(z.infolist())==len(unique)+1==len(set(z.namelist()))and z.read('MANIFEST.json')==mb
  for x in z.infolist():
   b=z.read(x);off=x.header_offset;assert raw[off:off+4]==b'PK\x03\x04';nl,el=struct.unpack_from('<HH',raw,off+26);at=off+30+nl+el;d=zlib.decompressobj(-15);v=d.decompress(raw[at:at+x.compress_size])+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and v==b and zlib.crc32(v)&0xffffffff==x.CRC
   if x.filename=='MANIFEST.json':assert b==mb;continue
   key=x.filename.split('/')[1];item=unique[key];assert pin(b)==item['content']
   for name in item['roles']:
    row=byname[name];p=W/name;assert p.read_bytes()==b and[str(x)for x in physical(p)]==row['physical_decimal'];checked.append(name)
 assert sorted(checked)==sorted(byname)
 for name in ROOTS:assert {p.relative_to(W).as_posix()for p in(W/name).rglob('*')if p.is_file()}=={n for n in byname if n.startswith(name+'/')}
 parts=[]
 for i,at in enumerate(range(0,len(raw),1048576)):
  b=raw[at:at+1048576];name='parts/part-%04d.json'%i;pb=enc(dict(schema='heptatorch.lossless-base64-transport.v1',index=i,offset=at,decoded=pin(b),base64=base64.b64encode(b).decode()));put(out/name,pb);parts.append(dict(path=name,content=pin(pb),decoded=pin(b),index=i,offset=at))
 assert b''.join(base64.b64decode(json.loads((out/p['path']).read_bytes())['base64'],validate=True)for p in parts)==raw
 put(out/'MANIFEST.json',mb)
 report=dict(schema='heptatorch.steplr.complete-three-native-custody.v1',status='PASS_ALL_ORIGINAL_ENTITIES_AND_EXACT_LOGICAL_INVERSE',archive=pin(raw),manifest=pin(mb),complete_original_files=len(rows),complete_original_bytes=manifest['complete_original_bytes'],unique_body_count=len(unique),unique_body_bytes=manifest['unique_body_bytes'],ZIP_members=len(unique)+1,parts=parts,all_original_byte_and_nine_physical_fields_equal=True,all_original_regular_file_populations_equal=True,all_ZIP_members_CRC_SHA_DEFLATE_EOF_pass=True,all_base64_parts_whole_inverse_equal=True,source_toolchain_objects_images_link_requests_and_original_terminals_included=True,original_v4_compiler_failure_preserved=True,original_v5_v6_success_preserved=True,new_native_VM_Torch_execution=False,hard_resource_qualification=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,alarm=90,AS=536870912,largest_output_file=67108864))
 assert report['CPU_seconds']<=60 and report['wall_seconds']<=90
 put(out/'INDEX.json',enc(report));print(json.dumps({k:report[k]for k in('status','archive','complete_original_files','complete_original_bytes','unique_body_count','unique_body_bytes','ZIP_members','CPU_seconds','wall_seconds')}),flush=True)
if __name__=='__main__':main()
