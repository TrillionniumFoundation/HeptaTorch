#!/usr/bin/env python3
"""Whole-byte re-encoding of one verified task archive; no numerical execution."""
import gzip,hashlib,json,lzma,os,stat,tarfile,time,traceback
from pathlib import Path
BASE=Path("/tmp/HeptaTorch-current3151-strided56-complete-checkpoint-v1/capture")
OUT=Path("/tmp/HeptaTorch-current3151-strided56-complete-xz-v1")
PINS={"complete.tar.gz":(68904277,"518d98a14bffea6332932fd840100dd1f7d77724856581a96474682bb71a298d"),
 "manifest.json":(2472091,"ba1cb45a76dd5c06b8d4f133913c0c72576aa80ab067848aec26408ab77125d9"),
 "report.json":(20795,"bdfe68eca28846336e9972193f8b8b432220fa5abba2a9447a0df9e722f94902")}
CHUNK=262144
RESERVE=2*1024**3
CAP=1024**3
SAMPLES=[]
LAST=0.0
START=0.0
def need(ok,label):
 if not ok:raise ValueError(label)
def resource(force=False):
 global LAST
 now=time.monotonic()
 if not force and now-LAST<2:return
 LAST=now
 mem={k:int(v.split()[0])*1024 for k,v in (line.split(":",1) for line in Path("/proc/meminfo").read_text().splitlines())}
 fs=os.statvfs(OUT);free=fs.f_bavail*fs.f_frsize
 used=sum(p.stat().st_size for p in OUT.iterdir() if p.is_file())
 need(free>=RESERVE and mem["MemAvailable"]>=RESERVE,"unchanged explicit2GiB disk/memory reserves")
 need(used<=CAP,"explicit1GiB transport output cap")
 SAMPLES.append(dict(elapsed_seconds=now-START,disk_free_bytes=free,memory_available_bytes=mem["MemAvailable"],output_bytes=used))
def actual(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular nonsymlink one-link file")
 return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mode=stat.S_IMODE(s.st_mode),mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def fullpin(path):
 before=actual(path);h=hashlib.sha256();size=0
 with path.open("rb") as f:
  while True:
   b=f.read(CHUNK)
   if not b:break
   h.update(b);size+=len(b);resource()
 need(actual(path)==before and size==before["bytes"],"entire file physical identity unchanged")
 return dict(**before,sha256=h.hexdigest())
def save(path,value):
 b=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 with path.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
class TarHash:
 def __init__(self,stream):self.stream=stream;self.h=hashlib.sha256();self.size=0
 def read(self,size=-1):
  b=self.stream.read(size);self.h.update(b);self.size+=len(b);resource();need(self.size<=CAP,"bounded complete decompressed tar");return b
def main():
 global START
 START=time.monotonic();OUT.mkdir(parents=True,exist_ok=False)
 try:
  resource(True);before={n:fullpin(BASE/n) for n in PINS}
  for n,(size,sha) in PINS.items():need((before[n]["bytes"],before[n]["sha256"])==(size,sha),"whole frozen input "+n)
  manifest_raw=(BASE/"manifest.json").read_bytes();manifest=json.loads(manifest_raw);original=json.loads((BASE/"report.json").read_bytes())
  need(manifest["schema"]=="heptatorch.complete-task-custody-manifest.v1" and original["status"]=="PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_MEMBER_READBACK","original complete custody authority")
  need(original["members"]==5428 and original["logical_member_bytes"]==562275058,"entire original numeric/reference population")
  rows=manifest["files"];need(len(rows)==5428,"entire original file map")
  target=OUT/"complete.tar.xz";tarhash=hashlib.sha256();tarbytes=0
  with gzip.open(BASE/"complete.tar.gz","rb") as src,target.open("xb") as sink:
   with lzma.LZMAFile(sink,"wb",format=lzma.FORMAT_XZ,preset=6,check=lzma.CHECK_SHA256) as dst:
    while True:
     b=src.read(CHUNK)
     if not b:break
     tarbytes+=len(b);need(tarbytes<=CAP,"bounded original complete tar")
     tarhash.update(b);dst.write(b);resource()
   sink.flush();os.fsync(sink.fileno())
  seen=set();logical=0
  with lzma.open(target,"rb") as dec:
   stream=TarHash(dec)
   with tarfile.open(fileobj=stream,mode="r|") as tar:
    for info in tar:
     need(info.isfile() and info.name in rows and info.name not in seen,"exact declared regular PAX member once")
     row=rows[info.name];seen.add(info.name)
     need(info.size==row["bytes"] and info.mode==row["mode"],"whole original member size/mode")
     headers={"path":info.name,"heptatorch.sha256":row["sha256"],"heptatorch.original_path":row["actual_source_path"],
      "heptatorch.mtime_ns":str(row["mtime_ns"]),"heptatorch.ctime_ns":str(row["ctime_ns"]),
      "heptatorch.device":str(row["device"]),"heptatorch.inode":str(row["inode"])}
     need(info.pax_headers==headers,"every exact original physical PAX field")
     f=tar.extractfile(info);h=hashlib.sha256();size=0
     while True:
      b=f.read(CHUNK)
      if not b:break
      h.update(b);size+=len(b);resource()
     need((size,h.hexdigest())==(row["bytes"],row["sha256"]),"independent whole member content")
     logical+=size
   while True:
    b=stream.read(CHUNK)
    if not b:break
    need(not any(b),"complete original tar padding and XZ EOF")
   need(stream.size==tarbytes and stream.h.hexdigest()==tarhash.hexdigest(),"entire decompressed gzip and XZ byte streams identical")
  need(seen==set(rows) and logical==562275058,"all5428 full members")
  after={n:fullpin(BASE/n) for n in PINS};need(before==after,"all original compressed/source records unchanged")
  need((BASE/"manifest.json").read_bytes()==manifest_raw,"original manifest whole bytes unchanged")
  with (OUT/"manifest.json").open("xb") as f:f.write(manifest_raw);f.flush();os.fsync(f.fileno())
  archive=fullpin(target);resource(True)
  report=dict(schema="heptatorch.complete-task-custody-xz.v1",status="PASS_COMPLETE_TAR_BYTE_EQUIVALENCE_AND_ALL_MEMBERS",
   original_inputs=before,xz_archive=archive,tar=dict(bytes=tarbytes,sha256=tarhash.hexdigest()),
   members=len(seen),logical_member_bytes=logical,manifest=dict(bytes=len(manifest_raw),sha256=hashlib.sha256(manifest_raw).hexdigest()),
   all_original_inputs_unchanged=True,all_members_independently_read=True,compression="XZ preset6 CHECK_SHA256",
   new_native_executed=False,new_Torch_executed=False,new_numerical_qualification=False,
   Library_uploaded=False,Library_independent_readback=False,elapsed_seconds=time.monotonic()-START,samples=SAMPLES)
  save(OUT/"report.json",report)
  print(json.dumps({k:report[k] for k in ("status","xz_archive","tar","members","logical_member_bytes","elapsed_seconds")}),flush=True)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAILED_TRANSPORT_COPY_OR_READBACK",traceback=traceback.format_exc(),samples=SAMPLES))
  raise
if __name__=="__main__":main()
