import hashlib,json,lzma,os,pathlib,resource,signal,stat,sys,time,traceback
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
signal.alarm(45)
S=pathlib.Path("/home/qq/HeptaTorch-work/r47-c190-reference-observations-368c0c1.xz")
D=pathlib.Path("/home/qq/HeptaTorch-work/r46-rankn-cast-autograd-cast-v1/reference-v1/OBSERVATIONS.json")
P=pathlib.Path("/home/qq/HeptaTorch-work/r47-c190-reference-observations-recovery-v1")
want={"bytes":93185648,"sha256":"368c0c101d2cf1b056f5177c553cec87ffcc7a3ff94d0e6313f8768a435bb51f"}
compressed={"bytes":599596,"sha256":"8bf77dad0418e06d4457d4a4bfe92950e366c1c7ed06bce31d152aae6f2adafb"}
def physical(s):return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
def safe(p):
 assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
def hash_file(p):
 safe(p);h=hashlib.sha256();n=0
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  while b:=f.read(1048576):h.update(b);n+=len(b)
  assert physical(a)==physical(os.fstat(f.fileno()))==physical(p.stat())
 return {"bytes":n,"sha256":h.hexdigest()}
def put(p,o):
 b=(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
safe(P);P.mkdir(exist_ok=False)
r={"schema":"r47.exact-reference-observations-restore.v1","status":"STARTED","pid":os.getpid(),"uid":os.getuid(),"source":str(S),"destination":str(D),"fixed_archive_commit":"f82aa76dbcbfdd6710103c654fc86021c101d226","native_executed":False,"Torch_executed":False,"started_time_ns":time.time_ns()}
try:
 assert hash_file(S)==compressed
 raw=S.read_bytes();assert len(raw)==compressed["bytes"]and hashlib.sha256(raw).hexdigest()==compressed["sha256"]
 safe(D);assert D.parent.is_dir()
 r["compressed_input"]=compressed;r["destination_preexisting"]=D.exists()
 if D.exists():
  assert hash_file(D)==want
  r["created"]=False
 else:
  T=P/"OBSERVATIONS.staged.json"
  decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=134217728)
  h=hashlib.sha256();n=0;feed=raw
  with T.open("xb")as f:
   while True:
    chunk=decoder.decompress(feed,max_length=1048576);feed=b""
    n+=len(chunk);assert n<=want["bytes"];h.update(chunk);f.write(chunk)
    if decoder.eof:break
    assert not decoder.needs_input
   assert not decoder.unused_data and n==want["bytes"]and h.hexdigest()==want["sha256"]
   f.flush();os.fsync(f.fileno())
  assert hash_file(T)==want
  safe(D);assert not D.exists()
  parent_fd=os.open(D.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  try:
   assert os.fstat(parent_fd).st_ino==D.parent.stat().st_ino
   os.link(str(T),D.name,dst_dir_fd=parent_fd,follow_symlinks=False)
   T.unlink();os.fsync(parent_fd)
  finally:os.close(parent_fd)
  r["created"]=True
 assert hash_file(D)==want
 r.update(status="PASS_EXACT_ORIGINAL_REFERENCE_RESTORED",restored=want,full_post_publication_read=True,final_nlink=D.stat().st_nlink,single_xz_stream=True,finished_time_ns=time.time_ns())
 rp=put(P/"REPORT.json",r)
 print(json.dumps({"status":r["status"],"report":rp,"restored":dict(path=str(D),**want),"created":r["created"]},sort_keys=True),flush=True)
except BaseException as e:
 r.update(status="FAIL_REFERENCE_RESTORE",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),finished_time_ns=time.time_ns())
 rp=put(P/"FAILURE.json",r);print(json.dumps({"status":r["status"],"report":rp},sort_keys=True),flush=True);raise
