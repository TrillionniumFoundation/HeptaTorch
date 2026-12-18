import gzip,hashlib,io,json,os,resource,shutil,stat,sys,tarfile,time,traceback
from pathlib import Path
os.umask(0o022)
C=json.loads(sys.stdin.read())
R=Path(C["output"])
R.mkdir(exist_ok=False)
start=time.monotonic()
def need(value,message):
 if not value:raise ValueError(message)
def digest(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def save(path,value):
 with path.open("x",encoding="utf-8") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def memory():
 for line in Path("/proc/meminfo").read_text().splitlines():
  if line.startswith("MemAvailable:"):return int(line.split()[1])*1024
 raise ValueError("actual MemAvailable")
def guard():
 need(time.monotonic()-start<240,"bounded custody elapsed time")
 need(shutil.disk_usage(R).free>=536870912,"custody disk reserve")
 need(memory()>=536870912,"custody memory reserve")
def read(path):
 guard();p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"complete ordinary single-link input")
 need(a.st_size<=16777216,"bounded report size")
 raw=p.read_bytes();b=p.lstat()
 fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,k)==getattr(b,k) for k in fields) and len(raw)==a.st_size,"stable whole original")
 return raw,{"device":a.st_dev,"inode":a.st_ino,"mode":stat.S_IMODE(a.st_mode),"mtime_ns":a.st_mtime_ns,"ctime_ns":a.st_ctime_ns,**digest(raw)}
report={"schema":"heptatorch.double3395.original16.complete-report-custody.v1","status":"FAIL_CUSTODY","numeric_producer_executed":False,"raw_native_CAS_archive_complete":False}
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated invocation")
 need(C["schema"]=="heptatorch.double3395.original16.report-custody-input.v1","complete fixed input schema")
 need(shutil.disk_usage(R).free>=1073741824 and memory()>=1073741824,"custody startup reserves")
 resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 save(R/"input.json",C)
 original={};inventory={};total=0
 for name,row in sorted(C["files"].items()):
  rel=Path(name)
  need(not rel.is_absolute() and ".." not in rel.parts,"contained unique archive name")
  raw,identity=read(row["path"])
  need(digest(raw)=={k:row[k] for k in ("bytes","sha256")},"complete original report pin "+name)
  original[name]=raw;inventory[name]={"path":row["path"],**identity}
  total+=len(raw);need(total<=67108864,"complete report total cap")
 native=json.loads(original["native/report.json"])
 strict=json.loads(original["strict/report.json"])
 need(native["status"]=="PASS_COMPLETE_OBSERVATION_ONLY" and native["cases"]==16 and native["frames"]==1220 and native["complete_Owner_endpoints"]==2440 and not native["observation_failed"] and not native["functionality_incomplete"],"whole original native report population")
 need(strict["status"]=="PASS_F32_DOUBLE3395_ORIGINAL16_SOURCE_COLD_NUMERICS_AND_LIFECYCLE" and strict["cases"]==16 and strict["tensor_snapshots"]==260 and strict["field_comparisons"]==3640 and not strict["differences"],"whole original strict report population")
 need(original["native/current-pair-before.json"]==original["native/current-pair-after.json"],"whole original native paired admission equality")
 need(original["strict/current-pair-before.json"]==original["strict/current-pair-after.json"],"whole original strict paired admission equality")
 comparison=json.loads(original["strict/comparison.json"])
 need(comparison["status"]=="PASS_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY" and comparison["cases"]==16 and comparison["tensor_snapshots"]==260 and comparison["field_comparisons"]==3640 and not comparison["differences"] and strict["numerically_qualified"] and not strict["full_pytorch_rewrite_complete"],"whole unchanged original comparison and limited qualification")
 manifest={"schema":C["schema"],"files":inventory,"complete_report_bytes":total,"raw_native_CAS_archive_complete":False}
 manifest_raw=(json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 archive=R/"complete-reports.tar.gz"
 with archive.open("xb") as out:
  with gzip.GzipFile(filename="",mode="wb",fileobj=out,compresslevel=9,mtime=0) as gz:
   with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tar:
    for name,raw in [("manifest.json",manifest_raw)]+list(sorted(original.items())):
     guard();info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644 if name=="manifest.json" else inventory[name]["mode"];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
     tar.addfile(info,io.BytesIO(raw))
 archive_raw,archive_identity=read(archive)
 unpacked=gzip.decompress(archive_raw)
 need(len(unpacked)<=67108864,"bounded entire decompressed archive")
 expected={"manifest.json":manifest_raw,**original};seen=set();members=[]
 with tarfile.open(fileobj=io.BytesIO(unpacked),mode="r:") as tar:
  for member in tar:
   guard();need(member.isfile() and member.name in expected and member.name not in seen,"unique complete regular archive member")
   raw=tar.extractfile(member).read()
   need(raw==expected[member.name],"every complete archive member byte")
   need(member.mode==(0o644 if member.name=="manifest.json" else inventory[member.name]["mode"]),"every original member mode")
   seen.add(member.name);members.append({"name":member.name,"mode":member.mode,**digest(raw)})
 need(seen==set(expected),"all archive members read")
 for name,row in sorted(C["files"].items()):
  raw,identity=read(row["path"]);need(raw==original[name],"unchanged whole original bytes")
  need(all(identity[k]==inventory[name][k] for k in identity),"unchanged full original physical identity")
 guard()
 report.update(status="PASS_COMPLETE_REPORTS_ARCHIVE_AND_READBACK",files=inventory,archive={"path":str(archive),**digest(archive_raw)},members=members,complete_report_bytes=total,complete_gzip_CRC_and_EOF=True,all_member_bytes_and_modes_equal=True,all_original_files_unchanged=True,elapsed_seconds=time.monotonic()-start)
except BaseException:
 report["error"]=traceback.format_exc()
save(R/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","archive","complete_report_bytes","elapsed_seconds","error")},sort_keys=True),flush=True)
raise SystemExit(int(report["status"]!="PASS_COMPLETE_REPORTS_ARCHIVE_AND_READBACK"))
