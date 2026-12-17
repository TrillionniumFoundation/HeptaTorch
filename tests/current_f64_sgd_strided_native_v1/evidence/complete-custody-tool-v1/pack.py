#!/usr/bin/env python3
"""Bounded, complete-file custody for explicit completed task roots; no numerical qualification."""
import argparse,gzip,hashlib,io,json,os,stat,tarfile,time,traceback
from pathlib import Path

CHUNK=262144
RESERVE=2*1024**3
ARCHIVE_CAP=1024**3
LAST=0.0
SAMPLES=[]
OUT=None

def need(ok,label):
 if not ok:raise RuntimeError(label)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 return dict(bytes=len(raw),sha256=digest(raw))
def resource(force=False):
 global LAST
 now=time.monotonic()
 if not force and now-LAST<2:return
 LAST=now
 info={k:int(v.split()[0])*1024 for k,v in (line.split(":",1) for line in Path("/proc/meminfo").read_text().splitlines())}
 sv=os.statvfs(OUT);free=sv.f_bavail*sv.f_frsize
 used=sum(p.stat().st_size for p in OUT.iterdir() if p.is_file())
 need(free>=RESERVE and info["MemAvailable"]>=RESERVE,"original 2 GiB disk and memory reserves")
 need(used<=ARCHIVE_CAP,"explicit 1 GiB complete checkpoint output cap")
 SAMPLES.append(dict(elapsed_seconds=now-START,disk_free_bytes=free,memory_available_bytes=info["MemAvailable"],output_logical_bytes=used))
def actual(path):
 s=path.lstat()
 need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"one regular nonsymlink source file: "+str(path))
 return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mode=stat.S_IMODE(s.st_mode),mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def fullpin(path):
 before=actual(path);h=hashlib.sha256();size=0
 with path.open("rb") as f:
  while True:
   raw=f.read(CHUNK)
   if not raw:break
   h.update(raw);size+=len(raw);resource()
 need(actual(path)==before and size==before["bytes"],"whole unchanged file: "+str(path))
 return dict(**before,sha256=h.hexdigest())
def census(roots):
 result={}
 for root in roots:
  name=root["name"];base=Path(root["path"])
  need(name and "/" not in name and name not in (".",".."),"literal unique root name")
  need(base.is_absolute() and str(base).startswith("/tmp/HeptaTorch-") and base.is_dir() and not base.is_symlink(),"explicit task root only")
  for current,dirs,files in os.walk(base,followlinks=False):
   dirs.sort();files.sort()
   for d in dirs:need(stat.S_ISDIR((Path(current)/d).lstat().st_mode),"no symlink directories")
   for fn in files:
    path=Path(current)/fn;key=name+"/"+path.relative_to(base).as_posix()
    need(key not in result,"unique full capture name")
    result[key]=dict(actual_source_path=str(path),**fullpin(path))
 return result

class CheckedReader:
 def __init__(self,path,pin):
  self.path=path;self.pin=pin;self.f=path.open("rb");self.h=hashlib.sha256();self.size=0
 def read(self,size=-1):
  raw=self.f.read(size);self.h.update(raw);self.size+=len(raw);resource();return raw
 def close(self):
  self.f.close()
  need(self.size==self.pin["bytes"] and self.h.hexdigest()==self.pin["sha256"],"complete original bytes written to archive")
  need(actual(self.path)=={k:self.pin[k] for k in ("device","inode","bytes","mode","mtime_ns","ctime_ns")},"source physical identity unchanged during archive")

def main():
 global OUT,START
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--plan",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();START=time.monotonic();OUT=a.output.absolute();OUT.mkdir(parents=True,exist_ok=False)
 try:
  need(__debug__ and os.name=="posix","ordinary assertions and POSIX physical inputs")
  rawplan=a.plan.read_bytes();plan=json.loads(rawplan);roots=plan["roots"]
  need(plan["schema"]=="heptatorch.complete-task-custody-plan.v1" and roots and len({x["name"] for x in roots})==len(roots),"explicit full task custody plan")
  need(all(not OUT.is_relative_to(Path(x["path"])) and not Path(x["path"]).is_relative_to(OUT) for x in roots),"separate create-only archive root")
  resource(True)
  planpin=dict(bytes=len(rawplan),sha256=digest(rawplan))
  with (OUT/"plan.json").open("xb") as f:f.write(rawplan)
  before=census(roots)
  for root in roots:
   for key,pin in root["complete_terminal_files"].items():
    name=root["name"]+"/"+key
    need(name in before and {k:before[name][k] for k in ("bytes","sha256")}==pin,"full terminal identity before preservation")
  manifest=dict(schema="heptatorch.complete-task-custody-manifest.v1",roots=roots,files=before,
   original_absolute_paths_retained=True,no_restored_physical_Oracle_or_native_qualification_claimed=True)
  manifestpin=save(OUT/"manifest.json",manifest)
  archive=OUT/"complete.tar.gz"
  with archive.open("xb") as target:
   with gzip.GzipFile(fileobj=target,mode="wb",mtime=0) as gz:
    with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tar:
     for name,pin in sorted(before.items()):
      path=Path(pin["actual_source_path"]);reader=CheckedReader(path,pin)
      info=tarfile.TarInfo(name);info.size=pin["bytes"];info.mode=pin["mode"]
      info.mtime=pin["mtime_ns"]//1000000000;info.uid=info.gid=0;info.uname=info.gname=""
      info.pax_headers={"path":name,"heptatorch.sha256":pin["sha256"],"heptatorch.original_path":str(path),
       "heptatorch.mtime_ns":str(pin["mtime_ns"]),"heptatorch.ctime_ns":str(pin["ctime_ns"]),
       "heptatorch.device":str(pin["device"]),"heptatorch.inode":str(pin["inode"])}
      try:tar.addfile(info,reader)
      finally:reader.close()
      resource()
   target.flush();os.fsync(target.fileno())
  archivepin=fullpin(archive);seen=set();logical=0
  with gzip.open(archive,"rb") as source:
   with tarfile.open(fileobj=source,mode="r|") as tar:
    for info in tar:
     need(info.isfile() and info.name in before and info.name not in seen,"each complete declared regular PAX member exactly once")
     seen.add(info.name);pin=before[info.name]
     need(info.size==pin["bytes"] and info.mode==pin["mode"],"complete original byte length and POSIX mode")
     need(info.pax_headers=={"path":info.name,"heptatorch.sha256":pin["sha256"],"heptatorch.original_path":pin["actual_source_path"],
       "heptatorch.mtime_ns":str(pin["mtime_ns"]),"heptatorch.ctime_ns":str(pin["ctime_ns"]),
       "heptatorch.device":str(pin["device"]),"heptatorch.inode":str(pin["inode"])},"every original PAX physical record")
     stream=tar.extractfile(info);h=hashlib.sha256();count=0
     while True:
      raw=stream.read(CHUNK)
      if not raw:break
      h.update(raw);count+=len(raw);resource()
     need(count==pin["bytes"] and h.hexdigest()==pin["sha256"],"independent entire member SHA256")
     logical+=count
   tail=source.read();need(not any(tail),"complete gzip EOF with only original tar padding")
  need(seen==set(before),"complete captured-file census")
  after=census(roots);need(after==before,"all original file bytes, modes and physical identities unchanged")
  need(a.plan.read_bytes()==rawplan,"complete request plan unchanged");resource(True)
  report=dict(schema="heptatorch.complete-task-custody-readback.v1",status="PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_MEMBER_READBACK",
   plan=planpin,manifest=manifestpin,archive=archivepin,members=len(seen),logical_member_bytes=logical,
   all_source_inputs_unchanged=True,whole_archive_and_all_members_read=True,samples=SAMPLES,
   elapsed_seconds=time.monotonic()-START,native_executed=False,Torch_executed=False,
   Library_uploaded=False,Library_independent_readback=False)
  save(OUT/"report.json",report)
  print(json.dumps({k:report[k] for k in ("status","members","logical_member_bytes","archive","elapsed_seconds")}),flush=True)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL_CUSTODY_ATTEMPT_PRESERVED",traceback=traceback.format_exc(),samples=SAMPLES))
  raise
if __name__=="__main__":main()
