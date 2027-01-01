#!/usr/bin/env python3
import hashlib,json,os,pathlib,resource,signal,stat,sys,time,zipfile,zlib
START=time.monotonic()
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(15);os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)))
ROOT=pathlib.Path('/workspace/library-files/heptatorch-execution-cp175/precision/native-nandce-local-v2')
OUT=pathlib.Path('/workspace/library-files/heptatorch-execution-cp175/precision/native-local-capture-v1')
def need(ok,msg):
 if not ok: raise AssertionError(msg)
def ident(b):
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular file only')
 return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
need(ROOT.is_dir() and not ROOT.is_symlink(),'fixed source directory')
need(not OUT.exists(),'capture identity must be fresh');OUT.mkdir()
paths=sorted(ROOT.rglob('*'));files=[];names=set()
for p in paths:
 need(not p.is_symlink(),'no symlink')
 if p.is_dir():continue
 n=p.relative_to(ROOT).as_posix();need(n not in names and n and not n.startswith('/') and '..' not in pathlib.PurePosixPath(n).parts,'canonical unique member')
 names.add(n);files.append((n,p,physical(p)))
need(len(files)==25,'exact 25 actual native outputs')
need(sum(s['size'] for _,_,s in files)<16777216,'read cap before allocation')
rows=[];zip_path=OUT/'complete.zip'
with zipfile.ZipFile(zip_path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9,strict_timestamps=True) as z:
 for name,p,before in files:
  with p.open('rb') as f:
   body=f.read(before['size']+1);need(f.read(1)==b'','source EOF')
  after=physical(p);need(before==after and len(body)==before['size'],'source physical identity changed')
  info=zipfile.ZipInfo(name,(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(stat.S_IFREG|0o644)<<16
  z.writestr(info,body,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
  rows.append({'path':name,**ident(body),'crc32':zlib.crc32(body)&0xffffffff,'source_before':before,'source_after':after,'source_EOF':True})
need(zip_path.stat().st_size<8388608,'archive cap')
whole=zip_path.read_bytes();zi=ident(whole)
with zipfile.ZipFile(zip_path,'r') as z:
 infos=z.infolist();need(len(infos)==25 and [i.filename for i in infos]==[r['path'] for r in rows],'exact archive members and order')
 need(z.start_dir>=0,'central directory present')
 for info,row in zip(infos,rows):
  with z.open(info,'r') as f:
   body=f.read(row['bytes']+1);need(f.read(1)==b'','member EOF')
  need(ident(body)=={k:row[k] for k in ('bytes','sha256','git_blob_sha')},'complete archive body identity')
  need(info.CRC==row['crc32'] and info.file_size==row['bytes'],'member CRC and size')
 need(z.testzip() is None,'complete ZIP CRC')
for _,p,before in files:need(physical(p)==before,'final source identities')
report={'schema':'heptatorch.sgd.final96.local_native.complete_custody.v1','status':'PASS_ALL_25_ORIGINAL_FILES_AND_COMPLETE_ZIP_READBACK','original_native_rerun':False,'compiler_executed':False,'linker_executed':False,'VM_executed':False,'Torch_executed':False,'qualification_granted':False,'source_root':str(ROOT),'archive':zi,'members':rows,'decoded_bytes':sum(r['bytes'] for r in rows),'complete_CRC_SHA256_GitSHA_EOF':True,'observed_resources':{'CPU':resource.getrlimit(resource.RLIMIT_CPU),'AS':resource.getrlimit(resource.RLIMIT_AS),'nice':os.getpriority(os.PRIO_PROCESS,0)},'elapsed_seconds':time.monotonic()-START}
rb=enc(report);(OUT/'CENSUS.json').write_bytes(rb)
parts=[];partdir=OUT/'parts';partdir.mkdir()
for offset in range(0,len(whole),49152):
 body=whole[offset:offset+49152];n='part-%03d.bin'%(offset//49152);(partdir/n).write_bytes(body);parts.append({'name':n,'offset':offset,**ident(body),'EOF':offset+len(body)==len(whole)})
index={'schema':'heptatorch.whole_zip.fixed_parts.v1','archive':zi,'census':ident(rb),'parts':parts,'part_bytes':49152,'complete':True}
(OUT/'INDEX.json').write_bytes(enc(index));signal.alarm(0)
print(json.dumps({'status':report['status'],'archive':zi,'census':ident(rb),'members':len(rows),'decoded_bytes':report['decoded_bytes'],'parts':len(parts),'elapsed_seconds':report['elapsed_seconds']},sort_keys=True),flush=True)
