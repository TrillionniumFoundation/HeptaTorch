#!/usr/bin/env python3
"""Lossless source113/client16 capsule; all bodies read back, no HIA execution."""
import base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path('/workspace/library-files/heptatorch-execution-cp175')
SRC=Path('/tmp/heptatorch-owner-mean-broadcast-b7-v1/constructed-v1')
CLIENT=B/'owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1'
OUT=Path('/tmp/heptatorch-owner-mean-broadcast-b7-v1/complete-source-capsule-v1')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phys(p):
 s=p.lstat();return{k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def read(p):
 need(p.is_file()and not p.is_symlink(),'ordinary input');a=phys(p);b=p.read_bytes();need(phys(p)==a,'stable complete input');return b,a
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete output write')
 need(p.read_bytes()==b,'full output readback')
def main():
 t=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
 def expired(*a):raise TimeoutError('original90 archive bound')
 signal.signal(signal.SIGALRM,expired);signal.alarm(90);OUT.mkdir(exist_ok=False)
 profile_raw,_=read(SRC/'package/PROFILE.json');profile=json.loads(profile_raw)
 need(pin(profile_raw)['sha256']=='c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314','fixed final profile')
 expected=dict(profile['files'])
 for k in('builder','stack_inspector'):r=profile[k];expected[r['path']]={a:r[a]for a in('bytes','sha256')}
 expected['PROFILE.json']={k:pin(profile_raw)[k]for k in('bytes','sha256')}
 need(len(expected)==113,'whole113 population')
 members={}
 for name,want in expected.items():
  p=SRC/'package'/name;raw,v=read(p);need(all(pin(raw)[k]==val for k,val in want.items()),'exact complete113 body');members['package/'+name]=(p,raw,v)
 for n in('ENTRY.py','REPORT.json','COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json'):
  p=SRC/n;raw,v=read(p);members[n]=(p,raw,v)
 for n in('PREPARE_COMPLETE113.v1.py','COMPLETE_CONTROLLER_RELATION.json','RUN_COMPOSED_SOURCE_ONCE.v1.py','CENSUS_COMPLETE64.v1.py','COMPLETE64_CENSUS.json','CAPTURE_COMPLETE_SOURCE.v1.py','source-process-v1/REQUEST.json','source-process-v1/stdout.bin','source-process-v1/stderr.bin','source-process-v1/TERMINAL.json'):
  p=HERE/n;raw,v=read(p);members['controls/'+n]=(p,raw,v)
 for n,p in [('MEAN_PATCH.json',HERE.parent/'actual-source-v1/PATCH.json'),('BROADCAST_PATCH.json',B/'precision/f32-broadcast-sum-order-v1/source/COMPLETE_PATCH.json')]:
  raw,v=read(p);members['patches/'+n]=(p,raw,v)
 cmraw,cmv=read(CLIENT/'MANIFEST.json');need(pin(cmraw)['sha256']=='b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d','fixed ConstantLR client16 manifest');cm=json.loads(cmraw)
 clientrows=cm['files'] if 'files'in cm else cm
 need(isinstance(clientrows,dict)and len(clientrows)==16,'complete client16 map')
 for name,want in clientrows.items():
  p=CLIENT/'client/heptatorch'/name;raw,v=read(p);need(all(pin(raw)[k]==want[k]for k in('bytes','sha256')),'complete fixed client16 file');members['client/heptatorch/'+name]=(p,raw,v)
 members['CLIENT_MANIFEST.json']=(CLIENT/'MANIFEST.json',cmraw,cmv)
 relation=members['COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json'][1];z=zlib.compress(relation,9)
 put(OUT/'COMPLETE_SOURCE_RELATION.zlib.json',enc(dict(schema='heptatorch.complete-zlib-carrier.v1',decoded=pin(relation),compressed=pin(z),zlib_base64=base64.b64encode(z).decode())))
 rows=[dict(path=name,content=pin(raw),mode=int(v['st_mode']),original_path=str(p),physical_decimal_strings=v)for name,(p,raw,v)in sorted(members.items())]
 manifest=dict(schema='heptatorch.complete-source-capsule.v1',files=rows,whole_source113=True,whole_client16=True,source_counts=profile['source_counts'],profile=pin(profile_raw),ENTRY=pin(members['ENTRY.py'][1]),runtime=pin(members['package/source82/tools/current_runtime/source/runtime.hepta'][1]),all14_original_limits=profile['original14_limits'],original_physical_identity_must_not_be_inherited=True,native_VM_Torch_executed=False)
 mr=enc(manifest);put(OUT/'MANIFEST.json',mr)
 archive=OUT/'COMPLETE_SOURCE.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as zf:
  for n,(_,raw,v)in sorted(members.items()):
   info=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));info.compress_type=8;info.external_attr=int(v['st_mode'])<<16;zf.writestr(info,raw,compress_type=8,compresslevel=6)
  info=zipfile.ZipInfo('MANIFEST.json',date_time=(1980,1,1,0,0,0));info.compress_type=8;info.external_attr=(stat.S_IFREG|0o644)<<16;zf.writestr(info,mr,compress_type=8,compresslevel=6)
 ar=archive.read_bytes();expanded=0
 with zipfile.ZipFile(archive)as zf:
  infos=zf.infolist();need(len(infos)==len(members)+1 and len({i.filename for i in infos})==len(infos),'complete distinct ZIP population')
  for i in infos:
   need(i.compress_type==8 and not(i.flag_bits&1)and not i.is_dir(),'ordinary deflated original member')
   at=i.header_offset;h=struct.unpack_from('<4s5H3I2H',ar,at);need(h[0]==b'PK\x03\x04','original local header');start=at+30+h[-2]+h[-1];compressed=ar[start:start+i.compress_size]
   dz=zlib.decompressobj(-15);raw=dz.decompress(compressed)+dz.flush();need(dz.eof and not dz.unused_data and not dz.unconsumed_tail,'complete raw deflate EOF')
   need(len(raw)==i.file_size and(zlib.crc32(raw)&0xffffffff)==i.CRC and zf.read(i)==raw,'ZIP CRC/size/full readback')
   want=mr if i.filename=='MANIFEST.json'else members[i.filename][1];need(raw==want,'complete original member byte equality');expanded+=len(raw)
 for _,(p,raw,v)in members.items():need(phys(p)==v and p.read_bytes()==raw,'all original entities unchanged after capture')
 parts=[];chunk=393216
 for i,offset in enumerate(range(0,len(ar),chunk)):
  raw=ar[offset:offset+chunk];value=dict(index=i,offset=offset,data=pin(raw),base64=base64.b64encode(raw).decode());body=enc(value);name='parts/part-%04d.json'%i;put(OUT/name,body);parts.append(dict(path=name,index=i,offset=offset,data=pin(raw),transport=pin(body)))
 index=dict(schema='heptatorch.complete-source-capsule-transport.v1',archive=pin(ar),manifest=pin(mr),member_count=len(members)+1,source_files=113,client_files=16,payload_files=len(members),expanded_bytes=expanded,parts=parts)
 put(OUT/'INDEX.json',enc(index));report=dict(status='PASS_COMPLETE_SOURCE_CAPSULE_ALL_MEMBERS',archive=pin(ar),index=pin(enc(index)),manifest=pin(mr),member_count=len(members)+1,expanded_bytes=expanded,parts=len(parts),all_CRC_SHA_Git_EOF_original_bytes_equal=True,all_original_inputs_stable=True,native_VM_Torch_executed=False,limits=dict(CPU=60,wall=90,AS=512<<20),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-t)
 need(report['CPU_seconds']<=60 and report['wall_seconds']<=90,'observed original archive budget');put(OUT/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
