#!/usr/bin/env python3
"""Preserve complete already-executed paired proof originals; execute no captured code."""
import argparse,base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
SNAPSHOT={'bytes':24286,'sha256':'b7b66c238f229d08dab9f2b7f050473e887f4b60ab25d835687a40c9b6ee14d2','git_blob_sha':'0e1268eb86c812af391324ddc08fc6df906aada9'}
F=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def fields(s):return {k:str(getattr(s,k)) for k in F}
def read(p,w=None):
 p=Path(p);need(not any(q.is_symlink() for q in (p,*p.parents)),'no symlink')
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),'ordinary')
  with os.fdopen(os.dup(fd),'rb') as f:b=f.read()
  need(fields(a)==fields(os.fstat(fd))==fields(p.lstat()) and len(b)==a.st_size,'whole stable EOF')
 finally:os.close(fd)
 if w:
  for k in ('bytes','sha256','git_blob_sha'):
   if k in w:need(pin(b)[k]==w[k],'whole fixed '+k)
  if 'physical_fields_decimal' in w:need(fields(a)==w['physical_fields_decimal'],'actual snapshot identity')
  if 'mode' in w:need(stat.S_IMODE(a.st_mode)==w['mode'],'actual original mode')
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:need(f.write(b)==len(b),'whole create-only')
 need(read(p)==b,'whole readback')
 return pin(b)
def safe(n):
 p=PurePosixPath(n);need(type(n)is str and n and p.as_posix()==n and not p.is_absolute() and not any(x in ('.','..') for x in p.parts) and '\\' not in n and '\0' not in n,'safe exact path')
 return p
def main():
 a=argparse.ArgumentParser();a.add_argument('--snapshot',type=Path,required=True);a.add_argument('--output',type=Path,required=True);a=a.parse_args()
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19,'original60/90/512MiB/nice19')
 signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
 raw=read(a.snapshot,SNAPSHOT);s=json.loads(raw);rows=s['files']
 need(len(rows)==32 and s['file_count']==32 and sum(r['bytes'] for r in rows)==93578804==s['payload_bytes'],'complete original population')
 need(len({r['name'] for r in rows})==32 and len({r['original_path'] for r in rows})==32,'unique complete names')
 by={r['name']:r for r in rows}
 def body(n):return read(by[n]['original_path'],by[n])
 for r in rows:safe(r['name']);read(r['original_path'],r)
 report=json.loads(body('paired-e157-process-v1/result/REPORT.json'));terminal=json.loads(body('paired-e157-process-v1/TERMINAL.json'))
 need(report['status']=='PASS_COMPLETE_PAIRED_DISP8_OBJECT_AND_IMAGE_RELATION_ONLY' and terminal['worker_report']==pin(body('paired-e157-process-v1/result/REPORT.json')),'actual complete original report')
 need(terminal['exit_code']==0 and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True and terminal['reaped'] is True and terminal['retry_count']==0,'actual original terminal')
 for role in ('stdout','stderr'):need(pin(body('paired-e157-process-v1/'+role+'.original.log'))==terminal[role],'complete original pipes')
 for n,key in [('COMPLETE_INSTRUCTION_RELATION.jsonl.gz','complete_proof'),('COMPLETE_ALL64_FUNCTION_RELATIONS.json','full_function_relations'),('COMPLETE_LINKED_IMAGES.json','full_linked_image_relations')]:
  need(pin(body('paired-e157-process-v1/result/'+n))==report[key],'complete large original role')
 proof=Path(by['paired-e157-process-v1/result/COMPLETE_INSTRUCTION_RELATION.jsonl.gz']['original_path'])
 d=zlib.decompressobj(31);h=hashlib.sha256();extent=lines=0;last=b''
 with proof.open('rb') as f:
  while True:
   chunk=f.read(65536)
   if not chunk:break
   need(not d.eof,'single gzip stream')
   while chunk:
    b=d.decompress(chunk,65536);chunk=d.unconsumed_tail
    extent+=len(b);lines+=b.count(b'\n');h.update(b)
    if b:last=b[-1:]
    need(extent<=342949551 and not d.unused_data,'bounded complete gzip/no trailing')
  b=d.flush();extent+=len(b);lines+=b.count(b'\n');h.update(b)
  if b:last=b[-1:]
 need(d.eof and not d.unused_data and not d.unconsumed_tail and extent==342949551 and lines==2644487 and last==b'\n' and h.hexdigest()=='d14f17b927f825e2c64da782776617df96071762b9ca23dee5f653d703a83d85','entire gzip CRC32/ISIZE/EOF and decoded hash/lines')
 need(report['proof_decoded']==dict(decoded_bytes=extent,decoded_sha256=h.hexdigest(),lines=lines),'original decoded proof join')
 out=a.output;out.mkdir(parents=True,exist_ok=False);put(out/'MANIFEST.json',raw)
 zpath=out/'COMPLETE_PAIRED_ORIGINALS.zip'
 with zipfile.ZipFile(zpath,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False) as z:
  for name,b,mode in [('MANIFEST.json',raw,0o644)]+[(r['name'],None,r['mode']) for r in rows]:
   if b is None:b=body(name)
   i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|mode)<<16
   z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 zraw=read(zpath);expected=[dict(name='MANIFEST.json',mode=0o644,**pin(raw))]+rows
 local=0;decoded=0
 with zipfile.ZipFile(zpath) as z:
  need(len(z.infolist())==33 and not z.comment,'complete ZIP member census')
  for i,r in zip(z.infolist(),expected):
   n=r['name'].encode();need(i.filename==r['name'] and i.header_offset==local and i.compress_type==8 and i.flag_bits==0,'ordered whole member')
   q=struct.unpack_from('<IHHHHHIIIHH',zraw,local);need(q[:6]==(0x04034b50,20,0,8,0,33) and q[6:9]==(i.CRC,i.compress_size,i.file_size) and q[-2:]==(len(n),0) and zraw[local+30:local+30+len(n)]==n,'whole local header')
   pos=local+30+len(n);end=pos+i.compress_size;zd=zlib.decompressobj(-15);b=zd.decompress(zraw[pos:end],r['bytes']+1)
   need(zd.eof and not zd.unused_data and not zd.unconsumed_tail and zlib.crc32(b)==i.CRC and z.read(i)==b and pin(b)=={k:r[k] for k in ('bytes','sha256','git_blob_sha')} and stat.S_IMODE(i.external_attr>>16)==r['mode'],'all raw DEFLATE/CRC/SHA/Git/mode')
   local=end;decoded+=len(b)
  need(local==z.start_dir and decoded==93603090,'complete local EOF/population')
 parts=[]
 for index,offset in enumerate(range(0,len(zraw),196608)):
  b=zraw[offset:offset+196608];name=f'part-{index:04d}.json';data=dict(schema='heptatorch.disp8-paired-originals.part.v1',index=index,offset=offset,decoded=pin(b),base64=base64.b64encode(b).decode())
  encoded=put(out/name,enc(data));parts.append(dict(name=name,index=index,offset=offset,decoded=pin(b),encoded=encoded))
 for r in rows:read(r['original_path'],r)
 transport=dict(schema='heptatorch.disp8-paired-originals.transport.v1',archive=pin(zraw),manifest=pin(raw),parts=parts,part_bytes=196608,part_count=len(parts),payload_count=32,payload_bytes=93578804,members=33,decoded_bytes=93603090,original_paired_session=57668,original_decoded_proof=report['proof_decoded'],raw_JSON_and_modes_preserved=True,original_execution_replayed=False)
 tr=put(out/'TRANSPORT.json',enc(transport))
 result=dict(schema='heptatorch.disp8-paired-originals.capture.v1',status='PASS_COMPLETE_ALL_PAIRED_ORIGINALS_AND_GZIP_PROOF_CUSTODY',archive=pin(zraw),transport=tr,manifest=pin(raw),parts=len(parts),members=33,payload_count=32,payload_bytes=93578804,decoded_bytes=93603090,full_gzip_CRC_ISIZE_EOF=True,all_ZIP_raw_DEFLATE_CRC_SHA_Git_modes=True,decoded_proof=report['proof_decoded'],actual_CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=536870912,nice=19),original_execution_replayed=False,native_executed=False,aggregate_cgroup_qualification=False)
 need(result['actual_CPU_seconds']<=60 and result['wall_seconds']<=90,'actual complete capture resource budget')
 rr=put(out/'REPORT.json',enc(result));signal.alarm(0);print(json.dumps(dict(status=result['status'],report=rr,archive=pin(zraw),parts=len(parts),CPU_seconds=result['actual_CPU_seconds'],wall_seconds=result['wall_seconds']),sort_keys=True),flush=True)
if __name__=='__main__':main()
