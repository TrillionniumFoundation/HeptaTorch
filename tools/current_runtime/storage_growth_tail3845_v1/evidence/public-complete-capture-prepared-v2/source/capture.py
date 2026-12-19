#!/usr/bin/env python3
"""Read-only complete fresh public3845 archive with both original physical-ledger formats explicitly bound."""
from pathlib import Path
import ast,base64,hashlib,io,json,lzma,os,stat,tarfile,time
ROOTS={
 "actual":Path("/tmp/HeptaTorch-public3845-entry-H-v1/actual"),
 "repository":Path("/tmp/HeptaTorch-storage-growth3845-portable-source-H-v1/repository"),
 "capture_source":Path("/tmp/HeptaTorch-public3845-complete-capture-source-H-v2"),
}
OUT=Path("/tmp/HeptaTorch-public3845-complete-originals-H-v2")
TOP=ROOTS["actual"]/"report.json"
CURRENT_J=ROOTS["actual"]/"current3845/actual/admission.json"
CURRENT_J_SOURCE=ROOTS["actual"]/"current3845/admission-package/admission.py"
TOP_SOURCE=ROOTS["repository"]/"tools/current_runtime/storage_growth_tail3845_v1/portable-retain800/build.py"
SOURCE=dict(bytes=12613081,sha256="096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6")
NATIVE=dict(bytes=13402112,sha256="033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67")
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
 bound={};roots={};binding_counts={}
 top_raw=read(TOP);assert pin(top_raw)==dict(bytes=441141,sha256="ffb89f09041415be0710c53c804799626d6fff03d7fd38918a699f6ceefe77bc")
 top=json.loads(top_raw);roots[str(TOP)]=pin(top_raw)
 assert top["status"]=="PASS_COMPLETE_FRESH3845_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION"
 assert top["source"]==SOURCE and top["native"]==NATIVE and top["functions"]==3845
 assert top["units"]==31 and top["paired_products"]==66 and top["compiler_linker_processes"]==64 and top["external_call_sites"]==30961
 assert top["repository_inputs"]==726 and len(top["inputs"])==736
 assert top["original_child_timeout_seconds"]==1200
 assert top["original_stage_timeout_seconds"]==dict(parent3844=30000,current3845=7200)
 assert top["unchanged_parent_stage_timeout_seconds"]==dict(parent3838=14400,saved3840=8400,current3844=7200)
 assert top["runtime_objects_reused"]is False
 assert all(top[k]is False for k in("Torch_executed","numerical_qualification_granted","original35_qualified","full_PyTorch_rewrite_complete"))
 assert [(p["name"],p["terminal"]["timeout_seconds"])for p in top["phases"]]==[("parent3844",30000),("current3845",7200)]
 for phase in top["phases"]:
  t=phase["terminal"]
  assert t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0
  assert not any(t[k]for k in("forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups"))
  assert 0<=t["elapsed_seconds"]<=t["timeout_seconds"]
 current_raw=read(CURRENT_J);assert pin(current_raw)==dict(bytes=13976605,sha256="849118735dcd4a4b08c8cc0aa764b377f3c6ce061556eb4831a305e6edd67623")
 current=json.loads(current_raw);roots[str(CURRENT_J)]=pin(current_raw)
 assert current["status"]=="PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION"
 assert current["source"]==SOURCE and current["native"]==NATIVE
 assert current["units"]==31 and current["products_per_side"]==66 and current["processes"]==64 and current["external_call_sites"]==30961
 assert current["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
 assert current["original_phase_timeout_seconds"]==1200 and current["original_global_patch_capacity"]==32768
 assert current["original_limits"]==top["original_limits"]
 assert all(current[k]is True for k in("all_actual_modes_and_executable_bits_verified","full_original_linker_frames_reconstructed","whole_object_stack_recomputed","all_inputs_whole_bytes_and_identity_rechecked"))
 assert all(current[k]is False for k in("new_native_executed","Torch_executed","numerical_qualification_granted","original35_qualified","full_PyTorch_rewrite_complete"))
 assert top["admission_report"]==str(CURRENT_J)and top["stages"]["current3845"]["admission_report"]==pin(current_raw)
 assert top["source_root"]==str(ROOTS["actual"]/"current3845/actual/source")
 assert top["build_root"]==str(ROOTS["actual"]/"current3845/actual/native")
 raw_j_source=read(CURRENT_J_SOURCE);assert pin(raw_j_source)==dict(bytes=19555,sha256="deb3e108af538b7c8cc6dde600ac7117ad93153ca0d9c89105a975e84cc70810")
 assert read(ROOTS["capture_source"]/"original-current-admission.py")==raw_j_source
 raw_top_source=read(TOP_SOURCE);assert pin(raw_top_source)==dict(bytes=15453,sha256="6cfad9078fdac02ce748d44ac183884aaee4a25f80f749c2ef45b69544872dc4")
 assert read(ROOTS["capture_source"]/"original-public-build.py")==raw_top_source
 def function(raw,name):
  found=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name]
  assert len(found)==1;return ast.dump(found[0],include_attributes=False)
 assert function(raw_j_source,"ident")==function(b"def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]","ident")
 assert function(raw_top_source,"physical")==function(b"def physical(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]","physical")
 def bind(path,original,physical):
  assert Path(path).is_absolute()and len(physical)==7 and all(type(n)is int for n in physical)
  row={k:original[k]for k in("bytes","sha256","mode")};row["physical_identity"]=physical
  assert physical[2]==row["bytes"]and stat.S_ISREG(physical[3])and stat.S_IMODE(physical[3])==row["mode"]and physical[4]==1
  assert path not in bound or bound[path]==row,(path,"conflicting whole original physical records")
  bound[path]=row
 for path,row in top["inputs"].items():
  v=row["physical"];assert len(v)==7
  bind(path,row,[v[0],v[1],v[4],v[2],v[3],v[5],v[6]])
 binding_counts["top_original_inputs"]=len(top["inputs"])
 for path,row in current["inputs"].items():bind(path,row,list(row["physical"]))
 binding_counts["current_J_original_inputs"]=len(current["inputs"])
 binding_counts["distinct_bound_inputs"]=len(bound)
 for path,row in bound.items():read(path,row)
 roots[str(CURRENT_J_SOURCE)]=pin(raw_j_source);roots[str(TOP_SOURCE)]=pin(raw_top_source)
 chain_evidence=dict(top_report=pin(top_raw),current_admission=pin(current_raw),current_admission_source=pin(raw_j_source),
  public_build_source=pin(raw_top_source),original_job_id="1a290372ee2-774e-9d0d",
  source=SOURCE,native=NATIVE,binding_counts=binding_counts,
  top_physical_layout=["dev","ino","st_mode","nlink","size","mtime_ns","ctime_ns"],
  admission_and_archive_physical_layout=["dev","ino","size","st_mode","nlink","mtime_ns","ctime_ns"],
  exact_top_to_archive_indices=[0,1,4,2,3,5,6],both_complete_source_function_ASTs_verified=True,
  every_original_bound_input_bytes_mode_identity_rechecked=True,physical_identity_transfer_granted=False,
  full_fresh_parent_and_current_roots_included=True,numerical_qualification_granted=False,original35_qualification_granted=False)
 paths=set(bound)|{str(TOP),str(CURRENT_J),str(CURRENT_J_SOURCE),str(TOP_SOURCE)}
 for root in ROOTS.values():
  assert root.resolve(strict=True)==root and root.is_dir()and not root.is_symlink()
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
 index={"schema":"heptatorch.storagegrowth3845.public-complete-chain.archive-index.v1",
  "source_reports":roots,"files":records,"file_count":len(records),"total_original_bytes":sum(x["bytes"]for x in records),
  "unique_content_count":len(contents),"unique_content_bytes":sum(map(len,contents.values())),
  "contents":{sha:pin(raw)for sha,raw in sorted(contents.items())},
  "whole_bytes_checked_before_deduplication":True,"each_original_physical_identity_and_mode_preserved":True,
  "physical_identity_transfer_granted":False,"original35_qualification_granted":False,
  "complete_public_chain_proof":chain_evidence,"all_fresh_parent_and_current_roots_included":True,"complete_original_top_and_current_admission_reports_preserved":True,"numerical_qualification_granted":False}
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
 report={"schema":"heptatorch.storagegrowth3845.public-complete-chain.archive-verification.v1",
  "status":"PASS_ALL_ORIGINAL_BYTES_MODES_AND_COMPLETE_XZ_TAR_READBACK",
  "files":len(records),"total_original_bytes":index["total_original_bytes"],"unique_contents":len(contents),
  "unique_content_bytes":index["unique_content_bytes"],"all_bound_inputs_revalidated":len(bound),"complete_public_chain_proof":chain_evidence,
  "archive":{"bytes":archive_size,"sha256":archive_hash.hexdigest()},"index":pin(index_raw),
  "xz_single_stream_CRC64_EOF_no_trailing_bytes":True,"uncompressed_tar_bytes":expanded,
  "all_tar_member_bytes_checked":True,"all_original_bytes_modes_and_identities_unchanged":True,
  "native_replayed_by_this_archiver":False,"Torch_executed":False,"elapsed_seconds":time.monotonic()-started}
 report_raw=js(report);(OUT/"verification.json").write_bytes(report_raw)
 manifest={"schema":"heptatorch.storagegrowth3845.public-complete-chain.parts.v1","archive":report["archive"],"index":pin(index_raw),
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
 (OUT/"publish-files.json").write_bytes(js({"schema":"heptatorch.storagegrowth3845.public-complete-chain.publication-files.v1","root":str(OUT),"files":publication}))
 print(json.dumps({**report,"parts":len(parts),"publication_files":len(publication),"root":str(OUT)},sort_keys=True),flush=True)
if __name__=="__main__":main()
