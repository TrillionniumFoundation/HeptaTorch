#!/usr/bin/env python3
"""Restore the exact original failed defaultdtype16 execution. No application execution."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def same(b,w):
 q=pin(b);need(all(q[k]==w[k]for k in('bytes','sha256','git_blob_sha')),'whole content pin');return q
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
p=argparse.ArgumentParser();p.add_argument('--carrier',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
raw=a.carrier.read_bytes();same(raw,{"bytes":2892,"sha256":"d3f15c9ab04e0ea944fbcbd4e7a43f2a1c85dd2d435c63eb050c82332db38e37","git_blob_sha":"1913583352bbc40064936bc2b1df3ed852c39048"});c=json.loads(raw);root=a.carrier.parent
ix=(root/c['index']['file']).read_bytes();same(ix,c['index']['content']);index=json.loads(ix)
parts=[];at=0
for part in c['parts']:
 name=PurePosixPath(part['path']);need(not name.is_absolute()and'..'not in name.parts,'safe part name')
 b=(root/name).read_bytes();same(b,part['content']);need(b.endswith(b'\n')and b.count(b'\n')==1,'exact base64 text')
 d=base64.b64decode(b[:-1],validate=True);same(d,part['decoded']);need(part['offset']==at,'ordered exact part join');parts.append(d);at+=len(d)
whole=b''.join(parts);same(whole,c['archive']);need(c['archive']==index['archive'],'index/archive pin')
need(not a.output.exists(),'new independent output');a.output.mkdir(parents=True,exist_ok=False);restored=[]
with zipfile.ZipFile(io.BytesIO(whole))as z:
 infos=z.infolist();need(len(infos)==c['members']==index['member_count']and len({x.filename for x in infos})==len(infos),'all unique members')
 for row,info in zip(index['members'],infos):
  name=PurePosixPath(row['path']);need(not name.is_absolute()and'..'not in name.parts and info.filename=='originals/'+str(name),'safe original name')
  need(info.file_size==row['content']['bytes']and info.compress_type==8,'exact original extent and method')
  b=z.read(info);same(b,row['content']);need(zlib.crc32(b)&0xffffffff==info.CRC,'whole CRC')
  h=struct.unpack_from('<IHHHHHIIIHH',whole,info.header_offset);need(h[0]==0x04034b50 and h[3]==8,'whole local header')
  start=info.header_offset+30+h[-2]+h[-1];d=zlib.decompressobj(-15);rebuilt=d.decompress(whole[start:start+info.compress_size])+d.flush()
  need(d.eof and not d.unused_data and not d.unconsumed_tail and rebuilt==b,'whole raw DEFLATE inverse')
  target=a.output/'originals'/Path(*name.parts);target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:need(f.write(b)==len(b),'whole write')
  os.chmod(target,row['mode']);os.utime(target,ns=(int(row['mtime_ns']),int(row['mtime_ns'])))
  same(target.read_bytes(),row['content']);st=target.stat();need(stat.S_IMODE(st.st_mode)==row['mode']and str(st.st_mtime_ns)==row['mtime_ns'],'restored original mode/time')
  restored.append(dict(path=row['path'],content=row['content'],new_physical_decimal_strings=[str(getattr(st,k))for k in('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')]))
need(sum(x['content']['bytes']for x in restored)==c['expanded_bytes'],'complete expanded population')
report=dict(schema='heptatorch.defaultdtype16.original-failure-custody.restore.v1',status='PASS_COMPLETE_ORIGINAL_BYTES_RESTORED',original_application_status='FAIL',archive=c['archive'],members=restored,physical_identity_inherited=False,new_native_execution=False,new_model_execution=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
with(a.output/'RESTORE_REPORT.json').open('xb')as f:need(f.write(raw)==len(raw),'whole report')
print(json.dumps(dict(status=report['status'],members=len(restored),original_application_status='FAIL',report=pin(raw))))
