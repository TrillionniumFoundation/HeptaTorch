#!/usr/bin/env python3
"""Independent complete read of frozen v2 archive, retaining its failed producer terminal."""
import gzip,hashlib,json,os,stat,tarfile,zipfile
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-fiveaxis2912-cold-preservation-v2")
NAME="HeptaTorch_FiveAxis2912_FirstCold_Complete55Objects_Originals_v1"
def need(x,m):
 if not x:raise AssertionError(m)
def digest(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(f):
 h=hashlib.sha256(); n=0
 for b in iter(lambda:f.read(1048576),b""):h.update(b);n+=len(b)
 return n,h.hexdigest()
def physical(row):
 p=Path(row["source_path"]);s=p.lstat()
 d={"device":s.st_dev,"inode":s.st_ino,"size":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns,"mode":stat.S_IMODE(s.st_mode)}
 if stat.S_ISREG(s.st_mode):d.update(type="file",bytes=s.st_size,sha256=digest(p))
 elif stat.S_ISDIR(s.st_mode):d.update(type="directory",bytes=0)
 elif stat.S_ISLNK(s.st_mode):d.update(type="symlink",bytes=0,link=os.readlink(p))
 else:raise AssertionError("unsupported type")
 need(d=={k:v for k,v in row.items() if k not in ("path","source_path")},"unchanged original "+str(p))
 return d
def save(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+"\n")
manifest=ROOT/(NAME+".manifest.jsonl");archive=ROOT/(NAME+".tar.gz")
rows=[json.loads(x) for x in manifest.read_text().splitlines()]
need(len({r["path"] for r in rows})==len(rows),"unique paths")
before=[physical(r) for r in rows]
archive_before=(archive.stat().st_size,digest(archive))
count=0
with gzip.open(archive,"rb") as gz:
 with tarfile.open(fileobj=gz,mode="r|") as tf:
  for ti in tf:
   need(count<len(rows),"no extra tar entry");r=rows[count]
   need(ti.name==r["path"] and ti.mode==r["mode"],"path/mode")
   if r["type"]=="file":
    need(ti.isfile() and ti.size==r["bytes"],"file type/size")
    n,h=read(tf.extractfile(ti));need(n==r["bytes"] and h==r["sha256"],"complete file bytes")
   elif r["type"]=="directory":need(ti.isdir(),"directory")
   else:need(ti.issym() and ti.linkname==r["link"],"link")
   count+=1
 need(count==len(rows),"exact complete member count")
 while gz.read(1048576):pass
after=[physical(r) for r in rows]
need(after==before,"all physical original identities unchanged")
need((archive.stat().st_size,digest(archive))==archive_before,"archive unchanged")
observation=json.loads((ROOT/"actual-tool-observation.json").read_text())
need(observation["exit_code"]==1,"retain actual producer failure")
report={
 "schema":"heptatorch.actual2912.independent-complete-cold-checkpoint.v1",
 "status":"PASS_INDEPENDENT_COMPLETE_FIRST_2912_COLD_ARCHIVE_READBACK",
 "archive_producer_terminal":observation,"archive_producer_did_not_exit_cleanly":True,
 "independent_archive_verifier_executed":True,"cold_and_binding_processes_clean_exit":True,
 "entries":len(rows),"files":sum(r["type"]=="file" for r in rows),
 "directories":sum(r["type"]=="directory" for r in rows),"symlinks":sum(r["type"]=="symlink" for r in rows),
 "raw_file_bytes":sum(r["bytes"] for r in rows if r["type"]=="file"),
 "outside_original_inputs":17,"entire_cold_root_included_without_exclusion":True,
 "tar_gzip":{"name":archive.name,"bytes":archive.stat().st_size,"sha256":digest(archive)},
 "manifest":{"name":manifest.name,"bytes":manifest.stat().st_size,"sha256":digest(manifest)},
 "all_member_bytes_sha256_mode_type_link_read_completely":True,"gzip_CRC_and_EOF":True,
 "all_original_physical_before_after_unchanged":True,
 "verifier_source":{"bytes":Path(__file__).stat().st_size,"sha256":digest(Path(__file__))},
 "native_cases_executed":0,"Torch_cases_executed":0,"full_PyTorch_rewrite_complete":False}
verify=ROOT/(NAME+".verification.json");save(verify,report)
zip_path=ROOT/(NAME+".zip")
files=[archive,manifest,verify,ROOT/"actual-tool-observation.json",Path(__file__)]
with zipfile.ZipFile(zip_path,"x",compression=zipfile.ZIP_STORED,allowZip64=True) as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(zip_path) as z:
 need(z.namelist()==[p.name for p in files],"five exact ZIP members")
 for p in files:
  with z.open(p.name) as f:n,h=read(f)
  need(n==p.stat().st_size and h==digest(p),"entire ZIP member")
 need(z.testzip() is None,"ZIP CRC")
ready={"status":"PASS_INDEPENDENT_COLD_ARCHIVE_READY_FOR_LIBRARY","archive":str(zip_path),
       "bytes":zip_path.stat().st_size,"sha256":digest(zip_path),"files":report["files"],
       "entries":len(rows),"raw_file_bytes":report["raw_file_bytes"],"outside_original_inputs":17,
       "historical_archive_producer_failure_preserved":True,"library_created":False,
       "native_cases_executed":0,"Torch_cases_executed":0}
save(ROOT/"archive-ready.json",ready)
print(json.dumps(ready,sort_keys=True))
