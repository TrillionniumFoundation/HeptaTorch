#!/usr/bin/env python3
"""Preserve existing complete 2831 original96 artifacts; start no numerical job."""
from pathlib import Path
import hashlib,json,os,stat,tarfile,lzma,io,time,shutil
BASE=Path("/data/heptatorch-view2831-c10d")
OUT=BASE/"checkpoints-original96-v1"
ARCHIVE=OUT/"HeptaTorch_TypedView2831_Original96_CompleteNativePureAndCold_v1.tar.xz"
PARTIAL=OUT/"complete-originals-v1.tar.xz.incomplete"
ACTUAL=Path("/data/heptatorch-view2776-c10d/fresh-directview96-v2/execution-v1/actual-reference96")
ENVIRONMENT=Path("/data/heptatorch-view2776-c10d/fresh-directview96-v2/execution-v1/complete-environment/environment/environment.json")
NATIVE_SHA="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
def need(ok,msg):
 if not ok:raise ValueError(msg)
def digest(path):
 h=hashlib.sha256()
 with path.open("rb") as f:
  for part in iter(lambda:f.read(1048576),b""):h.update(part)
 return h.hexdigest()
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 with path.open("xb") as out:out.write(raw);out.flush();os.fsync(out.fileno())
 return raw
def log(**values):print(json.dumps(values,sort_keys=True),flush=True)
def scan(root):
 need(root.is_dir(),"complete declared input root "+str(root))
 result=[]
 for current,dirs,files in os.walk(root,followlinks=False):
  for name in dirs:
   need(not (Path(current)/name).is_symlink(),"no unrecorded directory symlink")
  for name in files:
   path=Path(current)/name;s=path.lstat()
   need(stat.S_ISREG(s.st_mode) and not path.is_symlink(),"regular original member "+str(path))
   result.append(path)
 return sorted(result)
def main():
 started=time.monotonic();OUT.mkdir(exist_ok=True)
 need(not ARCHIVE.exists() and not PARTIAL.exists(),"one fresh unique preservation authority")
 need(shutil.disk_usage(BASE).free>=25*(1<<30),"retain the original 25 GiB disk floor")
 execution=BASE/"execution-original96-v1"
 raw=(execution/"execution-report.json").read_bytes()
 need(hashlib.sha256(raw).hexdigest()=="352933a73b89dbb87c19fcf568f8e6b5c1129da3c9b06b76160ca525e48d3a81","exact already-published complete execution report")
 report=json.loads(raw)
 need(report["status"]=="PASS_COMPLETE_SAME_PHYSICAL_REFERENCE_AND_2831_NATIVE96_AND_PURE"
      and report["frames"]==5232 and report["owners"]==7152 and report["cases"]==96,"existing actual original96 outcome")
 need(digest(BASE/"cold-desktop-v1/native/heptatorch")==NATIVE_SHA,"same actual frozen ELF")
 roots={"execution":execution,"repository":BASE/"HeptaTorch","cold":BASE/"cold-desktop-v1","same-physical-original-reference96":ACTUAL}
 mapping={}
 for label,root in roots.items():
  for path in scan(root):mapping[str(path.resolve())]=(label+"/"+str(path.relative_to(root)),path)
 for path in [Path(__file__).resolve(),BASE/"run_complete_original96_v1.py",BASE/"native96-source-and-build-preflight.json",BASE/"cold-desktop-complete-readback.json",ENVIRONMENT]:
  need(path.is_file(),"complete explicit original dependency "+str(path))
  mapping.setdefault(str(path.resolve()),("external/"+str(path).lstrip("/"),path))
 # Preserve every existing complete file identified by source/build receipts.
 # Historical references to different physical hosts are recorded, never rebound.
 unresolved=[]
 def references(value):
  if isinstance(value,dict):
   if isinstance(value.get("path"),str) and value["path"].startswith("/") and isinstance(value.get("sha256"),str):
    yield value["path"],value
   for k,v in value.items():
    if isinstance(k,str) and k.startswith("/") and isinstance(v,dict) and isinstance(v.get("sha256"),str):yield k,v
    yield from references(v)
  elif isinstance(value,list):
   for item in value:yield from references(item)
 receipts=[report]
 for name in ["complete-build-before.json","complete-build-after.json"]:
  receipts.append(json.loads((execution/name).read_bytes()))
 for receipt in receipts:
  for spelling,identity in references(receipt):
   path=Path(spelling)
   if not path.is_file():
    unresolved.append(dict(path=spelling,identity=identity,physical_host_reference_not_rebound=True));continue
   need(spelling.startswith(("/data/heptatorch-view2831-c10d/","/data/heptatorch-view2776-c10d/","/data/heptatorch-native2776-c10d/")),"declared task-owned source dependency only")
   need(digest(path)==identity["sha256"],"entire original dependency identity "+spelling)
   if type(identity.get("bytes"))is int:need(path.stat().st_size==identity["bytes"],"complete dependency bytes")
   mapping.setdefault(str(path.resolve()),("external/"+spelling.lstrip("/"),path))
 rows=[]
 for number,(_, (name,path)) in enumerate(sorted(mapping.items())):
  before=path.stat();h=digest(path);after=path.stat()
  need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"immutable original during hash "+str(path))
  rows.append(dict(member=name,path=str(path),bytes=before.st_size,sha256=h,mode=stat.S_IMODE(before.st_mode),mtime_ns=before.st_mtime_ns,device=before.st_dev,inode=before.st_ino))
  if number%1000==0:log(stage="complete_original_member_hashes",completed=number,total=len(mapping))
 manifest=dict(schema="heptatorch.view2831.original96.complete-originals-manifest.v1",original_numerical_authority="1a283550d16-774e-14c8",files=rows,file_count=len(rows),total_bytes=sum(x["bytes"]for x in rows),roots={k:str(v)for k,v in roots.items()},historical_unresolved_references=unresolved,native_rerun=False,Torch_rerun=False,private_installed_prefix_copied=False,complete_current_physical_custody_reports_preserved=True,original_complete_normal4_package_preserved_in_repository=True)
 manifest_raw=save(OUT/"complete-originals-manifest-v1.json",manifest)
 log(stage="archive_start",files=len(rows),bytes=manifest["total_bytes"],historical_unresolved_references=len(unresolved))
 with lzma.open(PARTIAL,"wb",preset=6) as packed:
  with tarfile.open(fileobj=packed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
   for row in rows:
    path=Path(row["path"]);info=tarfile.TarInfo(row["member"]);info.size=row["bytes"];info.mode=row["mode"];info.uid=info.gid=0;info.mtime=row["mtime_ns"]//1000000000
    info.pax_headers={"mtime":str(row["mtime_ns"]//1000000000)+"."+str(row["mtime_ns"]%1000000000).zfill(9)}
    with path.open("rb") as original:tar.addfile(info,original)
   info=tarfile.TarInfo("complete-originals-manifest-v1.json");info.size=len(manifest_raw);info.mode=0o600;tar.addfile(info,io.BytesIO(manifest_raw))
 log(stage="archive_closed",bytes=PARTIAL.stat().st_size)
 expected={row["member"]:row for row in rows};seen=set();verified_bytes=0
 with lzma.open(PARTIAL,"rb") as packed:
  with tarfile.open(fileobj=packed,mode="r|") as tar:
   for member in tar:
    need(member.isfile() and member.name not in seen,"unique regular complete archive member")
    seen.add(member.name);stream=tar.extractfile(member);h=hashlib.sha256();count=0
    for part in iter(lambda:stream.read(1048576),b""):h.update(part);count+=len(part)
    if member.name=="complete-originals-manifest-v1.json":
     need(count==len(manifest_raw) and h.hexdigest()==hashlib.sha256(manifest_raw).hexdigest(),"complete original manifest")
    else:
     row=expected[member.name]
     need(count==member.size==row["bytes"] and member.mode==row["mode"] and h.hexdigest()==row["sha256"],"every original byte, mode and member hash")
     verified_bytes+=count
  # Drive the underlying decoder through its complete integrity check and EOF.
  need(packed.read()==b"","complete XZ stream EOF")
 need(seen==set(expected)|{"complete-originals-manifest-v1.json"},"complete population with no omitted or extra files")
 for row in rows:
  path=Path(row["path"]);s=path.stat()
  need(s.st_dev==row["device"] and s.st_ino==row["inode"] and s.st_size==row["bytes"] and s.st_mtime_ns==row["mtime_ns"] and stat.S_IMODE(s.st_mode)==row["mode"] and digest(path)==row["sha256"],"full original after readback "+str(path))
 need(shutil.disk_usage(BASE).free>=25*(1<<30),"25 GiB floor retained after complete preservation")
 os.replace(PARTIAL,ARCHIVE)
 result=dict(schema="heptatorch.view2831.original96.complete-preservation.v1",status="PASS_COMPLETE_EXISTING_ORIGINAL96_RAW_AND_COLD_ARCHIVE_READBACK",archive=str(ARCHIVE),archive_bytes=ARCHIVE.stat().st_size,archive_sha256=digest(ARCHIVE),members=len(seen),original_files=len(rows),original_bytes=verified_bytes,manifest_sha256=hashlib.sha256(manifest_raw).hexdigest(),all_original_files_before_after_equal=True,all_members_full_sha256_modes_and_xz_eof_verified=True,original_numerical_authority="1a283550d16-774e-14c8",new_numerical_job_started=False,library_saved=False,elapsed_seconds=time.monotonic()-started)
 save(OUT/"complete-originals-verification-v1.json",result);log(**result)
if __name__=="__main__":main()
