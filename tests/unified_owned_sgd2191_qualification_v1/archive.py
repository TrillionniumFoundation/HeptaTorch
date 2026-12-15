#!/usr/bin/env python3
"""Archive the complete actual owned SGD21 execution without rerunning native."""
import gzip,hashlib,importlib.util,json,os,stat,sys,tarfile,types
from pathlib import Path
WORK=Path("/data/heptatorch-1b03-owned-sgd2191-v1")
CONTROL=Path("/data/heptatorch-1b03-owned-sgd2191-archive-control-v1")
OUTPUT=Path("/data/heptatorch-1b03-owned-sgd2191-complete-archive-v1")
SOURCE="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d"
ELF="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
TOOL_BLOB="4419019b27ec187040e0252e89b864539e2b5a37"
QUALIFIER_SHA="2505e2f13b44fdd6238a934909cc9d15db61bc91ae2bdd02b85115dad26474b1"
EXPECTED={"build":"1a2793be8cb-10ced-1d13d","stage":"1a2796ea618-10ced-1d393",
          "reference":"1a279739afc-10ced-1d3ca","source-controls":"1a279679e1e-10ced-1d352",
          "native":"1a27980c9f2-10ced-1d462"}
def need(value,message):
 if not value:raise AssertionError(message)
def identity(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link original")
 h=hashlib.sha256();n=0
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b);n+=len(b)
 z=p.lstat();fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,k)==getattr(z,k)for k in fields)and n==a.st_size,"whole stable original file")
 return dict(bytes=n,sha256=h.hexdigest())
def unpack(v):
 if isinstance(v,dict)and v.get("status")=="fulfilled":return unpack(v["value"])
 if isinstance(v,dict)and v.get("structuredContent")is not None:return v["structuredContent"]
 if isinstance(v,dict)and isinstance(v.get("content"),list):return json.loads("".join(x["text"]for x in v["content"]if x["type"]=="text"))
 return v
def dump(path,v):
 with Path(path).open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def read(path):return json.loads(Path(path).read_bytes())
def run(payload):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated archive coordinator")
 required=set(EXPECTED)|{"native"}
 need(set(payload["authorities"])==set(payload["streams"])==required,"all five actual process authorities")
 process_evidence={}
 for role in sorted(required):
  a,s=unpack(payload["authorities"][role]),unpack(payload["streams"][role])
  wanted=EXPECTED[role]if role in EXPECTED else payload["native_job"]
  need(a["job_id"]==s["job_id"]==wanted and a["state"]=="succeeded"and a["exit_code"]==0
       and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]
       and not a["timed_out"]and not a["cancelled"],"actual terminal qualification: "+role)
  for channel in("stdout","stderr"):
   row=s[channel];raw=bytes.fromhex(row["bytes_hex"])
   need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)and row["eof"]and raw.decode()==row["text"],"every actual process byte and EOF")
   need(a["log_bytes"][channel]["seen"]==a["log_bytes"][channel]["stored"]==len(raw)
        and a["log_synced"][channel]and not a["log_truncated"][channel]and a["log_errors"][channel]is None,"complete durable process publication")
  process_evidence[role]=dict(job_id=wanted,exit_code=0,complete_streams=True)
 reference=read(WORK/"execution/reference/report.json")
 native=read(WORK/"execution/native/report.json")
 need(reference["status"]=="PASS_COMPLETE_PRIVATE_TORCH_ORIGINAL24_AND_LONG5_REFERENCE"
      and(reference["original_reference_cases"],reference["long_schedules"],reference["long_steps"])==(24,5,288),"all actual reference observations")
 need(native["status"]=="PASS_COMPLETE_OWNED_SGD21_ALL42_WORKERS_ACTUAL_TORCH_AND_FULL_CUSTODY"
      and native["complete_workers"]==42 and native["complete_300_prefix_case"]
      and native["all_original_numeric_metadata_Version_Owner_reclamation_predicates_preserved"],"all original21 qualification")
 for report in(reference,native):
  need(report["source_sha256"]==SOURCE and report["native_sha256"]==ELF and not report["errors"]
       and report["complete_private_installation_before_after_verified"]
       and report["all_private_bytes_modes_and_physical_metadata_unchanged"]
       and report["private_files"]==17482 and report["immutable_wheel_members"]==12567
       and report["source_before"]==report["source_after"]
       and report["build_before"]==report["build_after"]
       and report["source_before"]["files"]==554 and report["build_before"]["files"]==527,"full actual private/source/build custody")
 for phase in("reference","native"):
  root=WORK/"execution"/phase
  need((root/"private-files-before.json").read_bytes()==(root/"private-files-after.json").read_bytes(),"all17482 complete physical inventories byte-identical")
  need((root/"installation-before.json").read_bytes()==(root/"installation-after.json").read_bytes(),"full original custodian before/after byte-identical")
 qualifier=WORK/"execution/native/driver.py"
 need(identity(qualifier)["sha256"]==QUALIFIER_SHA,"whole actual frozen outer qualifier")
 Q=types.ModuleType("owned_sgd2191_frozen_qualifier");Q.__file__=str(qualifier)
 exec(compile(qualifier.read_bytes(),str(qualifier),"exec",dont_inherit=True,optimize=0),Q.__dict__)
 observed_workers=[Q.validate_worker(WORK/"native",phase,group,index)
                   for group,indices in(("original16",Q.SELECTED),("schedule5",range(1,6)))
                   for index in indices for phase in("native","pure")]
 need(observed_workers==read(WORK/"execution/native/complete42-worker-receipts.json"),"all42 original worker receipts and streams unchanged")
 Q.exact_inventory(Q.SOURCE,read(WORK/"preparation/source-files.json"))
 Q.exact_inventory(Q.BUILD/"fresh",read(Q.BUILD/"fresh-build-inventory.json"))
 current=read(WORK/"native/report.json")
 need(current["status"]=="PASS_UNIFIED_OWNED_SGD16_AND_LONG5_ACTUAL_TORCH"
      and current["counts"]==native["counts"]and current["complete_private_reference_custody"]is False
      and current["original_qualification_replayed"]is False
      and current["typed_optimizer_support_claimed"]is False,"original final gate and honest historical fields preserved")
 need(current["binding"]["functions"]==2191 and current["binding"]["units"]==40
      and current["binding"]["compiler_linker_processes"]==41
      and current["binding"]["source"]["sha256"]==SOURCE and current["binding"]["native"]["sha256"]==ELF,"same full fresh2191 build")
 expected_workers=set()
 for group,entries in current["groups"].items():
  for entry in entries:
   directory=WORK/"native"/entry["path"]
   need(identity(directory/"case-report.json")==entry["report"],"whole unchanged original native case report")
   case=read(directory/"case-report.json");owners=read(directory/"owner-objects.json")
   expected={"events.json","owner-objects.json","observations.json","case-report.json",
             "transport/transport.json","transport/requests.frames.bin","transport/responses.frames.bin"}
   for digest,row in owners.items():
    need(digest==row["sha256"]and row["file"]=="owners/"+digest+".bin.gz","exact original Owner object names")
    expected.add(row["file"])
    need(identity(directory/row["file"])==dict(bytes=row["compressed_bytes"],sha256=row["compressed_sha256"]),"all complete original compressed Owner bytes")
   found={str(p.relative_to(directory))for p in directory.rglob("*")if p.is_file()or p.is_symlink()}
   need(found==expected,"whole original raw case census")
   need(case["frames"]==entry["frames"]and case["full_owner_captures"]==entry["full_Owner_captures"]
        and case["reclamation"]["complete_eight_tables_reclaimed"],"all original frames/Owners and release")
   expected_workers.add((group,entry["index"]))
 need(expected_workers=={("original16",n)for n in Q.SELECTED}|{("schedule5",n)for n in range(1,6)},"all21 original recipe identities")
 archive_tool=payload["archive_tool"].encode()
 need(hashlib.sha1(b"blob "+str(len(archive_tool)).encode()+b"\0"+archive_tool).hexdigest()==TOOL_BLOB,"whole unchanged original archiver")
 os.umask(0o077);CONTROL.mkdir(exist_ok=False);logs=CONTROL/"process";logs.mkdir()
 for fd,name in((1,"stdout"),(2,"stderr")):
  f=os.open(str(logs/name),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.dup2(f,fd);os.close(f)
 dump(CONTROL/"payload.json",payload);(CONTROL/"program.py").write_text(payload["source"])
 tool_path=CONTROL/"archive_evidence.py";tool_path.write_bytes(archive_tool)
 A=types.ModuleType("owned_sgd2191_unchanged_archive");A.__file__=str(tool_path)
 exec(compile(archive_tool,str(tool_path),"exec",dont_inherit=True,optimize=0),A.__dict__)
 roots={"data":"/data","session":"/home/qian-qi/heptatorch-1b03-run","control":str(CONTROL)}
 includes=["data/heptatorch-1b03-owned-sgd2191-v1","data/heptatorch-1b03-unified2191-build-v1",
           "data/heptatorch-1b03-original35/private-copy-manifest-v2.json",
           "data/heptatorch-1b03-owned-sgd-stream-v2-controls-v1",
           "data/heptatorch-1b03-owned-sgd-stream-v2-control-archive-v1",
           "session/tools-recovered/stack-module-compiler","session/tools-recovered/stack-linker-session",
           "control/payload.json","control/program.py","control/archive_evidence.py"]
 selected=0
 for selection in includes:
  parts=Path(selection).parts;p=Path(roots[parts[0]]).joinpath(*parts[1:])
  need(p.exists(),"all complete evidence inputs exist")
  for q in([p]if p.is_file()else p.rglob("*")):
   state=q.lstat();need(not stat.S_ISLNK(state.st_mode),"no evidence symlinks")
   if stat.S_ISREG(state.st_mode):
    need(state.st_nlink==1,"one actual original per file");selected+=state.st_size
   else:need(stat.S_ISDIR(state.st_mode),"ordinary evidence only")
 free=os.statvfs(CONTROL).f_bavail*os.statvfs(CONTROL).f_frsize
 need(selected<16*(1<<30)and free>=10*(1<<30)+4*selected,"complete tar/gzip/parts capacity budget")
 dump(logs/"selection-budget.json",dict(selected_file_bytes=selected,free_bytes=free,includes=includes))
 manifest=A.pack(OUTPUT,roots,includes)
 need(not manifest["missing_inputs"],"no omitted original evidence")
 archive=OUTPUT/A.ARCHIVE
 with tarfile.open(archive,"r:")as tar:
  members=tar.getmembers();need(len(members)==len(manifest["members"]),"complete archive member census")
  for member,row in zip(members,manifest["members"]):
   need(member.name==row["path"]and member.mode==int(row["mode"],8)and member.uid==row["uid"]and member.gid==row["gid"],"exact member path/mode/owner")
   parts=Path(member.name).parts;original=Path(roots[parts[0]]).joinpath(*parts[1:])
   if row["kind"]=="directory":
    need(member.isdir()and original.is_dir(),"whole original directory");continue
   need(row["kind"]=="file"and member.isfile()and original.is_file()and not original.is_symlink(),"ordinary original member")
   before=original.stat();need(before.st_nlink==1 and before.st_size==row["size"]==member.size,"complete original extent")
   digest,count=hashlib.sha256(),0
   with tar.extractfile(member)as inside,original.open("rb")as actual:
    while True:
     x,y=inside.read(1<<20),actual.read(1<<20)
     need(x==y,"every original archive byte: "+member.name)
     if not x:break
     digest.update(x);count+=len(x)
   need(count==row["size"]and digest.hexdigest()==row["sha256"]and A.identity(before)==A.identity(original.stat()),"whole stable original member")
 need(A.sha256_file(archive)==manifest["archive"]["sha256"],"entire uncompressed archive")
 compressed=OUTPUT/"owned-sgd2191-complete21-all42-workers.tar.gz"
 with compressed.open("xb")as target,gzip.GzipFile(filename="",mode="wb",fileobj=target,compresslevel=6,mtime=0)as z,archive.open("rb")as source:
  for block in iter(lambda:source.read(1<<20),b""):z.write(block)
 digest,count=hashlib.sha256(),0
 with gzip.open(compressed,"rb")as inside,archive.open("rb")as actual:
  while True:
   x,y=inside.read(1<<20),actual.read(1<<20);need(x==y,"whole gzip stream reproduces exact original tar")
   if not x:break
   digest.update(x);count+=len(x)
 need(count==manifest["archive"]["size"]and digest.hexdigest()==manifest["archive"]["sha256"],"complete gzip EOF and content")
 archive_id=identity(compressed);parts=[]
 if archive_id["bytes"]<72*(1<<20):
  parts=[dict(index=0,path=str(compressed),offset=0,**archive_id)]
 else:
  with compressed.open("rb")as source:
   offset=index=0
   while True:
    block=source.read(64*(1<<20))
    if not block:break
    target=OUTPUT/(compressed.name+".part"+str(index).zfill(4))
    with target.open("xb")as f:f.write(block)
    pin=identity(target);need(pin==dict(bytes=len(block),sha256=hashlib.sha256(block).hexdigest()),"whole explicit upload part")
    parts.append(dict(index=index,path=str(target),offset=offset,**pin));offset+=len(block);index+=1
  digest,count=hashlib.sha256(),0
  with compressed.open("rb")as original:
   for part in parts:
    need(part["offset"]==count,"contiguous complete upload parts")
    with Path(part["path"]).open("rb")as source:
     for block in iter(lambda:source.read(1<<20),b""):
      need(block==original.read(len(block)),"all uploaded piece bytes equal original gzip")
      digest.update(block);count+=len(block)
   need(not original.read(1),"no omitted gzip tail")
  need(dict(bytes=count,sha256=digest.hexdigest())==archive_id,"entire upload parts reconstruct exact archive")
 result=dict(schema="heptatorch.owned-sgd2191.complete21-full-raw-archive.v1",
  status="PASS_COMPLETE_OWNED_SGD21_ALL42_WORKERS_RAW_ARCHIVE_BYTE_REPLAY",
  source_sha256=SOURCE,native_sha256=ELF,actual_process_evidence=process_evidence,
  original16=16,long5=5,long_steps=288,complete_workers=42,complete_original300_prefix_case=True,
  native_counts=native["counts"],numeric_queries=native["numeric_queries"],compared_values=native["compared_values"],
  max_absolute_error=native["max_absolute_error"],private_files=17482,immutable_wheel_members=12567,
  source_files=554,fresh_build_files=527,all_original_predicates_preserved=True,
  archive=dict(path=str(compressed),**archive_id),upload_parts=parts,
  uncompressed_archive=manifest["archive"],manifest=dict(path=str(OUTPUT/A.MANIFEST),**identity(OUTPUT/A.MANIFEST)),
  members=len(manifest["members"]),regular_files=sum(r["kind"]=="file"for r in manifest["members"]),
  original_file_bytes=sum(r.get("size",0)for r in manifest["members"]),missing_inputs=[],
  every_member_compared_byte_for_byte_to_original=True,whole_gzip_stream_compared_byte_for_byte=True,
  entire_ordered_upload_parts_compared_byte_for_byte=True,original_private_custody_false_fields_preserved=True,
  original_v1_stream_integrity_failures_retained=True,source_control_archive_commit="66805aef2a2f4fb99840d431e91d0e106183fe72",
  new_native_or_Torch_executed_by_archiver=False,private_installation_binaries_in_archive=False,
  complete_private_installation_custody_and_all_file_manifests_in_archive=True,
  typed_sgd120_acceptance_inherited=False,full_original35_acceptance=False,full_pytorch_rewrite_complete=False,
  github_publication_pending=True)
 dump(OUTPUT/"archive-readback.json",result)
 sums=[(archive_id["sha256"],compressed.name),(result["manifest"]["sha256"],A.MANIFEST),
       (identity(OUTPUT/"archive-readback.json")["sha256"],"archive-readback.json")]
 sums.extend((p["sha256"],Path(p["path"]).name)for p in parts if p["path"]!=str(compressed))
 with(OUTPUT/"COMPRESSED_SHA256SUMS").open("x")as f:f.writelines(digest+"  "+name+"\n"for digest,name in sums)
 print(json.dumps(result,sort_keys=True))
def main():
 payload=json.loads(sys.stdin.buffer.read());run(payload)
if __name__=="__main__":main()
