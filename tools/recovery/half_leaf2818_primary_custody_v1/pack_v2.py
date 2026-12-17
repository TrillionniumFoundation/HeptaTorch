"""Whole-byte bounded PAX custody for three frozen Half leaf source/cold roots."""
import base64,decimal,gzip,hashlib,io,json,os,resource,shutil,stat,sys,tarfile,time,traceback
from pathlib import Path
ROOTS={
 "cold-success":Path("/dev/shm/HeptaTorch-half-leaf-primary-cold-v2"),
 "source":Path("/dev/shm/HeptaTorch-half-leaf-primary-v1"),
 "cold-disk-guard-failure":Path("/tmp/HeptaTorch-half-leaf-primary-cold-v1")}
OUT=Path("/dev/shm/HeptaTorch-HalfLeaf2818-checkpoint-v2")
NAME="HeptaTorch_HalfLeaf2818_ColdSource_And_DiskGuardFailure_20261216"
ARCHIVE=OUT/(NAME+".tar.gz")
MANIFEST=OUT/(NAME+".manifest.json")
VERIFY=OUT/(NAME+".verification.json")
SOURCE_SHA="977ff248cee5d47d703050da923a08868077744e73f585daa9523f4545e64c7a"
NATIVE_SHA="d6d07ee5f869bf3b31a18a7f82f33857bee0bbfc52a1dcbcc8272e82d5cde2e4"
CAP=64<<20
def need(x,m):
 if not x:raise ValueError(m)
def jd(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(p,v):
 with Path(p).open("xb") as f:f.write(jd(v))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def observation():
 return dict(memory_available_bytes=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024,
  output_disk_free_bytes=shutil.disk_usage(OUT.parent).free,archive_bytes=ARCHIVE.stat().st_size if ARCHIVE.exists() else 0,
  peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def guard():
 v=observation()
 need(v["memory_available_bytes"]>=512<<20,"explicit stream-only custody memory reserve512MiB")
 need(v["output_disk_free_bytes"]>=1<<30,"custody output filesystem reserve1GiB")
 need(v["archive_bytes"]<=CAP,"bounded64MiB archive")
 return v
def xattrs(p):
 return {n:base64.b64encode(os.getxattr(p,n,follow_symlinks=False)).decode() for n in sorted(os.listxattr(p,follow_symlinks=False))}
def row(p,name):
 a=p.lstat();attrs=xattrs(p)
 kind="directory" if stat.S_ISDIR(a.st_mode) else "file" if stat.S_ISREG(a.st_mode) else "symlink" if stat.S_ISLNK(a.st_mode) else "unsupported"
 need(kind!="unsupported","no unhandled original special file")
 v=dict(path=str(p),archive_name=name,kind=kind,mode=stat.S_IMODE(a.st_mode),uid=a.st_uid,gid=a.st_gid,
  device=a.st_dev,inode=a.st_ino,nlink=a.st_nlink,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns,xattrs=attrs)
 if kind=="file":
  need(a.st_nlink==1,"explicit unique regular-file source; hardlinks require a separate topology adapter")
  v.update(bytes=a.st_size,sha256=sha(p))
 if kind=="symlink":v["link_target"]=os.readlink(p)
 b=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_uid,a.st_gid,a.st_nlink,a.st_mtime_ns,a.st_ctime_ns)==
      (b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_uid,b.st_gid,b.st_nlink,b.st_mtime_ns,b.st_ctime_ns) and xattrs(p)==attrs,"original changed during full census")
 return v
def census():
 result={}
 for label,root in ROOTS.items():
  need(root.is_dir() and not root.is_symlink(),"exact admitted original root")
  pending=[root]
  while pending:
   p=pending.pop();relative=p.relative_to(root).as_posix()
   name=label+("/"+relative if relative!="." else "")
   need(name not in result and not name.startswith("/") and ".." not in Path(name).parts,"one bounded relative archive member")
   result[name]=row(p,name)
   if result[name]["kind"]=="directory":pending.extend(sorted(p.iterdir(),reverse=True))
  guard()
 return dict(sorted(result.items()))
def open_writers():
 observations=[];denied=[]
 for proc in Path("/proc").iterdir():
  if not proc.name.isdigit():continue
  try:descriptors=list((proc/"fd").iterdir())
  except (FileNotFoundError,ProcessLookupError):continue
  except PermissionError:denied.append(int(proc.name));continue
  for fd in descriptors:
   try:
    target=os.readlink(fd)
    if target.endswith(" (deleted)"):target=target[:-10]
    if not target.startswith("/"):continue
    p=Path(target)
    if not any(p==r or p.is_relative_to(r) for r in ROOTS.values()):continue
    info=(proc/"fdinfo"/fd.name).read_text()
    flags=int(next(x.split()[1] for x in info.splitlines() if x.startswith("flags:")),8)
    observations.append(dict(pid=int(proc.name),fd=int(fd.name),path=str(p),flags=flags,writable=bool(flags&os.O_ACCMODE)))
   except (FileNotFoundError,ProcessLookupError):continue
   except PermissionError:denied.append(int(proc.name))
 need(not any(x["writable"] for x in observations),"no visible writer in the three frozen source/cold roots")
 return dict(visible_descriptors=observations,unreadable_processes=sorted(set(denied)),all_process_visibility_claimed=not denied)
def record_match(path,pin):
 need(Path(path).is_file() and Path(path).stat().st_size==pin["bytes"] and sha(path)==pin["sha256"],"complete declared file "+str(path))
def build_readback(rows):
 C=ROOTS["cold-success"];n=C/"build/native"
 top=json.loads((C/"report.json").read_bytes());native=json.loads((n/"build.json").read_bytes())
 need(top["status"]=="PASS_COMPLETE_COLD_BUILD_ONLY" and top["units"]==54 and top["functions"]==2818
  and top["all_complete_inputs_unchanged"] and top["native_numerical_qualification"] is False,"actual outer cold-only scope")
 need(native["status"]=="PASS_NATIVE_BUILD_ONLY" and native["functions"]==2818 and native["units_planned"]==54
  and len(native["units"])==54 and len(native["processes"])==55 and native["objects_reused"] is False
  and native["all_inputs_unchanged"] and native["runtime_qualified"] is False and native["result_executable_executed"] is False
  and native["source_sha256"]==SOURCE_SHA and native["native_sha256"]==NATIVE_SHA,"entire actual fresh54 cold metadata")
 record_match(n/"heptatorch",dict(bytes=10674176,sha256=NATIVE_SHA))
 record_match(C/"build/aggregate.hepta",dict(bytes=9254590,sha256=SOURCE_SHA))
 need(top["before"]==top["after"],"whole original outer producer before/after equality")
 for path,pin in top["before"].items():record_match(path,pin)
 need(len({u["name"] for u in native["units"]})==54,"every distinct original compile unit")
 for unit,process in zip(native["units"],native["processes"][:-1]):
  name=unit["name"];need("/" not in name and ".." not in name and process["name"]==name,"complete original unit order")
  need(unit["compiler_exit"]==0 and unit["compiler_stderr_bytes"]==0,"original unit terminal")
  record_match(n/(name+".hepta"),dict(bytes=process["input_bytes"],sha256=unit["source_sha256"]))
  record_match(C/"build/source/units"/(name+".hepta"),dict(bytes=process["input_bytes"],sha256=unit["source_sha256"]))
  record_match(n/(name+".o"),dict(bytes=unit["object_bytes"],sha256=unit["object_sha256"]))
 for process in native["processes"]:
  need(process["started"] is True and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
       and process["stderr_bytes"]==0,"all55 complete original native process terminals")
  name=process["name"]
  inp=n/"link.request.bin" if name=="link" else n/(name+".hepta")
  out=n/"heptatorch" if name=="link" else n/(name+".o")
  for p,prefix in ((inp,"input"),(out,"stdout"),(n/(name+".stderr"),"stderr")):
   record_match(p,dict(bytes=process[prefix+"_bytes"],sha256=process[prefix+"_sha256"]))
 need(native["processes"][-1]["name"]=="link","complete original linker terminal")
 external={}
 for path,pin in native["inputs"].items():
  record_match(path,pin)
  if not any(Path(path).is_relative_to(r) for r in ROOTS.values()):
   matches=[name for name,v in rows.items() if v["kind"]=="file" and v["bytes"]==pin["bytes"] and v["sha256"]==pin["sha256"]]
   need(matches,"whole outside native input bytes also present inside original cold archive")
   external[path]=dict(recorded=pin,archived_equivalent_members=matches,original_path_not_deleted=True)
 outer=top["process"];need(json.loads((C/"control/runner.json").read_bytes())==outer,"entire outer actual process receipt")
 need(outer["started"] and outer["exit_code"]==0 and outer["stdout_EOF"] and outer["stderr_EOF"] and not outer["forced_cleanup"]
  and not outer["cleanup_errors"] and not outer["running_descendants_after_cleanup"],"original outer complete terminal")
 for stream in ("stdout","stderr"):record_match(C/("control/runner."+stream),dict(bytes=outer[stream+"_bytes"],sha256=outer[stream+"_sha256"]))
 old=json.loads((ROOTS["cold-disk-guard-failure"]/"startup-resource.json").read_bytes())
 need(old["actual"]["disk_free_bytes"]<old["profile"]["startup_disk_bytes"],"original failed disk admission retained exactly")
 return dict(source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,functions=2818,fresh_units=54,
  complete_compile_link_processes=55,complete_declared_native_inputs=len(native["inputs"]),outside_native_inputs_with_complete_archived_bytes=external,
  complete_original_outer_streams=True,original_disk_failure_retained=True,numerical_qualification=False,
  probe_outputs_included=False,old_outputs_deleted=False)
def ns_text(value):
 seconds,remainder=divmod(value,1000000000);return str(seconds)+"."+str(remainder).zfill(9)
def info(v):
 t=tarfile.TarInfo(v["archive_name"]);t.mode=v["mode"];t.uid=v["uid"];t.gid=v["gid"];t.uname="";t.gname=""
 t.mtime=v["mtime_ns"]//1000000000
 t.pax_headers={"mtime":ns_text(v["mtime_ns"]),"HEPTATORCH.ctime_ns":str(v["ctime_ns"]),
  "HEPTATORCH.device":str(v["device"]),"HEPTATORCH.inode":str(v["inode"]),"HEPTATORCH.nlink":str(v["nlink"]),
  "HEPTATORCH.xattrs.base64":json.dumps(v["xattrs"],sort_keys=True,separators=(",",":"))}
 if v["kind"]=="directory":t.type=tarfile.DIRTYPE
 elif v["kind"]=="symlink":t.type=tarfile.SYMTYPE;t.linkname=v["link_target"]
 else:t.type=tarfile.REGTYPE;t.size=v["bytes"]
 return t
class AuditedRead:
 def __init__(self,stream):self.stream=stream;self.h=hashlib.sha256();self.bytes=0
 def read(self,n=-1):
  raw=self.stream.read(n);self.h.update(raw);self.bytes+=len(raw);return raw
def verify(archive,manifest,output):
 expected=json.loads(Path(manifest).read_bytes());entries=expected["entries"]
 seen=[];data_bytes=0;member_records=[]
 compressed_before=dict(bytes=Path(archive).stat().st_size,sha256=sha(archive))
 with Path(archive).open("rb") as source,gzip.GzipFile(fileobj=source,mode="rb") as gz:
  audited=AuditedRead(gz)
  with tarfile.open(fileobj=audited,mode="r|") as tar:
   for member in tar:
    need(member.name not in seen,"no duplicate PAX member");seen.append(member.name)
    if member.name=="custody/manifest.json":
     need(member.isfile(),"complete embedded manifest regular file")
     raw=tar.extractfile(member).read()
     need(raw==Path(manifest).read_bytes(),"whole embedded manifest exact external bytes")
     member_records.append(dict(name=member.name,kind="embedded_manifest",bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=member.mode))
     data_bytes+=len(raw);continue
    need(member.name in entries,"no extra or omitted original archive member")
    pin=entries[member.name]
    need(member.mode==pin["mode"] and member.uid==pin["uid"] and member.gid==pin["gid"]
      and int(decimal.Decimal(member.pax_headers["mtime"])*1000000000)==pin["mtime_ns"],"whole original archive mode/owner/precise mtime")
    for key in ("ctime_ns","device","inode","nlink"):need(member.pax_headers["HEPTATORCH."+key]==str(pin[key]),"complete original topology metadata")
    need(json.loads(member.pax_headers["HEPTATORCH.xattrs.base64"])==pin["xattrs"],"all original xattr names and bytes")
    if pin["kind"]=="directory":need(member.isdir(),"original directory")
    elif pin["kind"]=="symlink":need(member.issym() and member.linkname==pin["link_target"],"whole original symlink")
    else:
     need(member.isfile() and member.size==pin["bytes"],"complete original regular-file extent")
     h=hashlib.sha256();count=0
     with tar.extractfile(member) as stream:
      for block in iter(lambda:stream.read(1<<20),b""):h.update(block);count+=len(block)
     need(count==pin["bytes"] and h.hexdigest()==pin["sha256"],"every original archived byte")
     data_bytes+=count
    member_records.append(dict(name=member.name,kind=pin["kind"],bytes=pin.get("bytes"),sha256=pin.get("sha256"),mode=member.mode))
   need(not any(tar.fileobj.buf),"PAX terminal buffer contains only padding")
  while True:
   tail=audited.read(1<<20)
   if not tail:break
   need(not any(tail),"gzip/PAX complete terminal padding")
 need(set(seen)==set(entries)|{"custody/manifest.json"},"complete archive member census")
 need(compressed_before==dict(bytes=Path(archive).stat().st_size,sha256=sha(archive)),"whole compressed archive unchanged after complete CRC/EOF")
 result=dict(schema="heptatorch.half-leaf2818.complete-PAX-readback.v1",status="PASS_EVERY_MEMBER_SHA_MODE_XATTR_AND_COMPLETE_GZIP_CRC_EOF",
  archive=compressed_before,manifest=dict(bytes=Path(manifest).stat().st_size,sha256=sha(manifest)),
  complete_members=len(seen),complete_regular_files=sum(r["kind"] in ("file","embedded_manifest") for r in member_records),
  complete_member_data_bytes=data_bytes,uncompressed_tar_bytes=audited.bytes,uncompressed_tar_sha256=audited.h.hexdigest(),
  every_member=member_records,source_or_native_executed=False,old_numerical_claims_changed=False)
 save(output,result);return result
def pack():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure custody")
 need(not OUT.exists(),"fresh custody output");OUT.mkdir()
 started=time.monotonic()
 try:
  initial=guard();writers_before=open_writers()
  before=census();need(sum(v["kind"]=="file" for v in before.values())==302,"complete frozen302 original files")
  build=build_readback(before)
  producer=Path(__file__).resolve();all_entries=dict(before);all_entries["custody/pack.py"]=row(producer,"custody/pack.py")
  prior={"custody/previous-custody-source.py":Path("/dev/shm/HeptaTorch-HalfLeaf2818-checkpoint-producer-v1.py"),"custody/previous-custody-failure.json":Path("/dev/shm/HeptaTorch-HalfLeaf2818-checkpoint-v1/failure.json"),"custody/previous-custody-executor.json":Path("/dev/shm/HeptaTorch-HalfLeaf2818-checkpoint-v1/executor-result.json")}
  for name,path in prior.items():all_entries[name]=row(path,name)
  manifest=dict(schema="heptatorch.half-leaf2818.source-cold-checkpoint.v1",roots={k:str(v) for k,v in ROOTS.items()},
   original_files=302,original_directories=sum(v["kind"]=="directory" for v in before.values()),
   original_file_bytes=sum(v.get("bytes",0) for v in before.values()),custody_additional_members=4,embedded_manifest_members=1,
   custody_resource_profile=dict(schema="heptatorch.streaming-custody-only.v2",address_space_max_bytes=128<<20,memory_reserve_bytes=512<<20,output_disk_reserve_bytes=1<<30,archive_cap_bytes=64<<20,read_block_max_bytes=1<<20,original_native_Torch_resource_profiles_unchanged=True),
   entries=all_entries,complete_actual_cold_readback=build,initial_resources=initial,visible_writers_before=writers_before,
   immutable_probe_roots_excluded=["/dev/shm/HeptaTorch-half-leaf-primary-probe-inputs-v1","/dev/shm/HeptaTorch-half-leaf-primary-probe-v1"],
   full_ancestor_machine_or_reference_environment_archived=False,new_native_or_Torch_execution=False)
  save(MANIFEST,manifest)
  with ARCHIVE.open("xb") as dst,gzip.GzipFile(filename="",mode="wb",fileobj=dst,mtime=0,compresslevel=6) as gz,tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tar:
   for name,pin in all_entries.items():
    guard()
    if pin["kind"]=="file":
     with Path(pin["path"]).open("rb") as f:tar.addfile(info(pin),f)
    else:tar.addfile(info(pin))
   raw=MANIFEST.read_bytes();entry=tarfile.TarInfo("custody/manifest.json");entry.size=len(raw);entry.mode=0o644;entry.mtime=0;tar.addfile(entry,io.BytesIO(raw))
  guard();verification=verify(ARCHIVE,MANIFEST,VERIFY)
  after=census();need(after==before,"every original byte/mode/namespace/xattr and physical identity unchanged")
  need(row(producer,"custody/pack.py")==all_entries["custody/pack.py"],"complete custody producer unchanged")
  writers_after=open_writers();final=guard()
  receipt=dict(schema="heptatorch.half-leaf2818.complete-source-cold-custody.v1",
   status="PASS_COMPLETE_THREE_ORIGINAL_TREES_PAX_POSTCHECK_ONLY_LIBRARY_PENDING",
   archive=dict(path=str(ARCHIVE),bytes=ARCHIVE.stat().st_size,sha256=sha(ARCHIVE)),
   manifest=dict(path=str(MANIFEST),bytes=MANIFEST.stat().st_size,sha256=sha(MANIFEST)),
   verification=dict(path=str(VERIFY),bytes=VERIFY.stat().st_size,sha256=sha(VERIFY)),
   original_files=302,original_members=len(before),archive_members=verification["complete_members"],
   original_file_bytes=manifest["original_file_bytes"],entire_original_post_census_equal=True,
   complete_cold_readback=build,visible_writers_after=writers_after,initial_resources=initial,final_resources=final,
   elapsed_seconds=time.monotonic()-started,Library_success=False,source_or_native_executed=False,old_roots_deleted=False)
  save(OUT/"report.json",receipt);print(json.dumps(receipt,sort_keys=True),flush=True)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL_CUSTODY_ATTEMPT_RETAINED",traceback=traceback.format_exc(),observation=observation(),old_roots_deleted=False));raise
if __name__=="__main__":
 resource.setrlimit(resource.RLIMIT_AS,(128<<20,128<<20))
 if len(sys.argv)==1:pack()
 else:
  need(len(sys.argv)==5 and sys.argv[1]=="verify","verify ARCHIVE MANIFEST REPORT")
  value=verify(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]));print(json.dumps(dict(status=value["status"],members=value["complete_members"])),flush=True)
