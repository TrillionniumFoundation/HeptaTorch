#!/usr/bin/env python3
"""Retain complete fresh Torch reference and custody records; no native claim."""
import gzip,hashlib,json,os,stat,sys,tarfile,types
from pathlib import Path
WORK=Path("/data/heptatorch-1b03-owned-sgd2191-v1")
CONTROL=Path("/data/heptatorch-1b03-owned-sgd2191-reference-archive-control-v1")
OUTPUT=Path("/data/heptatorch-1b03-owned-sgd2191-reference-archive-v1")
TOOL_BLOB="4419019b27ec187040e0252e89b864539e2b5a37"
QUALIFIER_SHA="2505e2f13b44fdd6238a934909cc9d15db61bc91ae2bdd02b85115dad26474b1"
def need(v,m):
 if not v:raise AssertionError(m)
def identity(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary independent file")
 digest,size=hashlib.sha256(),0
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1<<20),b""):digest.update(b);size+=len(b)
 z=p.lstat();fields=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,k)==getattr(z,k)for k in fields)and size==z.st_size,"whole stable original")
 return dict(bytes=size,sha256=digest.hexdigest())
def dump(p,v):
 with Path(p).open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def unpack(v):
 if isinstance(v,dict)and v.get("status")=="fulfilled":return unpack(v["value"])
 if isinstance(v,dict)and v.get("structuredContent")is not None:return v["structuredContent"]
 if isinstance(v,dict)and isinstance(v.get("content"),list):return json.loads("".join(x["text"]for x in v["content"]if x["type"]=="text"))
 return v
def run(payload):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated reference archiver")
 a,s=unpack(payload["authority"]),unpack(payload["streams"])
 need(a["job_id"]==s["job_id"]=="1a279739afc-10ced-1d3ca"and a["state"]=="succeeded"and a["exit_code"]==0
      and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]
      and not a["cancelled"]and not a["timed_out"],"actual complete reference authority")
 for channel in("stdout","stderr"):
  row=s[channel]
  need(row["offset"]==row["next_offset"]==row["size"]==0 and row["eof"]and row["text"]==row["bytes_hex"]==""
       and a["log_bytes"][channel]["seen"]==a["log_bytes"][channel]["stored"]==0
       and a["log_synced"][channel]and not a["log_truncated"][channel]and a["log_errors"][channel]is None,"complete actual quiet outer stream")
 reference=WORK/"execution/reference"
 report=json.loads((reference/"report.json").read_bytes())
 need(report["status"]=="PASS_COMPLETE_PRIVATE_TORCH_ORIGINAL24_AND_LONG5_REFERENCE"
      and not report["errors"]and(report["original_reference_cases"],report["long_schedules"],report["long_steps"])==(24,5,288)
      and report["private_files"]==17482 and report["immutable_wheel_members"]==12567
      and report["complete_private_installation_before_after_verified"]
      and report["all_private_bytes_modes_and_physical_metadata_unchanged"]
      and report["source_before"]==report["source_after"]and report["build_before"]==report["build_after"]
      and report["source_before"]["files"]==554 and report["build_before"]["files"]==527,"complete original fresh reference and custody")
 for first,last in(("private-files-before.json","private-files-after.json"),("installation-before.json","installation-after.json")):
  need((reference/first).read_bytes()==(reference/last).read_bytes(),"entire before/after reference proof bytes equal")
 source=reference/"driver.py";need(identity(source)["sha256"]==QUALIFIER_SHA,"exact actual reference producer")
 Q=types.ModuleType("sgd2191_reference_archive_qualifier");Q.__file__=str(source)
 exec(compile(source.read_bytes(),str(source),"exec",dont_inherit=True,optimize=0),Q.__dict__)
 Q.exact_inventory(Q.SOURCE,json.loads((WORK/"preparation/source-files.json").read_bytes()))
 actual=json.loads((WORK/"reference/report.json").read_bytes())
 need(actual["status"]=="PASS_ACTUAL_TORCH_ORIGINAL24_AND_LONG5_REFERENCE"
      and actual["complete_private_reference_custody"]is False and actual["original_private_collector_executed"]is False
      and actual["actual_torch_executed"]and not actual["native_executed"],"original observer report and historical fields untouched")
 archive_tool=payload["archive_tool"].encode()
 need(hashlib.sha1(b"blob "+str(len(archive_tool)).encode()+b"\0"+archive_tool).hexdigest()==TOOL_BLOB,"whole fixed original archive tool")
 os.umask(0o077);CONTROL.mkdir(exist_ok=False)
 logs=CONTROL/"process";logs.mkdir()
 for fd,name in((1,"stdout"),(2,"stderr")):
  f=os.open(str(logs/name),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.dup2(f,fd);os.close(f)
 dump(CONTROL/"payload.json",payload);(CONTROL/"program.py").write_text(payload["source"])
 tool=CONTROL/"archive_evidence.py";tool.write_bytes(archive_tool)
 A=types.ModuleType("sgd2191_reference_original_archiver");A.__file__=str(tool)
 exec(compile(archive_tool,str(tool),"exec",dont_inherit=True,optimize=0),A.__dict__)
 roots={"data":"/data","control":str(CONTROL)}
 includes=["data/heptatorch-1b03-owned-sgd2191-v1/source",
           "data/heptatorch-1b03-owned-sgd2191-v1/preparation",
           "data/heptatorch-1b03-owned-sgd2191-v1/reference",
           "data/heptatorch-1b03-owned-sgd2191-v1/execution/reference",
           "data/heptatorch-1b03-original35/private-copy-manifest-v2.json",
           "control/payload.json","control/program.py","control/archive_evidence.py"]
 selected=0
 for selection in includes:
  parts=Path(selection).parts;p=Path(roots[parts[0]]).joinpath(*parts[1:])
  need(p.exists(),"complete selected reference input")
  for q in([p]if p.is_file()else p.rglob("*")):
   state=q.lstat();need(not stat.S_ISLNK(state.st_mode),"no reference evidence symlinks")
   if stat.S_ISREG(state.st_mode):
    need(state.st_nlink==1,"one original reference file");selected+=state.st_size
   else:need(stat.S_ISDIR(state.st_mode),"ordinary reference evidence")
 free=os.statvfs(CONTROL).f_bavail*os.statvfs(CONTROL).f_frsize
 need(selected<2*(1<<30)and free>=10*(1<<30)+4*selected,"full reference archive capacity")
 manifest=A.pack(OUTPUT,roots,includes)
 need(not manifest["missing_inputs"],"no omitted selected reference input")
 archive=OUTPUT/A.ARCHIVE
 with tarfile.open(archive,"r:")as tar:
  members=tar.getmembers();need(len(members)==len(manifest["members"]),"complete reference member census")
  for member,row in zip(members,manifest["members"]):
   need(member.name==row["path"]and member.mode==int(row["mode"],8)and member.uid==row["uid"]and member.gid==row["gid"],"whole path/mode/ownership")
   parts=Path(member.name).parts;original=Path(roots[parts[0]]).joinpath(*parts[1:])
   if row["kind"]=="directory":
    need(member.isdir()and original.is_dir(),"original directory");continue
   need(member.isfile()and row["kind"]=="file"and not original.is_symlink(),"ordinary original archive file")
   before=original.stat();digest,count=hashlib.sha256(),0
   need(before.st_nlink==1 and before.st_size==member.size==row["size"],"entire original extent")
   with tar.extractfile(member)as inside,original.open("rb")as actual_file:
    while True:
     x,y=inside.read(1<<20),actual_file.read(1<<20);need(x==y,"all original reference bytes")
     if not x:break
     digest.update(x);count+=len(x)
   need(count==row["size"]and digest.hexdigest()==row["sha256"]and A.identity(before)==A.identity(original.stat()),"whole original stable member")
 need(A.sha256_file(archive)==manifest["archive"]["sha256"],"whole reference tar")
 compressed=OUTPUT/"owned-sgd2191-fresh-reference-complete.tar.gz"
 with compressed.open("xb")as f,gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=6)as gz,archive.open("rb")as source:
  for b in iter(lambda:source.read(1<<20),b""):gz.write(b)
 digest,count=hashlib.sha256(),0
 with gzip.open(compressed,"rb")as inside,archive.open("rb")as actual_file:
  while True:
   x,y=inside.read(1<<20),actual_file.read(1<<20);need(x==y,"entire gzip reproduces original reference tar")
   if not x:break
   digest.update(x);count+=len(x)
 need(count==manifest["archive"]["size"]and digest.hexdigest()==manifest["archive"]["sha256"],"whole exact gzip EOF")
 result=dict(schema="heptatorch.owned-sgd2191.complete-fresh-reference-archive.v1",
  status="PASS_COMPLETE_FRESH_REFERENCE_ARCHIVE_ONLY",reference_job=a["job_id"],original_reference_cases=24,
  long_schedules=5,long_steps=288,private_files=17482,immutable_wheel_members=12567,
  complete_source_files=554,fresh_build_files_verified_by_reference_bracket=527,
  actual_original_reference_report=identity(WORK/"reference/report.json"),actual_outer_report=identity(reference/"report.json"),
  archive=dict(path=str(compressed),**identity(compressed)),manifest=dict(path=str(OUTPUT/A.MANIFEST),**identity(OUTPUT/A.MANIFEST)),
  uncompressed_archive=manifest["archive"],members=len(manifest["members"]),
  regular_files=sum(r["kind"]=="file"for r in manifest["members"]),
  original_file_bytes=sum(r.get("size",0)for r in manifest["members"]),
  every_member_compared_to_all_original_bytes_and_modes=True,whole_gzip_stream_compared_byte_for_byte=True,
  private_installation_binaries_archived=False,all_complete_private_inventory_and_custody_records_archived=True,
  original_historical_false_fields_preserved=True,original21_native_qualification_claimed=False,
  new_native_or_Torch_executed_by_archiver=False,full_pytorch_rewrite_complete=False,github_publication_pending=True)
 dump(OUTPUT/"archive-readback.json",result)
 with(OUTPUT/"COMPRESSED_SHA256SUMS").open("x")as f:
  for p in(compressed,OUTPUT/A.MANIFEST,OUTPUT/"archive-readback.json"):
   f.write(identity(p)["sha256"]+"  "+p.name+"\n")
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":
 run(json.loads(sys.stdin.buffer.read()))
