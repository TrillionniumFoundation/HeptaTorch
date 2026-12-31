#!/usr/bin/env python3
"""Preserve every byte of both completed actual reader processes."""
import argparse,base64,hashlib,json,os,stat,zipfile
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=p.read_bytes();z=p.lstat();fields=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns');assert tuple(getattr(a,k)for k in fields)==tuple(getattr(z,k)for k in fields)and len(b)==a.st_size;return b
def save(p,v):
 b=(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists();a.output.mkdir();archive=a.output/'COMPLETE_READER_ATTEMPTS.zip';rows=[]
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for path in sorted((a.root/'actual').rglob('*')):
   if path.is_file():b=read(path);name=path.relative_to(a.root).as_posix();z.writestr(name,b);rows.append({'path':name,**pin(b),'git_blob_sha':git(b)})
 b=read(archive);assert len(b)<=12582912
 with zipfile.ZipFile(archive)as z:
  assert len(z.infolist())==len(rows)==len({i.filename for i in z.infolist()})
  for i,r in zip(z.infolist(),rows):
   v=z.read(i);assert i.filename==r['path']and len(v)==i.file_size and pin(v)=={k:r[k]for k in('bytes','sha256')}and git(v)==r['git_blob_sha'];r.update(CRC32=i.CRC,compressed_bytes=i.compress_size)
 save(a.output/'COMPLETE_READER_ATTEMPTS_CENSUS.json',{'archive':pin(b),'members':rows,'member_count':len(rows),'decoded_bytes':sum(x['bytes']for x in rows),'every_member_CRC_SHA256_GitSHA_EOF':True,'parent_actual_capsule':{'git_ledger':'8ea5d2dbd2bd99ea5275fa9d1b88105b86281026','bytes':5611449,'sha256':'6824e1852643c9632a4c8666c6cfdb4d117e80810709f885d42d5fc4ce8140f2'},'parent_real_failure_preserved':True,'native_executed':False,'runtime_qualified':False})
 parts=[]
 for number,offset in enumerate(range(0,len(b),196608)):
  v=b[offset:offset+196608];name='part%03d.json'%number;save(a.output/name,{'schema':'heptatorch.complete-original-bytes.base64-transport.v1','archive':pin(b),'offset':offset,'decoded':pin(v),'decoded_git_blob_sha':git(v),'base64':base64.b64encode(v).decode()});r=read(a.output/name);parts.append({'path':name,**pin(r),'git_blob_sha':git(r),'offset':offset,'decoded_bytes':len(v)})
 assert b''.join(base64.b64decode(json.loads(read(a.output/r['path']))['base64'],validate=True)for r in parts)==b;save(a.output/'PARTS.json',{'archive':pin(b),'parts':parts,'whole_inverse_equal':True});print(json.dumps({'archive':pin(b),'members':len(rows),'parts':len(parts)}))
if __name__=='__main__':main()
