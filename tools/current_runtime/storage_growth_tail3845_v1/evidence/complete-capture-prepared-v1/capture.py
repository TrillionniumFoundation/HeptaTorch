#!/usr/bin/env python3
"""Archive exact old failed/successful controls, full current cold/J and original24MiB success without repeating work."""
from pathlib import Path
import base64,hashlib,io,json,lzma,os,stat,tarfile,time
ROOTS={
 'old-integer':Path('/tmp/HeptaTorch-cumprod3844-integer-H-v1'),
 'old-protocol':Path('/tmp/HeptaTorch-cumprod3844-protocol-H-v1'),
 'old-matrix-timeout':Path('/tmp/HeptaTorch-cumprod3844-legacy-matrix-H-v1'),
 'old-resource-failure':Path('/tmp/HeptaTorch-cumprod3844-legacy-controls-H-v1'),
 'old-control-sources':Path('/tmp/HeptaTorch-cumprod3844-original-controls-H-v1'),
 'original-legacy-reference':Path('/tmp/HeptaTorch-cumprod3844-legacy156-reference-restoration-H-v1/restored/reference'),
 'current-native':Path('/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1'),
 'current-J':Path('/tmp/HeptaTorch-storage-growth3845-complete-admission-H-v1'),
 'current-resource-pass':Path('/tmp/HeptaTorch-storage-growth3845-legacy-controls-H-v1'),
 'current-control-sources':Path('/tmp/HeptaTorch-storage-growth3845-original-controls-H-v1'),
}
OUT=Path("/tmp/HeptaTorch-storage-growth3845-complete-old-new-evidence-H-v1")
REPORTS=[
 (ROOTS["current-J"]/"actual/admission.json",13722031,"eb0f27ccfc453aaabae40ae87f8836bb04392dc519391d4f1793ac5ff5ef8433"),
 (Path("/tmp/HeptaTorch-cumprod3844-complete-admission-H-v1/actual/admission.json"),9835129,"328f2ed454426c09ee8f16868bc21fb153d293d71b12514972d2a848085b58b1")]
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
 for p,n,sha in REPORTS:
  b=read(p);assert pin(b)=={"bytes":n,"sha256":sha};r=json.loads(b);roots[str(p)]=pin(b)
  for path,original in r["inputs"].items():
   row={k:original[k]for k in("bytes","sha256","mode")}
   row["physical_identity"]=original["physical"]
   assert path not in bound or bound[path]==row;bound[path]=row
 current=json.loads(read(REPORTS[0][0]));previous=json.loads(read(REPORTS[1][0]))
 assert current["native"]==dict(bytes=13402112,sha256="033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67")
 assert current["units"]==31 and current["products_per_side"]==66 and current["processes"]==64 and current["external_call_sites"]==30961
 assert current["audit"]==dict(process_attempts=0,Torch_import_attempts=0) and len(current["inputs"])==4514
 resource_raw=read(ROOTS["current-resource-pass"]/"actual/report.json")
 assert pin(resource_raw)==dict(bytes=6763,sha256="16a3cd91415f67b445dcb6b127ed6a98844675b7676ad34c3e135fa5da9e1257")
 resource=json.loads(resource_raw)
 assert resource["resource_frames"]==73 and resource["regular_frames"]==111 and resource["address_limit_bytes"]==25165824
 assert resource["actual_allocation_failures"]==resource["recovery_cases"]==12 and all(r["exit_code"]==0 for r in resource["processes"])
 for label in ("old-matrix-timeout","old-resource-failure"):
  assert json.loads(read(ROOTS[label]/"failure.json"))["status"]=="FAIL"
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
 index={"schema":"heptatorch.storagegrowth3845.complete-old-new.archive-index.v1",
  "source_reports":roots,"files":records,"file_count":len(records),"total_original_bytes":sum(x["bytes"]for x in records),
  "unique_content_count":len(contents),"unique_content_bytes":sum(map(len,contents.values())),
  "contents":{sha:pin(raw)for sha,raw in sorted(contents.items())},
  "whole_bytes_checked_before_deduplication":True,"each_original_physical_identity_and_mode_preserved":True,
  "physical_identity_transfer_granted":False,"original35_qualification_granted":False,
  "old_resource_release_failure_and_matrix_timeout_preserved":True,"historical21422_Torch_reference_missing":True,"later3845_three_regressions_not_in_this_capture":True}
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
 report={"schema":"heptatorch.storagegrowth3845.complete-old-new.archive-verification.v1",
  "status":"PASS_ALL_ORIGINAL_BYTES_MODES_AND_COMPLETE_XZ_TAR_READBACK",
  "files":len(records),"total_original_bytes":index["total_original_bytes"],"unique_contents":len(contents),
  "unique_content_bytes":index["unique_content_bytes"],"all_bound_inputs_revalidated":len(bound),
  "archive":{"bytes":archive_size,"sha256":archive_hash.hexdigest()},"index":pin(index_raw),
  "xz_single_stream_CRC64_EOF_no_trailing_bytes":True,"uncompressed_tar_bytes":expanded,
  "all_tar_member_bytes_checked":True,"all_original_bytes_modes_and_identities_unchanged":True,
  "native_replayed_by_this_archiver":False,"Torch_executed":False,"elapsed_seconds":time.monotonic()-started}
 report_raw=js(report);(OUT/"verification.json").write_bytes(report_raw)
 manifest={"schema":"heptatorch.storagegrowth3845.complete-old-new.parts.v1","archive":report["archive"],"index":pin(index_raw),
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
 (OUT/"publish-files.json").write_bytes(js({"schema":"heptatorch.storagegrowth3845.complete-old-new.publication-files.v1","root":str(OUT),"files":publication}))
 print(json.dumps({**report,"parts":len(parts),"publication_files":len(publication),"root":str(OUT)},sort_keys=True),flush=True)
if __name__=="__main__":main()
