#!/usr/bin/env python3
"""Archive the exact2069 complete148, inherited136 and before/after120 evidence."""
import argparse,gzip,hashlib,json,os,stat,sys,tarfile,types
from pathlib import Path
SOURCE="3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296"
ELF="346f56cb878cc55b3df5186b1bb732b91d50f8e10fb321aa2949eec1de8aacf1"
TOOL_BLOB="4419019b27ec187040e0252e89b864539e2b5a37"
WORK=Path("/data/heptatorch-1b03-backward221-release-fixed-src")
CONTROL=Path("/data/heptatorch-1b03-backward221-complete2069-control-v1")
OUTPUT=Path("/data/heptatorch-1b03-backward221-complete2069-archive-v1")
EXPECTED_JOBS={
 "cold-a":"1a278ed6fa3-10ced-1cda5",
 "cold-b":"1a278ed5b48-10ced-1cda4",
 "native148":"1a27903bdaf-10ced-1ce86",
 "inherited136":"1a279030748-10ced-1ce84",
 "cold-pair-before":"1a279041b1d-10ced-1ce8d",
}
ROLES=tuple(EXPECTED_JOBS)+("cold-pair-after",)
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(path):
 p=Path(path);before=p.lstat()
 need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary immutable source")
 h=hashlib.sha256();n=0
 with p.open("rb")as f:
  for chunk in iter(lambda:f.read(1<<20),b""):h.update(chunk);n+=len(chunk)
 after=p.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(before)==key(after)and n==before.st_size,"complete stable file")
 return dict(bytes=n,sha256=h.hexdigest())
def unpack(value):
 if isinstance(value,dict)and value.get("status")=="fulfilled":return unpack(value["value"])
 if isinstance(value,dict)and value.get("structuredContent")is not None:return value["structuredContent"]
 if isinstance(value,dict)and isinstance(value.get("content"),list):
  return json.loads("".join(x["text"]for x in value["content"]if x["type"]=="text"))
 return value
def dump(path,value):
 with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def check_physical_record(root):
 root=Path(root);report=json.loads((root/"report.json").read_bytes())
 need(report["status"].startswith("PASS_")and report["source_sha256"]==SOURCE and report["native_sha256"]==ELF,"successful same-image raw record")
 files=report["files"]
 actual={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}
 need(actual==set(files)|{"report.json"},"complete native raw census")
 size=0
 for name,record in files.items():
  rel=Path(name);need(not rel.is_absolute()and ".."not in rel.parts,"contained raw member")
  p=root/rel;st=p.lstat();observed=identity(p)
  need(observed["bytes"]==record["bytes"]and observed["sha256"]==record["sha256"]and stat.S_IMODE(st.st_mode)==record["mode"],"every recorded physical raw byte and mode")
  fields=[st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink]
  need(fields==record["physical_metadata"],"exact recorded raw physical identity")
  size+=observed["bytes"]
 return dict(path=str(root),report=identity(root/"report.json"),regular_files=len(files),bytes=size,entire_recorded_census_bytes_modes_and_physical_metadata_equal=True)
def run(payload):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"python -I -S -B required")
 need(set(payload["authorities"])==set(ROLES)and set(payload["complete_streams"])==set(ROLES),"all six actual process authorities")
 for role in ROLES:
  a=unpack(payload["authorities"][role]);streams=unpack(payload["complete_streams"][role])
  need(a["state"]=="succeeded"and a["exit_code"]==0 and a["output_complete"]and a["output_durable"]and not a["timed_out"]and not a["cancelled"],"terminal actual process: "+role)
  need(a["job_id"]==streams["job_id"]and a["terminal_publication_confirmed"],"matching durable process streams")
  if role in EXPECTED_JOBS:need(a["job_id"]==EXPECTED_JOBS[role],"exact original job identity")
  for channel in("stdout","stderr"):
   s=streams[channel]
   need(s["offset"]==s["next_offset"]==s["size"]==0 and s["eof"]and s["bytes_hex"]==s["text"]=="","complete zero outer streams")
   need(a["log_bytes"][channel]["seen"]==a["log_bytes"][channel]["stored"]==0 and a["log_synced"][channel]and not a["log_truncated"][channel]and a["log_errors"][channel]is None,"durable complete outer channel")
 n=json.loads((WORK/"qualification148-release-v1-a/report.json").read_bytes())
 i=json.loads((WORK/"inherited136-release-v1-a/report.json").read_bytes())
 need(n["status"]=="PASS_SUPERVISED_TYPED_BACKWARD148_WITH_COMPLETE_RAW_REPLAY"and n["original_reference_cases"]==148 and n["all132_actual_backwards_qualified"]and n["all148_actual_raw_replays_complete"],"complete fresh148 and physical replay")
 need(i["status"]=="PASS_COMPLETE2069_INHERITED_AUTOMATIC136_AND_PHYSICAL_REPLAY"and i["original_cases"]==136 and i["original_supported"]==120 and i["original_refused"]==16 and i["all_original_predicates_reexecuted"],"complete unchanged original136 and physical replay")
 for r in(n,i):need(r["source_sha256"]==SOURCE and r["native_sha256"]==ELF,"same exact2069 image")
 before=WORK/"complete120-cold-pair-before.json";after=WORK/"complete120-cold-pair-after.json"
 need(before.read_bytes()==after.read_bytes(),"entire before/after cold pair equality")
 pair=json.loads(after.read_bytes())
 need(pair["status"]=="PASS_COMPLETE2069_SOURCE_COLD_PAIR"and pair["source_sha256"]==SOURCE and pair["native_sha256"]==ELF and pair["complete_raw_pair"]["compared_files"]==120 and pair["complete_raw_pair"]["actual_artifacts_compared_byte_for_byte"],"all120 actual cold artifacts")
 for label in("a","b"):
  native=WORK/("common2069-release-v1-"+label)/"native"
  need(identity(native/"heptatorch")["sha256"]==ELF and identity(native/"runtime.hepta")["sha256"]==SOURCE,"entire immutable executable and source")
  cold=json.loads((WORK/("processes/cold-"+label)/"summary.json").read_bytes())
  need(cold["status"]=="PASS_SUPERVISED_COMPLETE2069_COLD_BUILD_ONLY"and cold["native_sha256"]==ELF and cold["source_sha256"]==SOURCE,"actual original cold process")
 need(identity(WORK/"source2069/aggregate.hepta")["sha256"]==SOURCE,"whole2069 source")
 raw_checks=[check_physical_record(WORK/"qualification148-release-v1-a/native"),check_physical_record(WORK/"inherited136-release-v1-a/actual/native")]
 tool=payload["archive_tool"].encode()
 need(hashlib.sha1(b"blob "+str(len(tool)).encode()+b"\0"+tool).hexdigest()==TOOL_BLOB,"complete original frozen archiver")
 os.umask(0o077);CONTROL.mkdir(exist_ok=False)
 logs=CONTROL/"process";logs.mkdir()
 for fd,name in((1,"stdout"),(2,"stderr")):
  stream=os.open(str(logs/name),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.dup2(stream,fd);os.close(stream)
 dump(CONTROL/"payload.json",payload)
 (CONTROL/"program.py").write_bytes(Path(__file__).read_bytes())
 path=CONTROL/"archive_evidence.py";path.write_bytes(tool)
 A=types.ModuleType("complete2069_original_archive");A.__file__=str(path)
 exec(compile(tool,str(path),"exec",dont_inherit=True,optimize=0),A.__dict__)
 roots={"data":"/data","session":"/home/qian-qi/heptatorch-1b03-run","original":"/home/qian-qi/heptatorch-1b03-typed-vjp-src/tests/typed_view_vjp_common_v1","backward220":"/home/qian-qi/heptatorch-1b03-backward220-src","control":str(CONTROL)}
 includes=[
  "data/heptatorch-1b03-backward221-release-fixed-src",
  "data/heptatorch-1b03-backward221-src/reference148-v1",
  "data/heptatorch-1b03-backward221-src/processes/reference148-v1",
  "session/receipts/private-copy-manifest.json",
  "session/tools-recovered/stack-module-compiler","session/tools-recovered/stack-linker-session",
  "session/repo/tests/current_runtime_process.py","session/repo/tests/pinned_reference_custody.py",
  "session/repo/tests/rankn_float_copysign_v1/reference_environment.py",
  "original/support.py","original/original-manifest.json","original/original",
  "backward220/typed-backward136-reference-a","backward220/tests/typed_backward_leaf_v1",
  "control/payload.json","control/program.py","control/archive_evidence.py"]
 selected=0
 for selection in includes:
  parts=Path(selection).parts;p=Path(roots[parts[0]]).joinpath(*parts[1:]);need(p.exists(),"all selected inputs present")
  for q in([p]if p.is_file()else p.rglob("*")):
   st=q.lstat()
   need(not stat.S_ISLNK(st.st_mode),"no source symlinks")
   if stat.S_ISREG(st.st_mode):
    need(st.st_nlink==1,"no multiply linked input")
    selected+=st.st_size
   else:need(stat.S_ISDIR(st.st_mode),"ordinary selected file or directory")
 free=os.statvfs(CONTROL).f_bavail*os.statvfs(CONTROL).f_frsize
 need(selected<16*(1<<30)and free>=10*(1<<30)+4*selected,"complete tar/gzip/parts capacity budget")
 dump(logs/"selection-budget.json",dict(selected_file_bytes=selected,capacity_free=free,includes=includes))
 manifest=A.pack(OUTPUT,roots,includes);need(not manifest["missing_inputs"],"complete archive inputs")
 archive=OUTPUT/A.ARCHIVE
 with tarfile.open(archive,"r:")as tar:
  members=tar.getmembers();need(len(members)==len(manifest["members"]),"complete archive member population")
  for member,record in zip(members,manifest["members"]):
   need(member.name==record["path"]and member.mode==int(record["mode"],8)and member.uid==record["uid"]and member.gid==record["gid"],"member path/mode/ownership")
   parts=Path(member.name).parts;source=Path(roots[parts[0]]).joinpath(*parts[1:])
   if record["kind"]=="directory":
    need(member.isdir()and source.is_dir(),"whole directory");continue
   need(record["kind"]=="file"and member.isfile()and source.is_file()and not source.is_symlink(),"ordinary file")
   initial=source.stat();need(initial.st_nlink==1 and initial.st_size==record["size"]==member.size,"full source extent")
   h=hashlib.sha256();count=0
   with tar.extractfile(member)as inside,source.open("rb")as actual:
    while True:
     x,y=inside.read(1<<20),actual.read(1<<20);need(x==y,"every original byte: "+member.name)
     if not x:break
     h.update(x);count+=len(x)
   need(count==record["size"]and h.hexdigest()==record["sha256"]and A.identity(initial)==A.identity(source.stat()),"entire unchanged member")
 need(A.sha256_file(archive)==manifest["archive"]["sha256"],"whole uncompressed archive digest")
 compressed=OUTPUT/"complete2069-native148-inherited136.tar.gz"
 with compressed.open("xb")as target,gzip.GzipFile(filename="",mode="wb",fileobj=target,compresslevel=6,mtime=0)as z,archive.open("rb")as source:
  for chunk in iter(lambda:source.read(1<<20),b""):z.write(chunk)
 h=hashlib.sha256();count=0
 with gzip.open(compressed,"rb")as inside,archive.open("rb")as actual:
  while True:
   x,y=inside.read(1<<20),actual.read(1<<20);need(x==y,"complete decompressed stream")
   if not x:break
   h.update(x);count+=len(x)
 need(h.hexdigest()==manifest["archive"]["sha256"]and count==manifest["archive"]["size"],"whole gzip stream binds tar")
 archive_id=identity(compressed);parts=[]
 if archive_id["bytes"]<72*(1<<20):
  parts=[dict(index=0,path=str(compressed),offset=0,**archive_id)]
 else:
  with compressed.open("rb")as source:
   offset=0;index=0
   while True:
    chunk=source.read(64*(1<<20))
    if not chunk:break
    part=OUTPUT/(compressed.name+".part"+str(index).zfill(4))
    with part.open("xb")as f:f.write(chunk)
    part_id=identity(part);need(part_id==dict(bytes=len(chunk),sha256=hashlib.sha256(chunk).hexdigest()),"whole uploaded piece")
    parts.append(dict(index=index,path=str(part),offset=offset,**part_id));offset+=len(chunk);index+=1
  h=hashlib.sha256();count=0
  with compressed.open("rb")as original:
   for part in parts:
    need(part["offset"]==count,"exact contiguous piece interval")
    with Path(part["path"]).open("rb")as piece:
     for chunk in iter(lambda:piece.read(1<<20),b""):
      need(chunk==original.read(len(chunk)),"whole piece byte equality")
      h.update(chunk);count+=len(chunk)
   need(not original.read(1),"all original compressed bytes consumed")
  need(dict(bytes=count,sha256=h.hexdigest())==archive_id,"entire ordered pieces reconstruct exact gzip")
 result=dict(schema="heptatorch.typed-backward221.complete2069-archive.v1",status="PASS_COMPLETE2069_ALL_NATIVE_AND_RAW_ARCHIVE_BYTE_REPLAY",
  source_sha256=SOURCE,native_sha256=ELF,archive=dict(path=str(compressed),**archive_id),upload_parts=parts,
  uncompressed_archive=manifest["archive"],manifest=dict(path=str(OUTPUT/A.MANIFEST),**identity(OUTPUT/A.MANIFEST)),
  complete_actual_raw_record_checks=raw_checks,
  members=len(manifest["members"]),regular_files=sum(r["kind"]=="file"for r in manifest["members"]),
  uncompressed_file_bytes=sum(r.get("size",0)for r in manifest["members"]),missing_inputs=[],
  every_member_compared_byte_for_byte_to_original=True,entire_gzip_stream_compared_byte_for_byte=True,entire_upload_parts_compared_byte_for_byte=True,
  actual148_report=identity(WORK/"qualification148-release-v1-a/report.json"),actual148_counts=n["actual_counts"],actual148_frames=n["frames"],actual148_owner_observations=n["owner_observations"],actual148_fields=n["fields"],
  inherited136_report=identity(WORK/"inherited136-release-v1-a/report.json"),inherited136_counts=i.get("actual_counts"),
  complete120_before_after_identical=identity(after),reference_cases=148,inherited_reference_cases=136,
  original_frozen_inputs_and_predicates_unchanged=True,prior2067_complete_failures_archive_commit="d36265c0fec2e0ba55129de63286638459245779",
  prior2067_archive_sha256="57af05f89107b66f5e7cc5db90c2acc761bb94b911fb30be6644e8b1b2958bc1",
  bounded2069_runtime_qualified=True,ieee2071_runtime_qualification_inherited=False,full_pytorch_rewrite_complete=False,
  archive_github_upload_pending=True)
 dump(OUTPUT/"archive-readback.json",result)
 sums=[(archive_id["sha256"],compressed.name),(result["manifest"]["sha256"],A.MANIFEST),(identity(OUTPUT/"archive-readback.json")["sha256"],"archive-readback.json")]
 sums.extend((p["sha256"],Path(p["path"]).name)for p in parts if p["path"]!=str(compressed))
 with(OUTPUT/"COMPRESSED_SHA256SUMS").open("x")as f:f.writelines(digest+"  "+name+"\n"for digest,name in sums)
 print(json.dumps(result,sort_keys=True))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--payload",type=Path,required=True);a=p.parse_args()
 run(json.loads(a.payload.read_bytes()))
if __name__=="__main__":main()
