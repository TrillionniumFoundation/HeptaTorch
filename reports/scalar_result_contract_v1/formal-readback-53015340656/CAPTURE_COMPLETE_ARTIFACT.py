#!/usr/bin/env python3
"""Capture the entire fixed official readback artifact; execute no HIA/native/Torch."""
import binascii, hashlib, json, os, resource, signal, stat, sys, time, urllib.parse, urllib.request, zipfile
from pathlib import Path, PurePosixPath
ROOT=Path("/home/qq/HeptaTorch-work/r56-scalar-readback-53015340656-custody-v1")
SIZE=144870543
SHA="709c14c89e815b6cb21dae89c9f93251d318bbffe66c93e3012b4bc3d3aa32eb"
START=time.monotonic()
REPORT={"schema":"heptatorch.scalar.formal-readback-whole-artifact-capture.v1","run_id":53015340656,"job_id":164155012069,"artifact_id":18355874644,"head":"84080c3b85bf70be2fa73ae957f016853b077487","status":"STARTED","HIA_native_executed":False,"Torch_executed":False,"qualification_changed":False,"signed_storage_urls_saved":False}
def need(v,m):
 if not v:raise ValueError(m)
def jb(v):return (json.dumps(v,indent=2,sort_keys=True,ensure_ascii=True,allow_nan=False)+"\n").encode()
def put(p,b):
 p=ROOT/p;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def ver(p):
 s=p.stat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),"ordinary fixed archive")
 return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def checked_url():
 u=os.environ.pop("SCALAR_CUSTODY_DOWNLOAD_URL","")
 q=urllib.parse.urlsplit(u)
 need(q.scheme=="https" and q.hostname and q.hostname.endswith(".oaiusercontent.com") and "/files/" in q.path,"official connector artifact URL")
 return u
try:
 need(not ROOT.exists(),"fresh isolated custody root required")
 parent=ROOT.parent;v=os.statvfs(parent);free=v.f_bavail*v.f_frsize
 need(free>=402653184,"at least384MiB free before capture")
 ROOT.mkdir(mode=0o700)
 resource.setrlimit(resource.RLIMIT_CPU,(300,305))
 resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
 resource.setrlimit(resource.RLIMIT_FSIZE,(536870912,536870912))
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 signal.alarm(330)
 actual=Path("/proc/self/cmdline").read_bytes();argv=actual.rstrip(b"\0").split(b"\0")
 need(len(argv)>=2 and argv[-2]==b"-c","exact explicit Python-c source")
 REPORT["controller"]=put("CAPTURE_COMPLETE_ARTIFACT.py",argv[-1])
 put("ACTUAL_ARGV.bin",actual)
 REPORT["resource"]={"cpu_soft_seconds":300,"cpu_hard_seconds":305,"address_space_bytes":1073741824,"file_size_bytes":536870912,"core_bytes":0,"alarm_seconds":330,"nice":os.getpriority(os.PRIO_PROCESS,0),"aggregate_gate_claimed":False}
 put("RESOURCE.json",jb(REPORT["resource"]))
 REPORT["diagnostic_python"]={"version":sys.version,"executable":str(Path("/proc/self/exe").resolve())}
 temp=ROOT/"complete.zip.partial";digest=hashlib.sha256();count=0
 with urllib.request.urlopen(checked_url(),timeout=60) as r,temp.open("xb") as out:
  declared=r.headers.get("Content-Length")
  need(declared is None or int(declared)==SIZE,"entire official response length")
  while True:
   chunk=r.read(1048576)
   if not chunk:break
   count+=len(chunk);need(count<=SIZE,"official artifact expansion");digest.update(chunk);out.write(chunk)
  out.flush();os.fsync(out.fileno())
 need(count==SIZE and digest.hexdigest()==SHA,"entire official artifact digest")
 final=ROOT/"complete.zip";temp.rename(final)
 before=ver(final)
 REPORT["archive"]={"bytes":count,"sha256":digest.hexdigest(),"physical_version":before,"http_EOF":True}
 print(json.dumps({"status":"WHOLE_ARCHIVE_DOWNLOADED","bytes":count,"sha256":digest.hexdigest()}),flush=True)
 census=[];selected=[];selected_bytes=0;decoded=0
 with zipfile.ZipFile(final,"r") as z:
  infos=z.infolist();need(len(infos)<=200000,"bounded complete member population")
  names=set()
  for index,info in enumerate(infos):
   name=info.filename;p=PurePosixPath(name.rstrip("/"))
   need(name and not name.startswith("/") and "\\" not in name and ".." not in p.parts and str(p)==name.rstrip("/"),"normalized whole member name")
   need(name not in names,"unique complete member name");names.add(name)
   need(not (info.flag_bits&1),"unencrypted artifact member")
   need(not stat.S_ISLNK(info.external_attr>>16),"artifact member not symlink")
   decoded+=info.file_size;need(decoded<=8589934592,"bounded8GiB total decoded artifact")
   need(info.file_size<=1073741824,"bounded1GiB individual member")
   h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");crc=0;n=0
   base=p.name.lower()
   want=(not info.is_dir() and info.file_size<=2097152 and (any(t in base for t in ("report","resource","terminal","status","request","cgroup","receipt","result","summary")) or base in ("stdout","stderr","stdout.txt","stderr.txt","stage.stdout","stage.stderr","launcher.stdout","launcher.stderr")))
   want=want and selected_bytes+info.file_size<=16777216
   capture=bytearray() if want else None
   with z.open(info,"r") as f:
    while True:
     data=f.read(1048576)
     if not data:break
     n+=len(data);need(n<=info.file_size,"member stated size")
     h.update(data);g.update(data);crc=binascii.crc32(data,crc)
     if capture is not None:capture.extend(data)
   need(n==info.file_size and (crc&0xffffffff)==info.CRC,"whole member CRC size EOF")
   row={"index":index,"name":name,"bytes":n,"compressed_bytes":info.compress_size,"CRC32":format(info.CRC,"08x"),"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest(),"method":info.compress_type,"is_directory":info.is_dir(),"EOF":True}
   census.append(row)
   if capture is not None:
    relative="selected/"+name
    got=put(relative,bytes(capture));need(got["bytes"]==n and got["sha256"]==row["sha256"] and got["git_blob_sha"]==row["git_blob_sha"],"exact selected member")
    selected.append({"archive_name":name,"local_relative":relative,**got});selected_bytes+=n
   if (index+1)%200==0:print(json.dumps({"status":"COMPLETE_MEMBER_PROGRESS","members":index+1,"decoded_bytes":decoded}),flush=True)
 need(ver(final)==before,"archive physical version unchanged during every member read")
 REPORT["census"]=put("CENSUS.json",jb({"schema":"heptatorch.complete-fixed-zip-census.v1","archive":REPORT["archive"],"members":census,"member_count":len(census),"decoded_bytes":decoded,"all_member_crc_sha_gitsha_EOF":True}))
 REPORT["selected"]=put("SELECTED.json",jb({"files":selected,"bytes":selected_bytes,"selection_is_not_a_complete_capsule_claim":True}))
 REPORT.update(status="PASS_COMPLETE_OFFICIAL_ARTIFACT_CUSTODY_ONLY",members=len(census),decoded_bytes=decoded,all_member_crc_sha_gitsha_EOF=True,selected_members=len(selected),selected_bytes=selected_bytes,archive_still_present=True,final_physical_version=ver(final))
except BaseException as error:
 REPORT.update(status="FAIL",error={"type":type(error).__name__,"message":str(error) if isinstance(error,(ValueError,zipfile.BadZipFile)) else "Private exception text not persisted; no success or artifact completeness claimed."})
finally:
 REPORT["elapsed_seconds"]=time.monotonic()-START
 REPORT["maxrss_kib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 if ROOT.exists():
  path=ROOT/"REPORT.json"
  if not path.exists():put("REPORT.json",jb(REPORT))
 print(json.dumps(REPORT,sort_keys=True),flush=True)
sys.exit(0 if REPORT["status"]=="PASS_COMPLETE_OFFICIAL_ARTIFACT_CUSTODY_ONLY" else 1)
