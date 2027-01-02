#!/usr/bin/env python3
"""Lossless custody of both original native identities and exact diagnostic units; no tool execution."""
import base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
BASE=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/polynomial-lr-v1')
OUT=Path('/tmp/heptatorch-owner-polynomial-native-custody-v2')
NAMES=['native8be9928-v1','function-compiler-diagnostic-v1','function-compiler-diagnostic-v2','repaired-compiler-observation-v4','native8c1a9eb3-v2','machine8c1a9eb3-v2']
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary exact input')
 return {k:str(getattr(s,k))for k in ['st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns']}
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive output')
 need(p.read_bytes()==b,'whole output readback');return pin(b)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
 need(not OUT.exists(),'new archive identity');OUT.mkdir();(OUT/'parts').mkdir()
 fixed=[('native8be9928-v1/result/REPORT.json','3190e842ff76d821b4d91fc6f3c97f2ec5b82329','FAIL_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC'),('native8c1a9eb3-v2/result/REPORT.json','0edeb6911b8acaed65fd27b588d1c452dfd57b20','PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY'),('machine8c1a9eb3-v2/controls/result/REPORT.json','d45dc0974aac644971c6020524f550cbdec118f7','PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY')]
 executions=[]
 for rel,git,status in fixed:
  raw=(BASE/rel).read_bytes();need(pin(raw)['git_blob_sha']==git and json.loads(raw)['status']==status,'exact immutable original result')
  executions.append(dict(path=rel,content=pin(raw),original_status=status))
 files=sorted(p for n in NAMES for p in(BASE/n).rglob('*')if p.is_file())
 need(len(files)==507 and len(set(files))==507,'entire fixed execution population')
 archive=OUT/'COMPLETE_ORIGINAL_NATIVE_EXECUTIONS.zip';rows=[]
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for p in files:
   need(not any(x.is_symlink()for x in(p,*p.parents)),'ordinary source hierarchy')
   a=physical(p);raw=p.read_bytes();need(physical(p)==a and len(raw)==int(a['st_size']),'whole stable original before capture')
   rel=p.relative_to(BASE).as_posix();i=zipfile.ZipInfo(rel,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=int(a['st_mode'])<<16
   z.writestr(i,raw,compresslevel=6);rows.append(dict(path=rel,content=pin(raw),physical_decimal_strings=a))
 whole=archive.read_bytes()
 with zipfile.ZipFile(archive)as z:
  info=z.infolist();need(len(info)==len(rows)==len({i.filename for i in info}),'exact ZIP central population')
  for i,row in zip(info,rows):
   need(i.filename==row['path']and i.compress_type==8 and i.external_attr>>16==int(row['physical_decimal_strings']['st_mode']),'complete original member header')
   off=i.header_offset;need(whole[off:off+4]==b'PK\x03\x04','local header')
   n,e=struct.unpack_from('<HH',whole,off+26);start_at=off+30+n+e;comp=whole[start_at:start_at+i.compress_size]
   d=zlib.decompressobj(-15);raw=d.decompress(comp);raw+=d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==i.file_size and(zlib.crc32(raw)&0xffffffff)==i.CRC,'entire raw DEFLATE EOF/CRC/extent')
   need(pin(raw)==row['content']and z.read(i)==raw,'all whole original body identities')
   p=BASE/row['path'];need(physical(p)==row['physical_decimal_strings']and p.read_bytes()==raw,'all original physical/content identities after capture')
 need(sorted(p for n in NAMES for p in(BASE/n).rglob('*')if p.is_file())==files,'all and only unchanged original population after')
 parts=[];size=393216
 for index,offset in enumerate(range(0,len(whole),size)):
  raw=whole[offset:offset+size];payload=dict(schema='heptatorch.complete-binary-transport-part.v1',index=index,offset=offset,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),base64=base64.b64encode(raw).decode())
  name='part-%04d.json'%index;body=enc(payload);part=put(OUT/'parts'/name,body)
  parts.append(dict(index=index,offset=offset,decoded=pin(raw),file='parts/'+name,content=part))
 rebuilt=bytearray()
 for row in parts:
  body=(OUT/row['file']).read_bytes();need(pin(body)==row['content'],'complete encoded transport body');p=json.loads(body);raw=base64.b64decode(p['base64'],validate=True)
  need(p['index']==row['index']and p['offset']==row['offset']==len(rebuilt)and p['bytes']==len(raw)and pin(raw)==row['decoded'],'complete transport exact ordered inverse')
  rebuilt.extend(raw)
 need(bytes(rebuilt)==whole,'whole ZIP transport inverse');del rebuilt
 report=dict(schema='heptatorch.polynomiallr.complete-native-executions-custody.v2',status='PASS_COMPLETE507_ORIGINAL_BYTE_CUSTODY',original_execution_roots=NAMES,original_results=executions,original_native_failures_unchanged=True,no_model_native_reference_compiler_or_linker_reexecuted=True,files=rows,file_count=len(rows),decoded_bytes=sum(r['content']['bytes']for r in rows),archive=pin(whole),parts=parts,part_count=len(parts),all_originals_after_equal=True,all_population_mode_crc_sha_git_and_deflate_EOF=True,whole_part_transport_inverse=True,archive_resource_limits=dict(CPU=60,wall=90,AS=536870912),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,qualification_inherited=False)
 need(report['CPU_seconds']<=60 and report['wall_seconds']<=90,'archive only original declared resource bounds')
 rp=put(OUT/'INDEX.json',enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report['status'],files=len(rows),decoded_bytes=report['decoded_bytes'],archive=report['archive'],part_count=len(parts),index=rp,CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'])),flush=True)
if __name__=='__main__':main()
