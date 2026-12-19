#!/usr/bin/env python3
"""Archive exact complete capacity-native and public-replay files without repeating work."""
from pathlib import Path
import base64,hashlib,io,json,lzma,os,stat,tarfile,time
ROOTS={
 "native":Path("/tmp/HeptaTorch-capacity-refinement3838-native-H-v2"),
 "replay":Path("/tmp/HeptaTorch-capacity-refinement3838-public-replay-H-v1")}
OUT=Path("/tmp/HeptaTorch-capacity-refinement3838-complete-evidence-H-v1")
REPORTS=[
 (ROOTS["native"]/"actual/report.json",203101,"923a8da4b1f9c9b425bb3baa7839ce71ce536840c115342676be8e7790406f66"),
 (ROOTS["replay"]/"actual/replay/report.json",772663,"d11be0aefd90a9536b4ef3bed08d869a3d0ed5f5cd0cf78e47a535b4f41b9194")]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(x):return (json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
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
 for p,n,sha in REPORTS:
  b=read(p);assert pin(b)=={"bytes":n,"sha256":sha};r=json.loads(b);roots[str(p)]=pin(b)
  for path,row in r["inputs"].items():
   assert path not in bound or bound[path]==row;bound[path]=row
 native=json.loads(read(REPORTS[0][0]));replay=json.loads(read(REPORTS[1][0]))
 assert native["status"]=="PASS_UNCHANGED_BODY_PAIRED_NATIVE_AND_ACTUAL_RELOCATION_CAPACITY"and native["actual_external_relocations"]==30805
 assert replay["status"]=="PASS_EXACT_COMPLETE_PUBLIC_RAW_REPLAY"and replay["sessions"]==112 and replay["frames"]==3539 and replay["difference_count"]==0
 paths=set(bound)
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
 index={"schema":"heptatorch.complete-capacity-native-public-replay.archive-index.v1",
  "source_reports":roots,"files":records,"file_count":len(records),"total_original_bytes":sum(x["bytes"]for x in records),
  "unique_content_count":len(contents),"unique_content_bytes":sum(map(len,contents.values())),
  "contents":{sha:pin(raw)for sha,raw in sorted(contents.items())},
  "whole_bytes_checked_before_deduplication":True,"each_original_physical_identity_and_mode_preserved":True,
  "physical_identity_transfer_granted":False,"original35_qualification_granted":False,
  "baseline_six_AD84_failures_preserved":[72,73,74,75,76,77]}
 index_raw=js(index);(OUT/"archive-index.json").write_bytes(index_raw)
 archive=OUT/"complete-originals.tar.xz"
 with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)as stream:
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
 report={"schema":"heptatorch.complete-capacity-native-public-replay.archive-verification.v1",
  "status":"PASS_ALL_ORIGINAL_BYTES_MODES_AND_COMPLETE_XZ_TAR_READBACK",
  "files":len(records),"total_original_bytes":index["total_original_bytes"],"unique_contents":len(contents),
  "unique_content_bytes":index["unique_content_bytes"],"all_bound_inputs_revalidated":len(bound),
  "archive":{"bytes":archive_size,"sha256":archive_hash.hexdigest()},"index":pin(index_raw),
  "xz_single_stream_CRC64_EOF_no_trailing_bytes":True,"uncompressed_tar_bytes":expanded,
  "all_tar_member_bytes_checked":True,"all_original_bytes_modes_and_identities_unchanged":True,
  "native_replayed_by_this_archiver":False,"Torch_executed":False,"elapsed_seconds":time.monotonic()-started}
 report_raw=js(report);(OUT/"verification.json").write_bytes(report_raw)
 manifest={"schema":"heptatorch.capacity-complete-archive.parts.v1","archive":report["archive"],"index":pin(index_raw),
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
 (OUT/"publish-files.json").write_bytes(js({"schema":"heptatorch.capacity-complete-archive.publication-files.v1","root":str(OUT),"files":publication}))
 print(json.dumps({**report,"parts":len(parts),"publication_files":len(publication),"root":str(OUT)},sort_keys=True),flush=True)
if __name__=="__main__":main()
