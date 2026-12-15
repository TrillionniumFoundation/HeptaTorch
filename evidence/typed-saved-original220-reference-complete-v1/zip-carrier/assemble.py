#!/usr/bin/env python3
"""Assemble six fully fetched immutable UTF8 carriers into the exact original raw220 ZIP."""
from pathlib import Path
import argparse,base64,hashlib,json,os,stat
CHUNKS=[{"index":0,"offset":0,"encoding":"ASCII base64 segment","bytes":700000,"sha256":"d417b969e3410d2c786f66a68f729066e9e2134048eacead6fb0b6c5250c9e9e","git_blob_sha1":"5dc12d5fe686c6adb6d928a3749bbee4bd50a9f1"},{"index":1,"offset":700000,"encoding":"ASCII base64 segment","bytes":700000,"sha256":"0c30a9cf8263452334d742f809c7e4b48e678258dd4cc9c3e469e69998c05dae","git_blob_sha1":"474f6777d9d4b686fe3038bffd1baee8ece4a076"},{"index":2,"offset":1400000,"encoding":"ASCII base64 segment","bytes":700000,"sha256":"fe3e1e2d26ccb647909e3a8c60b45f8943f6adf778edc112dc08d40f0089b9e2","git_blob_sha1":"1713496318f17974c58f0a424995130f89eb9f84"},{"index":3,"offset":2100000,"encoding":"ASCII base64 segment","bytes":700000,"sha256":"7fe8ae5d9475e30a00ed513bb6d0753b4f35d762dfdc56865006fd482c1f652f","git_blob_sha1":"24709614e7843c74e5f02b74f95f933aecb67189"},{"index":4,"offset":2800000,"encoding":"ASCII base64 segment","bytes":700000,"sha256":"027c5e3e0008c56abbe225a818e314f3c4b986c63939bafe97e5c1c0f9d06b44","git_blob_sha1":"bd2b497f72fd5dafcb6e1999de3f8608eaefe7fe"},{"index":5,"offset":3500000,"encoding":"ASCII base64 segment","bytes":605908,"sha256":"c9c77ae60d4fc5fea2351773ed452e979a79e94b58438ef988bffb069c63eb27","git_blob_sha1":"6fe430a7bdd439bf0559af6176d6207f32b4c49b"}]
ZIP={"bytes":3079431,"sha256":"0b5fe4d717a2eeb6ccd23d2c7d67309d96ea496d5dffd4964f07c7d7069ecd68","git_blob_sha1":"1e3374a3ff1cb93c004cc1dfeee36996a4939fbe"}
B64={"bytes":4105908,"sha256":"9f1a62c2efc170994595f85eb59bc686b37a73c583b04037ea4a7577af78825e","git_blob_sha1":"45a3a74377a85d28cf2ce1ce71cf0a9de6de6106"}
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def signature(st):
 return (st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--parts',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert not a.output.exists() and not a.output.is_symlink()
 parts=[];offset=0
 for row in CHUNKS:
  f=a.parts/('part-%02d.txt'%row['index']);st=f.lstat()
  assert stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not f.is_symlink()
  with f.open('rb')as stream:
   assert signature(os.fstat(stream.fileno()))==signature(st)
   raw=stream.read()
   assert signature(os.fstat(stream.fileno()))==signature(st)
  assert signature(f.lstat())==signature(st)and pin(raw)=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')}
  assert offset==row['offset'];offset+=len(raw);parts.append(raw)
 raw=b''.join(parts);assert pin(raw)==B64
 decoded=base64.b64decode(raw,validate=True);assert pin(decoded)==ZIP and base64.b64encode(decoded)==raw
 fd=os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as stream:stream.write(decoded)
 assert a.output.read_bytes()==decoded
 print(json.dumps(dict(status='PASS_EXACT_ORIGINAL_ZIP_ASSEMBLY',zip=ZIP,carrier=B64,chunks=len(CHUNKS)),sort_keys=True))
if __name__=='__main__':main()
