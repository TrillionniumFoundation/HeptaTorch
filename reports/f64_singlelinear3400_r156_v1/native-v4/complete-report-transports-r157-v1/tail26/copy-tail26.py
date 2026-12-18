import os,stat,hashlib,json,base64
P="/data/heptatorch-ng6-singlelinear160-v4-complete-transport-r156-v1/pure.json.gz"
V="2067:3670747:1719475:1797622992907482642:1797622992907482642"
W="37d2ebd169f56cf9bdcc95764a5da327dff0b381deb920d9c207ccc529c7a3fa"
N=1719475
O=1703936
F=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
def version(s):
 return ":".join(str(getattr(s,k)) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
fd=os.open(P,os.O_RDONLY|os.O_NOFOLLOW)
try:
 a=os.fstat(fd)
 assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and a.st_size==N and version(a)==V
 h=hashlib.sha256();total=0
 while True:
  b=os.read(fd,65536)
  if not b:break
  total+=len(b);h.update(b)
 assert total==N and h.hexdigest()==W
 piece=os.pread(fd,N-O+1,O)
 assert len(piece)==N-O==15539 and os.pread(fd,1,N)==b""
 z=os.fstat(fd)
 assert all(getattr(a,k)==getattr(z,k) for k in F)
 row=dict(schema="heptatorch.completed-pure160.final-fragment-readonly.r158.v1",status="PASS_COMPLETE_FIXED_GZIP_AND_FINAL_FRAGMENT",path=P,size=N,version=V,whole_sha256=W,offset=O,next_offset=N,eof=True,chunk_sha256=hashlib.sha256(piece).hexdigest(),data_base64=base64.b64encode(piece).decode("ascii"),file_fields=list(F),identity_before=[getattr(a,k) for k in F],identity_after=[getattr(z,k) for k in F],native_Torch_or_observer_executed=False)
 print(json.dumps(row,sort_keys=True,separators=(",",":")))
finally:
 os.close(fd)
