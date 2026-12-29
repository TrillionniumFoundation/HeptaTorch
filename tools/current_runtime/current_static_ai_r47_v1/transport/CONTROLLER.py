import os,stat,hashlib,base64,json,resource,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
signal.alarm(30)
source="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-static-profile-actual-v2/complete-static/COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib"
expected={"bytes":9862257,"sha256":"ddc87c50cdd3a557185684c8e6376657907cec4ac42b467c92df097849d971f4"}
out=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/physical-static-v2-transfer-parts-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 path=Path(path)
 for parent in [path.parent,*path.parents]:
  if stat.S_ISLNK(parent.lstat().st_mode):raise ValueError("symlink component")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  a=os.fstat(fd)
  if not stat.S_ISREG(a.st_mode) or a.st_nlink!=1:raise ValueError("ordinary independent file")
  chunks=[]
  while True:
   c=os.read(fd,1048576)
   if not c:break
   chunks.append(c)
  data=b"".join(chunks);b=os.fstat(fd);c=os.stat(path,follow_symlinks=False)
  fields=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
  if any(getattr(a,k)!=getattr(b,k) or getattr(a,k)!=getattr(c,k) for k in fields):raise ValueError("changed input")
  if len(data)!=a.st_size:raise ValueError("complete read")
  return data
 finally:os.close(fd)
def put(path,b):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
 try:
  remaining=memoryview(b)
  while remaining:
   n=os.write(fd,remaining)
   if n<=0:raise ValueError("short write")
   remaining=remaining[n:]
  os.fsync(fd)
 finally:os.close(fd)
 if read(path)!=b:raise ValueError("whole output readback")
 return dict(path=str(path),**pin(b))
raw=read(source)
if pin(raw)!=expected:raise ValueError("complete pinned physical artifact")
out.mkdir(exist_ok=False)
rows=[];restored=[]
for index,start in enumerate(range(0,len(raw),48000)):
 chunk=raw[start:start+48000];encoded=base64.b64encode(chunk)
 entry=put(out/("part-%04d.b64"%index),encoded)
 if len(encoded)>64000 or base64.b64decode(read(entry["path"]),validate=True)!=chunk:raise ValueError("exact base64 roundtrip")
 rows.append(dict(index=index,offset=start,raw=pin(chunk),encoded=entry))
 restored.append(base64.b64decode(read(entry["path"]),validate=True))
if b"".join(restored)!=raw or read(source)!=raw:raise ValueError("whole transport reconstruction and original reread")
report=dict(schema="r47.static-physical-whole-base64-transport.v1",status="PASS_COMPLETE_TRANSPORT_ONLY",source=dict(path=source,**expected),parts=rows,part_count=len(rows),complete_raw_bytes=len(raw),source_unchanged=True,full_SOURCE_admission=None,structural_gate_executed=False,native_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
saved=put(out/"REPORT.json",report_raw)
fd=os.open(out,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
print(json.dumps(dict(status=report["status"],report=saved,parts=len(rows)),sort_keys=True),flush=True)
