#!/usr/bin/env python3
import base64,hashlib,io,json,os,resource,signal,stat,tarfile,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-archive-recovery-v4")
OUT=ROOT/"original13-recovered-v2";OUT.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def fields(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
reads=[]
def read(path,expected=None,expected_git=None):
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=fields(os.fstat(fd));need(stat.S_ISREG(before["mode"]),"ordinary input");a=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   a.append(b)
  after=fields(os.fstat(fd));need(before==after==fields(os.lstat(path)),"complete unchanged nine fields")
 finally:os.close(fd)
 raw=b"".join(a);need(len(raw)==before["size"],"whole read EOF")
 if expected is not None:need(pin(raw)==expected,"whole expected byte pin")
 if expected_git is not None:need(git(raw)==expected_git,"whole Git byte identity")
 reads.append(dict(path=str(path),**pin(raw),git_blob_sha=git(raw),before=before,after=after));return raw
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b)
 need(path.read_bytes()==b,"complete output readback")
 return dict(path=str(path),**pin(b),git_blob_sha=git(b))
start=time.monotonic();report=dict(schema="heptatorch.source147.original13-complete-local-recovery.v2",status="FAILED",SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=False,resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824))
try:
 basis=parse(read(ROOT/"ORIGINAL13_WHOLE_BUNDLE_REPORT.json",dict(bytes=18968,sha256="f90ed1a84514fd8b851ef2556612640cbb45546a5a7039a51f22337cf13bf467"),"a2ab44c9e097d2a2d35fe0bf3090950c53b03bcb"))
 compressed=bytearray();partrows=[]
 need(len(basis["parts"])==13 and len(basis["members"])==88,"entire original13/88")
 for i,p in enumerate(basis["parts"]):
  e=parse(read(ROOT/"original13-envelopes"/("PART%03d.json"%i),expected_git=p["git_blob_sha"]))
  need(e["schema"]=="heptatorch.exact-binary-part.v1"and e["encoding"]=="base64"and e["part"]==i and e["offset"]==p["offset"]==len(compressed),"original part identity/order/offset")
  b=base64.b64decode(e["data_base64"],validate=True);need(base64.b64encode(b).decode()==e["data_base64"],"canonical complete base64")
  need(pin(b)=={k:p[k]for k in("bytes","sha256")}=={k:e["source"][k]for k in("bytes","sha256")},"complete part identity")
  compressed.extend(b);partrows.append(dict(part=i,**pin(b),source=e["source"],offset=e["offset"]))
 need(pin(compressed)==basis["compressed"],"complete original compressed byte identity")
 z=zlib.decompressobj();raw=z.decompress(compressed,basis["decoded"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==basis["decoded"],"one complete zlib stream and full TAR identity")
 expected={x["name"]:{k:x[k]for k in("bytes","sha256")}for x in basis["members"]};need(len(expected)==88,"unique original88")
 members=[];seen=set();last=0
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as tar:
  for m in tar:
   p=Path(m.name);need(m.isfile()and not m.pax_headers and m.name in expected and m.name not in seen and not p.is_absolute()and all(x not in("..",".","")for x in p.parts),"complete ordinary unique safe member")
   seen.add(m.name);f=tar.extractfile(m);b=f.read();need(f.read()==b""and pin(b)==expected[m.name]and len(b)==m.size,"complete original TAR member EOF and pin")
   row=put(OUT/"members"/m.name,b);row.update(name=m.name,tar_header_offset=m.offset,tar_data_offset=m.offset_data,mode=m.mode,uid=m.uid,gid=m.gid);members.append(row);last=max(last,m.offset_data+((m.size+511)//512)*512)
 need(seen==set(expected)and len(raw)-last>=1024 and not any(raw[last:]),"all original88 members and exact zero TAR EOF")
 report.update(status="PASS",parts=partrows,compressed=basis["compressed"],decoded=basis["decoded"],members=members,member_count=88,member_bytes=sum(x["bytes"]for x in members),strict_original_transport_and_all88_complete=True)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e))
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(reads=reads,elapsed_seconds=time.monotonic()-start,user_cpu_seconds=u.ru_utime,system_cpu_seconds=u.ru_stime,maximum_rss_kib=u.ru_maxrss);put(OUT/"REPORT.json",enc(report))
print(json.dumps({k:report.get(k)for k in("status","error","elapsed_seconds","maximum_rss_kib","member_count","member_bytes")},sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS"else 1)
