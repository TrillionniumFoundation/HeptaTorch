#!/usr/bin/env python3
"""Independently restore all original disp8 paired evidence from fixed complete parts.
This program does not execute the archived reader, native code, compiler, or model."""
import argparse,base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
ARCHIVE=dict(bytes=40303615,sha256='7e34eeccd66897ef7a1edbdb7daeeadb4cabdb7e3864f53a454f801628d682bc',git_blob_sha='776da3a8a06633c89e753f77ef43773abe89385b')
TRANSPORT=dict(bytes=103631,sha256='a846bd799c5ea397f2bc6305c9654439e764012562861b262e6b063fdf2a08c6',git_blob_sha='4e8bba06e09525ae79af156eba7305970eaa20aa')
MANIFEST=dict(bytes=24286,sha256='b7b66c238f229d08dab9f2b7f050473e887f4b60ab25d835687a40c9b6ee14d2',git_blob_sha='0e1268eb86c812af391324ddc08fc6df906aada9')
F=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(b):
 def pairs(p):
  d={}
  for k,v in p:need(k not in d,'duplicate JSON key');d[k]=v
  return d
 def bad(s):raise ValueError('nonfinite JSON '+s)
 return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def fields(s):return {k:str(getattr(s,k)) for k in F}
def read(p,w=None):
 p=Path(p);need(p.is_absolute() and not any(q.is_symlink() for q in (p,*p.parents)),'absolute ordinary path')
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),'regular file')
  with os.fdopen(os.dup(fd),'rb') as f:b=f.read()
  need(fields(a)==fields(os.fstat(fd))==fields(p.lstat()) and len(b)==a.st_size,'whole stable EOF')
 finally:os.close(fd)
 q=dict(path=str(p),content=pin(b),physical_fields_decimal=fields(a))
 if w:
  for k in ('bytes','sha256','git_blob_sha'):
   if k in w:need(q['content'][k]==w[k],'entire fixed '+k)
 return b,q
def put(p,b,mode=0o644):
 need(not p.exists() and not p.is_symlink(),'create-only new identity')
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:need(f.write(b)==len(b),'whole write')
 p.chmod(mode);r,q=read(p);need(r==b and stat.S_IMODE(p.stat().st_mode)==mode,'whole created bytes/mode');return q
def safe(n):
 need(type(n)is str and n and '\\' not in n and '\0' not in n,'member string')
 p=PurePosixPath(n);need(p.as_posix()==n and not p.is_absolute() and not any(x in ('.','..') for x in p.parts),'safe exact relative path')
 return p
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--transport',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19,'original60CPU90wall512MiB/nice19')
 signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
 raw,tr=read(a.transport/'TRANSPORT.json',TRANSPORT);t=parse(raw);mr,mrr=read(a.transport/'MANIFEST.json',MANIFEST);m=parse(mr)
 need(t['schema']=='heptatorch.disp8-paired-originals.transport.v1' and t['archive']==ARCHIVE and t['manifest']==MANIFEST,'fixed complete archive identities')
 need(t['original_paired_session']==57668 and t['original_execution_replayed'] is False and t['raw_JSON_and_modes_preserved'] is True,'original scope')
 need(t['members']==33 and t['decoded_bytes']==93603090 and t['payload_count']==32 and t['payload_bytes']==93578804 and t['part_count']==205 and t['part_bytes']==196608 and len(t['parts'])==205,'entire original census')
 need(m['schema']=='heptatorch.disp8-e157-paired-all-original-proofs.fixed-snapshot.v1' and m['file_count']==32 and m['payload_bytes']==93578804 and m['all_files_ordinary'] is True and m['original_execution_replayed'] is False,'exact original manifest')
 rows=m['files'];need(len(rows)==32 and len({r['name'] for r in rows})==32 and len({r['original_path'] for r in rows})==32 and sum(r['bytes'] for r in rows)==93578804,'all original members')
 for r in rows:
  safe(r['name']);s=r['physical_fields_decimal']
  need(set(s)==set(F) and all(type(v)is str and str(int(v))==v for v in s.values()),'unaltered original64bit decimal strings')
  need(stat.S_ISREG(int(s['st_mode'])) and int(s['st_size'])==r['bytes'] and stat.S_IMODE(int(s['st_mode']))==r['mode'],'original regular mode and size')
 out=a.output;out.mkdir(parents=True,exist_ok=False)
 zp=out/'COMPLETE_PAIRED_ORIGINALS.zip';allparts=[];offset=0
 with zp.open('xb') as f:
  for i,r in enumerate(t['parts']):
   need(r['name']==f'part-{i:04d}.json' and type(r['index']) is int and r['index']==i and type(r['offset']) is int and r['offset']==offset,'ordered exact parts')
   rb,pr=read(a.transport/r['name'],r['encoded']);d=parse(rb)
   need(enc(d)==rb and set(d)=={'schema','index','offset','decoded','base64'} and d['schema']=='heptatorch.disp8-paired-originals.part.v1','canonical whole part JSON')
   need(type(d['index']) is int and d['index']==i and type(d['offset']) is int and d['offset']==offset,'inner actual part role')
   b=base64.b64decode(d['base64'],validate=True);need(base64.b64encode(b).decode()==d['base64'],'canonical base64')
   need(pin(b)==d['decoded']==r['decoded'] and len(b)==min(196608,ARCHIVE['bytes']-offset) and f.write(b)==len(b),'complete decoded part')
   offset+=len(b);allparts.append(pr)
 need(offset==ARCHIVE['bytes'],'complete archive extent')
 zraw,zr=read(zp,ARCHIVE);foot=struct.unpack_from('<IHHHHIIH',zraw,len(zraw)-22)
 need(foot==(101010256,0,0,33,33,3091,40300502,0),'exact single ZIP EOF')
 expected=[dict(name='MANIFEST.json',mode=0o644,**pin(mr))]+rows;local=0;central=foot[6];total=0;restored=[]
 with zipfile.ZipFile(zp) as z:
  need(len(z.infolist())==33 and not z.comment and z.start_dir==central,'complete directory')
  for i,w in zip(z.infolist(),expected):
   n=w['name'];safe(n);name=n.encode();mode=i.external_attr>>16
   need(i.filename==n and not i.is_dir() and i.header_offset==local and i.compress_type==8 and i.flag_bits==0,'ordered exact member')
   need(i.create_system==3 and i.date_time==(1980,1,1,0,0,0) and not i.extra and not i.comment and stat.S_ISREG(mode) and stat.S_IMODE(mode)==w['mode'],'mode/date/header')
   lh=struct.unpack_from('<IHHHHHIIIHH',zraw,local)
   need(lh[:6]==(0x04034b50,20,0,8,0,33) and lh[6:9]==(i.CRC,i.compress_size,i.file_size) and lh[-2:]==(len(name),0) and zraw[local+30:local+30+len(name)]==name,'complete local header')
   ch=struct.unpack_from('<IHHHHHHIIIHHHHHII',zraw,central)
   need(ch[:7]==(0x02014b50,788,20,0,8,0,33) and ch[7:10]==(i.CRC,i.compress_size,i.file_size) and ch[10:15]==(len(name),0,0,0,0) and ch[15:17]==(i.external_attr,local) and zraw[central+46:central+46+len(name)]==name,'complete central/header binding')
   begin=local+30+len(name);end=begin+i.compress_size;need(end<=foot[6],'complete compressed extent')
   d=zlib.decompressobj(-15);b=d.decompress(zraw[begin:end],w['bytes']+1)
   need(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==i.file_size==w['bytes'] and zlib.crc32(b)==i.CRC and z.read(i)==b and pin(b)=={k:w[k] for k in ('bytes','sha256','git_blob_sha')},'full DEFLATE/CRC/SHA/Git/EOF')
   new=put(out/'restored'/n,b,w['mode']);restored.append(dict(original=w,restored=new,original_physical_identity_inherited=False))
   local=end;central+=46+len(name);total+=len(b)
 need(local==foot[6] and central==len(zraw)-22 and total==93603090,'all local/central EOF and complete decoded bytes')
 by={r['name']:r for r in rows}
 def original(n):return read(out/'restored'/n,by[n])[0]
 report=parse(original('paired-e157-process-v1/result/REPORT.json'));terminal=parse(original('paired-e157-process-v1/TERMINAL.json'))
 need(report['status']=='PASS_COMPLETE_PAIRED_DISP8_OBJECT_AND_IMAGE_RELATION_ONLY' and terminal['worker_report']==pin(original('paired-e157-process-v1/result/REPORT.json')),'complete report role')
 need(terminal['exit_code']==0 and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True and terminal['reaped'] is True and terminal['retry_count']==0,'actual original terminal')
 need(terminal['limits']==dict(AS=4294967296,CPU=None,cleanup=15,nice=19,wall=600) and terminal['elapsed_seconds']<=600,'original actual resource scope')
 for role in ('stdout','stderr'):need(pin(original('paired-e157-process-v1/'+role+'.original.log'))==terminal[role],'entire original pipes')
 need(pin(original('paired-e157-process-v1/REQUEST.json'))==terminal['request'],'entire request role')
 for n,key in [('COMPLETE_INSTRUCTION_RELATION.jsonl.gz','complete_proof'),('COMPLETE_ALL64_FUNCTION_RELATIONS.json','full_function_relations'),('COMPLETE_LINKED_IMAGES.json','full_linked_image_relations')]:
  need(pin(original('paired-e157-process-v1/result/'+n))==report[key],'whole large proof role')
 proof=out/'restored/paired-e157-process-v1/result/COMPLETE_INSTRUCTION_RELATION.jsonl.gz';d=zlib.decompressobj(31);h=hashlib.sha256();extent=lines=0;last=b''
 with proof.open('rb') as f:
  while True:
   q=f.read(65536)
   if not q:break
   need(not d.eof,'one gzip stream')
   while q:
    b=d.decompress(q,65536);q=d.unconsumed_tail;extent+=len(b);lines+=b.count(b'\n');h.update(b)
    if b:last=b[-1:]
    need(extent<=342949551 and not d.unused_data,'decoded cap and no trailing')
  b=d.flush();extent+=len(b);lines+=b.count(b'\n');h.update(b)
  if b:last=b[-1:]
 need(d.eof and not d.unused_data and not d.unconsumed_tail and extent==342949551 and lines==2644487 and last==b'\n' and h.hexdigest()=='d14f17b927f825e2c64da782776617df96071762b9ca23dee5f653d703a83d85','full gzip CRC32/ISIZE/EOF and decoded entire hash')
 need(report['proof_decoded']==dict(decoded_bytes=extent,decoded_sha256=h.hexdigest(),lines=lines)==t['original_decoded_proof'],'full decoded proof role')
 for r in allparts:need(read(r['path'],r['content'])[1]==r,'all original part versions unchanged')
 need(read(a.transport/'TRANSPORT.json',TRANSPORT)[1]==tr and read(a.transport/'MANIFEST.json',MANIFEST)[1]==mrr,'all original metadata unchanged')
 result=dict(schema='heptatorch.disp8-paired-originals.independent-complete-inverse.v1',status='PASS_ALL205_PARTS_ALL33_MEMBERS_AND_COMPLETE342949551_BYTE_PROOF',transport=tr,manifest=mrr,new_archive=zr,all_parts=allparts,all_members=restored,all_CRC_SHA256_GitSHA_DEFLATE_EOF_modes=True,full_gzip_CRC32_ISIZE_single_stream_EOF=True,raw_JSON_and64bit_ns_bytes_preserved=True,original_paired_session=57668,original_request_pipes_terminal_rejoined=True,decoded_proof=report['proof_decoded'],counts=report['counts'],actual_CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=536870912,nice=19),original_code_or_native_or_model_executed=False,original_physical_identity_inherited=False,aggregate_cgroup_qualification=False,global_qualification=False)
 need(result['actual_CPU_seconds']<=60 and result['wall_seconds']<=90,'actual inverse budgets')
 rr=put(out/'REPORT.json',enc(result));signal.alarm(0);print(json.dumps(dict(status=result['status'],report=rr['content'],CPU_seconds=result['actual_CPU_seconds'],wall_seconds=result['wall_seconds']),sort_keys=True),flush=True)
if __name__=='__main__':main()
