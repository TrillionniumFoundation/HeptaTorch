#!/usr/bin/env python3
"""Archive every original current35 execution output, wire frame, owner journal, and control."""
from pathlib import Path
import base64,hashlib,io,json,lzma,os,stat,tarfile,time
ROOTS={"execution":Path("/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2"),"capture_source":Path("/var/tmp/HeptaTorch-current35-native-wire-capture-H-v1")}
OUT=Path("/var/tmp/HeptaTorch-current35-complete-native-wire-originals-v1")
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
 expected={"/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2/actual-v1/report.json":{"bytes":438912,"sha256":"56ed7bcb64ef01b2963c7bacd52471f5999c698e9140cb41387796331a0eb245"},"/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2/actual-v1/loader-only/pure-loader-audit.json":{"bytes":406,"sha256":"252c5511c91e6857dde8ff4184fad468b01d34fd6b8ac78740825a7db8825f57"},"/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2/actual-v1/native/copied-controls/report.json":{"bytes":26841,"sha256":"9d986799ab37765f4ad912181466f1dbcd5e775d2debec0e19c0a0cac4042a48"},"/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2/actual-v1/native/observer-report.json":{"bytes":944324,"sha256":"3fc05f7556c459a3a4524e4134c85debc72a6f0c57dc506a977ba8ddc93dea64"},"/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2/actual-v1/native/original-report.json":{"bytes":3055454,"sha256":"5d70f85410c1440dc37c84ca565ea7df68542947da2249a34835e70c96ed02b9"},"/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2/actual-v1/native/report.json":{"bytes":54746,"sha256":"ef8c5bdbc6e944012a731a010e663215ea9bc2f0a9cc7d9eac7f824d3eb0b721"},"/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2/actual-v1/native/strict_report-execution/runner.stdout":{"bytes":380,"sha256":"7a27c93c4d7c4ece59be56eb0c1e7bf683b78df5b0405fdb3fb9a41269aaec23"}}
 for path,want in expected.items():
  raw=read(path);assert pin(raw)==want;roots[path]=pin(raw)
 base=ROOTS["execution"]/"actual-v1"
 terminal=json.loads(read(base/"report.json"));native=json.loads(read(base/"native/report.json"));original=json.loads(read(base/"native/original-report.json"))
 assert terminal["status"]=="PASS_ACTUAL_CURRENT35_COMPLETE_ORACLE_ASSEMBLY"and len(terminal["stages"])==2
 assert native["status"]==original["status"]=="PASS"and native["cases"]==original["cases"]==len(original["rows"])==35
 assert native["frames"]==6344 and native["compared_values"]==2590274 and native["positive_controls"]==4 and native["negative_controls"]==18
 assert native["oracle_provenance_checks"]==11 and native["preserved_explicit_state_version_differences"]==283 and native["failures"]==[]
 external_parent=dict(scope="every original current35 execution output, public wire, private owner journal and copied control",
  full_original_candidate_payload_included=False,full_cold_build_payload_included=False,
  native_image_unchanged="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057",
  parent_source_and_original33_outputs_preserved_separately=True,new_numerical_execution=False,
  full_original35_qualification_granted=False,physical_identity_transfer_granted=False)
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
 index={"schema":"heptatorch.current35.complete-native-wire-originals.archive-index.v1",
  "source_reports":roots,"files":records,"file_count":len(records),"total_original_bytes":sum(x["bytes"]for x in records),
  "unique_content_count":len(contents),"unique_content_bytes":sum(map(len,contents.values())),
  "contents":{sha:pin(raw)for sha,raw in sorted(contents.items())},
  "whole_bytes_checked_before_deduplication":True,"each_original_physical_identity_and_mode_preserved":True,
  "physical_identity_transfer_granted":False,"original35_qualification_granted":False,
  "external_candidate_scope":external_parent,"complete_original_current35_execution_outputs_included":True,"whole_public_wire_and_private_owner_journals_included":True,"numeric_execution_outputs_included":True}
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
 report={"schema":"heptatorch.current35.complete-native-wire-originals.archive-verification.v1",
  "status":"PASS_ALL_ORIGINAL_BYTES_MODES_AND_COMPLETE_XZ_TAR_READBACK",
  "files":len(records),"total_original_bytes":index["total_original_bytes"],"unique_contents":len(contents),
  "unique_content_bytes":index["unique_content_bytes"],"all_bound_inputs_revalidated":len(bound),"external_candidate_scope":external_parent,
  "archive":{"bytes":archive_size,"sha256":archive_hash.hexdigest()},"index":pin(index_raw),
  "xz_single_stream_CRC64_EOF_no_trailing_bytes":True,"uncompressed_tar_bytes":expanded,
  "all_tar_member_bytes_checked":True,"all_original_bytes_modes_and_identities_unchanged":True,
  "native_replayed_by_this_archiver":False,"Torch_executed":False,"elapsed_seconds":time.monotonic()-started}
 report_raw=js(report);(OUT/"verification.json").write_bytes(report_raw)
 manifest={"schema":"heptatorch.current35.complete-native-wire-originals.parts.v1","archive":report["archive"],"index":pin(index_raw),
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
 (OUT/"publish-files.json").write_bytes(js({"schema":"heptatorch.current35.complete-native-wire-originals.publication-files.v1","root":str(OUT),"files":publication}))
 print(json.dumps({**report,"parts":len(parts),"publication_files":len(publication),"root":str(OUT)},sort_keys=True),flush=True)
if __name__=="__main__":main()
