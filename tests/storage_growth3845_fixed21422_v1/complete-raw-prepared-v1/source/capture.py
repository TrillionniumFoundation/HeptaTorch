#!/usr/bin/env python3
"""Archive complete current controls and fixed21422 saved-native replay with an explicit complete parent-capture dependency."""
from pathlib import Path
import base64,hashlib,io,json,lzma,os,stat,tarfile,time
ROOTS={
 "integer":Path("/tmp/HeptaTorch-storage-growth3845-integer-H-v1"),
 "protocol":Path("/tmp/HeptaTorch-storage-growth3845-protocol-H-v1"),
 "legacy":Path("/tmp/HeptaTorch-storage-growth3845-legacy-matrix-H-v1"),
 "fixed_replay":Path("/tmp/HeptaTorch-storage-growth3845-fixed21422-complete-replay-H-v1"),
 "fixed_source":Path("/tmp/HeptaTorch-storage-growth3845-fixed21422-pure-H-v1"),
 "fixed_reference":Path("/tmp/HeptaTorch-storage-growth3845-fixed-reference-restoration-H-v1"),
 "resource":Path("/tmp/HeptaTorch-storage-growth3845-legacy-controls-H-v1"),
 "control_source":Path("/tmp/HeptaTorch-storage-growth3845-original-controls-H-v1"),
 "capture_source":Path("/tmp/HeptaTorch-storage-growth3845-complete-controls-source-H-v1"),
}
OUT=Path("/tmp/HeptaTorch-storage-growth3845-complete-controls-fixed21422-H-v1")
REPORTS=[(ROOTS["fixed_replay"]/"actual/inputs.json",7172262,"ed629d77b2ec2ed7f650e8e77932ce9477bb4894914337c7ee10889c87f85126")]
CURRENT_J=Path("/tmp/HeptaTorch-storage-growth3845-complete-admission-H-v1/actual/admission.json")
PARENT_CAPTURE=Path("/tmp/HeptaTorch-storage-growth3845-complete-old-new-evidence-H-v1")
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
  for path,original in r.items():
   row={k:original[k]for k in("bytes","sha256","mode")}
   row["physical_identity"]=original["physical"]
   assert path not in bound or bound[path]==row;bound[path]=row
 current_raw=read(CURRENT_J);assert pin(current_raw)==dict(bytes=13722031,sha256="eb0f27ccfc453aaabae40ae87f8836bb04392dc519391d4f1793ac5ff5ef8433")
 current=json.loads(current_raw)
 assert current["native"]==dict(bytes=13402112,sha256="033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67")
 assert current["units"]==31 and current["products_per_side"]==66 and current["processes"]==64 and current["external_call_sites"]==30961
 assert current["audit"]==dict(process_attempts=0,Torch_import_attempts=0) and len(current["inputs"])==4514
 reports={}
 for label,n,digest in[
  ("integer",2770,"8794d076adca034ccbfe4222dcb04deb7575fada7164170a7ea8ddd4adaf3b1b"),
  ("protocol",72086,"e1f51a16420b5c12f210f32dc0ea669783bc7522e45781afcd719789aa3d4964"),
  ("legacy",6134,"f580e2d95f7cbfa83ddb7031a64048b7ebcf156b7c1ef04a260ed288ce0c67d1"),
  ("fixed_replay",253122,"39eb8e1c8593e2b9ebe30eec2d1bd3f49e4ca50baaf8be06fc35826a799b7029")]:
  p=ROOTS[label]/"actual/report.json";raw=read(p);assert pin(raw)==dict(bytes=n,sha256=digest)
  r=json.loads(raw);reports[label]=r;roots[str(p)]=pin(raw);assert r["native"]==current["native"]
 assert reports["integer"]["counts"]["cases"]==reports["fixed_replay"]["counts"]["cases"]==21422
 assert reports["integer"]["counts"]==reports["fixed_replay"]["counts"] and reports["integer"]["historical_fixed_Torch_reference_missing"]is True
 assert reports["protocol"]["retained_original_refusals"]==109 and reports["protocol"]["changed_original_expectations"]==31
 assert reports["legacy"]["status"].startswith("PASS") and reports["fixed_replay"]["status"]=="PASS_COMPLETE21422_FIXED_TORCH_AND_EXPLICIT_PROTOCOL_SAVED_NATIVE_REPLAY"
 assert reports["fixed_replay"]["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
 resource_raw=read(ROOTS["resource"]/"actual/report.json")
 assert pin(resource_raw)==dict(bytes=6763,sha256="16a3cd91415f67b445dcb6b127ed6a98844675b7676ad34c3e135fa5da9e1257")
 resource=json.loads(resource_raw)
 assert resource["resource_frames"]==73 and resource["regular_frames"]==111 and resource["address_limit_bytes"]==25165824
 assert resource["actual_allocation_failures"]==resource["recovery_cases"]==12 and all(r["exit_code"]==0 for r in resource["processes"])
 old_index_raw=read(PARENT_CAPTURE/"archive-index.json")
 assert pin(old_index_raw)==dict(bytes=21436345,sha256="440e185b69c789f9020adc945afd565f62d90c54f5094b9ccf883046405e2518")
 old_index=json.loads(old_index_raw);old_rows={r["original_path"]:r for r in old_index["files"]}
 assert len(old_rows)==len(old_index["files"])==32879
 old_manifest_raw=read(PARENT_CAPTURE/"archive-manifest.json")
 assert pin(old_manifest_raw)==dict(bytes=266200,sha256="13c69cb2225b8ceb0ab771bdccd11c6a06108934717537ee9176e7f1c7542908")
 old_manifest=json.loads(old_manifest_raw)
 parent_archive=PARENT_CAPTURE/"complete-originals.tar.xz";pa=parent_archive.lstat()
 assert parent_archive.resolve(strict=True)==parent_archive and stat.S_ISREG(pa.st_mode)and pa.st_nlink==1
 parent_hash=hashlib.sha256();parent_size=0
 with parent_archive.open("rb")as f:
  assert identity(os.fstat(f.fileno()))==identity(pa)
  while True:
   chunk=f.read(1048576)
   if not chunk:break
   parent_hash.update(chunk);parent_size+=len(chunk)
  assert identity(os.fstat(f.fileno()))==identity(pa)
 assert identity(parent_archive.lstat())==identity(pa)
 parent_pin=dict(bytes=parent_size,sha256=parent_hash.hexdigest())
 assert parent_pin==old_manifest["archive"]==dict(bytes=592760280,sha256="ed208776e25da590709e0db334ec32db70ec0369b1f418b327f81293eed645ee")
 for path,row in current["inputs"].items():
  expected={k:row[k]for k in("bytes","sha256","mode")};expected["physical_identity"]=row["physical"]
  assert path in old_rows and {k:old_rows[path][k]for k in expected}==expected
  read(path,expected)
 external_parent=dict(archive=parent_pin,archive_path=str(parent_archive),archive_mode=stat.S_IMODE(pa.st_mode),archive_physical_identity=identity(pa),
  index=pin(old_index_raw),manifest=pin(old_manifest_raw),current_J=pin(current_raw),complete_parent_physical_inputs_rechecked=4514,
  all_current_parent_inputs_exactly_join_original_capture=True,old_archive_complete_bytes_verified=True,
  previous_archive_payload_included_here=False,previous_archive_is_required_for_full_cold_reconstruction=True,
  physical_identity_transfer_granted=False)
 roots[str(CURRENT_J)]=pin(current_raw)
 paths=set(bound)|{str(CURRENT_J),str(PARENT_CAPTURE/"archive-index.json"),str(PARENT_CAPTURE/"archive-manifest.json")}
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
 index={"schema":"heptatorch.storagegrowth3845.complete-controls-fixed21422.archive-index.v1",
  "source_reports":roots,"files":records,"file_count":len(records),"total_original_bytes":sum(x["bytes"]for x in records),
  "unique_content_count":len(contents),"unique_content_bytes":sum(map(len,contents.values())),
  "contents":{sha:pin(raw)for sha,raw in sorted(contents.items())},
  "whole_bytes_checked_before_deduplication":True,"each_original_physical_identity_and_mode_preserved":True,
  "physical_identity_transfer_granted":False,"original35_qualification_granted":False,
  "external_complete_parent_capture":external_parent,"all_current_three_regressions_and_fixed21422_pure_included":True,"previous_independent_integer_report_unchanged":True,"new_actual_fixed_Torch_strict21422_pass_preserved":True}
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
 report={"schema":"heptatorch.storagegrowth3845.complete-controls-fixed21422.archive-verification.v1",
  "status":"PASS_ALL_ORIGINAL_BYTES_MODES_AND_COMPLETE_XZ_TAR_READBACK",
  "files":len(records),"total_original_bytes":index["total_original_bytes"],"unique_contents":len(contents),
  "unique_content_bytes":index["unique_content_bytes"],"all_bound_inputs_revalidated":len(bound),"external_complete_parent_capture":external_parent,
  "archive":{"bytes":archive_size,"sha256":archive_hash.hexdigest()},"index":pin(index_raw),
  "xz_single_stream_CRC64_EOF_no_trailing_bytes":True,"uncompressed_tar_bytes":expanded,
  "all_tar_member_bytes_checked":True,"all_original_bytes_modes_and_identities_unchanged":True,
  "native_replayed_by_this_archiver":False,"Torch_executed":False,"elapsed_seconds":time.monotonic()-started}
 report_raw=js(report);(OUT/"verification.json").write_bytes(report_raw)
 manifest={"schema":"heptatorch.storagegrowth3845.complete-controls-fixed21422.parts.v1","archive":report["archive"],"index":pin(index_raw),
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
 (OUT/"publish-files.json").write_bytes(js({"schema":"heptatorch.storagegrowth3845.complete-controls-fixed21422.publication-files.v1","root":str(OUT),"files":publication}))
 print(json.dumps({**report,"parts":len(parts),"publication_files":len(publication),"root":str(OUT)},sort_keys=True),flush=True)
if __name__=="__main__":main()
