#!/usr/bin/env python3
"""Archive every closed current35 assembly/source output and the complete prior loader failure."""
from pathlib import Path
import base64,hashlib,io,json,lzma,os,stat,tarfile,time
ROOTS={
 "source":Path("/var/tmp/HeptaTorch-current35-complete-oracle-source-H-v1"),
 "inspection":Path("/var/tmp/HeptaTorch-current35-assembly-inspection-v1"),
 "failed_execution":Path("/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v1"),
 "capture_source":Path("/var/tmp/HeptaTorch-current35-assembly-source-capture-H-v1"),
}
OUT=Path("/var/tmp/HeptaTorch-current35-assembly-source-originals-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(x):return (json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def main():
 os.umask(0o022);OUT.mkdir(parents=True,exist_ok=False);started=time.monotonic();seen={}
 def read(path,expected=None):
  p=Path(path).absolute();a=p.lstat();assert p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1
  with p.open("rb")as f:
   s=os.fstat(f.fileno());b=f.read();t=os.fstat(f.fileno())
  assert identity(a)==identity(s)==identity(t)==identity(p.lstat())and len(b)==a.st_size
  row={**pin(b),"mode":stat.S_IMODE(a.st_mode),"physical_identity":identity(a)}
  if expected is not None:assert row==expected,(str(p),row,expected)
  if str(p)in seen:assert seen[str(p)]==row
  seen[str(p)]=row;return b
 bound={};roots={}
 for label,rel,n,digest in [
  ("source","actual-v1/report.json",3671,"c330f8de972b5df3ad9e2b293a0bcb74c08b88a561850a2b0081928752c446da"),
  ("source","actual-v1/original33/report.json",506430,"d0b90d3ad8058e805215b0d7b83fc81e29c099e4c9050300aeb1382deeaf8c34"),
  ("source","actual-v1/integrated/report.json",19184712,"ff6c31d261311fd0e7042d8da24fc12a8a570874aa0828c1fec7cb97da7cbfcf"),
  ("inspection","report.json",2532,"68d9f79e079cacc44fd510d707ee480ee1816b30650c85b7f69c4f55bf1ee0d1"),
  ("inspection","candidate-catalog.json",3948049,"f68b2bb0a17e0560fc0ede94d29869df34261ef44f55290bdd43259b14141dbc")]:
  p=ROOTS[label]/rel;raw=read(p);assert pin(raw)==dict(bytes=n,sha256=digest);roots[str(p)]=pin(raw)
 terminal=json.loads(read(ROOTS["source"]/"actual-v1/report.json"))
 assert terminal["status"]=="PASS_ALL_ORIGINAL33_SOURCE_GATES_ONLY"and terminal["original_stage_count"]==33 and terminal["failures"]==[]
 integration=json.loads(read(ROOTS["source"]/"actual-v1/integrated/report.json"))
 assert integration["status"]=="PASS_ALL206_COMPLETE_INVERSES_AND_COPIED_ORIGINAL_REFERENCE_INPUTS_ONLY"and len(integration["derived_files"])==18840
 assert integration["all206_original_files_verified"]is True and integration["actual_original_runtime_inverses_executed"]==52 and integration["all52_derivation_bytes_unchanged"]is True
 failed=json.loads(read(ROOTS["failed_execution"]/"actual-v1/report.json"))
 assert failed["status"]=="FAIL_ACTUAL_CURRENT35_ASSEMBLY_CHAIN"and len(failed["stages"])==1 and failed["stages"][0]["receipt"]["exit_code"]==1
 audit=json.loads(read(ROOTS["failed_execution"]/"actual-v1/loader-only/pure-loader-audit.json"))
 assert audit["audit"]==dict(process_attempts=0,Torch_import_attempts=0)and audit["status"]=="FAIL_COMPLETE_ORIGINAL_ORACLE_LOADER"
 external_parent=dict(scope="all complete source-preparation and failed-loader output roots only",full_original_candidate_payload_included=False,
  original_candidate=str(integration["basis_candidate"]),new_candidate=str(integration["candidate"]),native_image_unchanged="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057",
  numerical_qualification_granted=False,full_original35_qualification_granted=False,physical_identity_transfer_granted=False)
 paths=set(seen)
 for root in ROOTS.values():
  for p in root.rglob("*"):
   assert not p.is_symlink()
   if p.is_file():paths.add(str(p))
 for p in paths:assert not Path(p).is_relative_to(OUT)
 records=[];contents={}
 for i,path in enumerate(sorted(paths)):
  raw=read(path,bound.get(path));row=seen[path]
  if row["sha256"]in contents:assert contents[row["sha256"]]==raw
  else:contents[row["sha256"]]=raw
  logical=None
  for name,root in ROOTS.items():
   if Path(path).is_relative_to(root):logical=name+"/"+Path(path).relative_to(root).as_posix();break
  if logical is None:logical="bound-inputs/%04d/%s"%(i,Path(path).name)
  records.append({"original_path":path,"record_path":logical,"content":"content/"+row["sha256"],**row})
 index={"schema":"heptatorch.current35.assembly-source-originals.archive-index.v1",
  "source_reports":roots,"files":records,"file_count":len(records),"total_original_bytes":sum(x["bytes"]for x in records),
  "unique_content_count":len(contents),"unique_content_bytes":sum(map(len,contents.values())),
  "contents":{sha:pin(raw)for sha,raw in sorted(contents.items())},
  "whole_bytes_checked_before_deduplication":True,"each_original_physical_identity_and_mode_preserved":True,
  "physical_identity_transfer_granted":False,"original35_qualification_granted":False,
  "external_candidate_scope":external_parent,"complete_current35_assembly_and_original33_outputs_included":True,"complete_previous_loader_failure_retained":True,"numeric_execution_outputs_included":False}
 index_raw=js(index);(OUT/"archive-index.json").write_bytes(index_raw)
 archive=OUT/"complete-originals.tar.xz"
 with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3)as stream:
  with tarfile.open(fileobj=stream,mode="w|")as tar:
   for name,raw in [("archive-index.json",index_raw)]+[("content/"+sha,raw)for sha,raw in sorted(contents.items())]:
    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
    tar.addfile(info,io.BytesIO(raw))
 expected={"archive-index.json":index_raw}|{"content/"+sha:raw for sha,raw in contents.items()}
 got=set()
 with tarfile.open(archive,"r:xz")as tar:
  for member in tar:
   assert member.isfile()and member.name in expected and member.name not in got and member.mode==0o644
   raw=tar.extractfile(member).read();assert raw==expected[member.name]and member.size==len(raw);got.add(member.name)
 assert got==set(expected)
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);expanded=0
 with archive.open("rb")as stream:
  while True:
   data=stream.read(65536)
   if not data:break
   assert not decoder.eof
   expanded+=len(decoder.decompress(data,max_length=65536))
   while not decoder.needs_input and not decoder.eof:expanded+=len(decoder.decompress(b"",max_length=65536))
   if decoder.eof:assert not decoder.unused_data and stream.read()==b""
 assert decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64
 for path,row in list(seen.items()):read(path,row)
 parts=[];archive_hash=hashlib.sha256();archive_size=0
 with archive.open("rb")as f:
  i=0
  while True:
   raw=f.read(524288)
   if not raw:break
   archive_hash.update(raw);archive_size+=len(raw);body=base64.b64encode(raw)+b"\n";name="archive-part-%04d.b64"%i
   (OUT/name).write_bytes(body);assert base64.b64decode(body,validate=False)==raw
   parts.append({"path":name,"raw":pin(raw),"encoded":pin(body)});i+=1
 report={"schema":"heptatorch.current35.assembly-source-originals.archive-verification.v1",
  "status":"PASS_ALL_ORIGINAL_BYTES_MODES_AND_COMPLETE_XZ_TAR_READBACK",
  "files":len(records),"total_original_bytes":index["total_original_bytes"],"unique_contents":len(contents),
  "unique_content_bytes":index["unique_content_bytes"],"all_bound_inputs_revalidated":len(bound),"external_candidate_scope":external_parent,
  "archive":{"bytes":archive_size,"sha256":archive_hash.hexdigest()},"index":pin(index_raw),
  "xz_single_stream_CRC64_EOF_no_trailing_bytes":True,"uncompressed_tar_bytes":expanded,
  "all_tar_member_bytes_checked":True,"all_original_bytes_modes_and_identities_unchanged":True,
  "native_replayed_by_this_archiver":False,"Torch_executed":False,"elapsed_seconds":time.monotonic()-started}
 report_raw=js(report);(OUT/"verification.json").write_bytes(report_raw)
 manifest={"schema":"heptatorch.current35.assembly-source-originals.parts.v1","archive":report["archive"],"index":pin(index_raw),
  "verification":pin(report_raw),"parts":parts,"original_files":len(records)}
 (OUT/"archive-manifest.json").write_bytes(js(manifest))
 publication={}
 for p in sorted(OUT.iterdir()):
  if p.name in("complete-originals.tar.xz","archive-index.json")and p.stat().st_size>1048576:continue
  if p.name=="complete-originals.tar.xz":continue
  b=p.read_bytes();assert len(b)<=1048576
  publication[p.name]={**pin(b),"git_blob":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),"mode":"100644"}
 if len(index_raw)>1048576:
  for n,start in enumerate(range(0,len(index_raw),524288)):
   b=base64.b64encode(index_raw[start:start+524288])+b"\n";name="index-part-%04d.b64"%n;(OUT/name).write_bytes(b)
   publication[name]={**pin(b),"git_blob":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),"mode":"100644"}
 (OUT/"publish-files.json").write_bytes(js({"schema":"heptatorch.current35.assembly-source-originals.publication-files.v1","root":str(OUT),"files":publication}))
 print(json.dumps({**report,"parts":len(parts),"publication_files":len(publication),"root":str(OUT)},sort_keys=True),flush=True)
if __name__=="__main__":main()
