#!/usr/bin/env python3
"""Lossless deterministic archive of the complete completed4014 reference directory."""
from pathlib import Path
import hashlib,io,json,lzma,os,stat,tarfile
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"
S=B/"integrated-activation1119/cross-ops-reference-v1"
O=B/"integrated-activation1119/cross-ops-reference-complete-v1"
E=R/"evidence/activation1119-mixed-source-and-reference-20261210/complete-reference"
sha=lambda b:hashlib.sha256(b).hexdigest()
data=lambda v:(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 os.chmod(p,0o644)
def identity(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"private regular evidence")
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z) and n==a.st_size,"stable complete file")
 return dict(bytes=n,sha256=h.hexdigest(),mode=a.st_mode&0o777)
need(not O.exists() and not E.exists(),"fresh complete reference archive")
O.mkdir(parents=True);E.mkdir(parents=True)
records=[]
for p in sorted(S.rglob("*")):
 if p.is_dir():need(not p.is_symlink(),"no linked directory");continue
 rel=str(p.relative_to(S));row=identity(p);row.update(path="cross-ops-reference-v1/"+rel,relative_path=rel)
 records.append(row)
need(len(records)==815 and sum(r["bytes"] for r in records)==185412683,"complete fixed reference directory census")
by_rel={r["relative_path"]:r for r in records}
need(by_rel["reference.jsonl"]["sha256"]=="76556ad03252711ebb11d69e58e19d0a9971a12d87a597d554548eb24ca8612a"
 and by_rel["source-input-manifest.json"]["sha256"]=="1311190bc065ec7853d1ee62b75d706ccfb169016b6c11b1f12deae265e72a70","exact4014 rows and source manifest")
inputs=json.loads((S/"source-input-manifest.json").read_bytes())
need(len(inputs)==956,"all source bindings")
for origin,row in inputs.items():
 snap=row["snapshot"];need(snap in by_rel and by_rel[snap]["sha256"]==row["sha256"] and by_rel[snap]["bytes"]==row["bytes"],"every captured source binding")
manifest=dict(schema="heptatorch.cross4014.complete-reference-members.v1",source_root=str(S),file_count=len(records),original_file_bytes=sum(r["bytes"] for r in records),
 source_manifest_entries=len(inputs),all_source_manifest_snapshot_bytes_included=True,all_reference_directory_regular_files_included=True,
 actual_reference_cases=4014,successful_backward_rounds=5826,saved_version_refusals=1082,backward_attempts=6908,
 native_executed_by_archiver=False,Torch_executed_by_archiver=False,qualification_rerun=False,
 archive_format="PAX tar: source members sorted by relative path, then fixed member manifest; uid/gid0, empty user/group, mtime0, original file modes; XZ preset6 CRC64",
 files=records)
manifest_raw=data(manifest);put(O/"complete-reference-evidence-manifest.json",manifest_raw);put(E/"complete-reference-evidence-manifest.json",manifest_raw)
archive=O/"complete-reference-evidence.tar.xz"
def header(name,size,mode):
 ti=tarfile.TarInfo(name);ti.size=size;ti.mode=mode;ti.uid=0;ti.gid=0;ti.uname="";ti.gname="";ti.mtime=0;ti.pax_headers={};return ti
with lzma.open(archive,"xb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6) as compressed:
 with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
  for row in records:
   with (S/row["relative_path"]).open("rb") as f:tar.addfile(header(row["path"],row["bytes"],row["mode"]),f)
  tar.addfile(header("complete-reference-evidence-manifest.json",len(manifest_raw),0o644),io.BytesIO(manifest_raw))
expected={r["path"]:dict(bytes=r["bytes"],sha256=r["sha256"],mode=r["mode"]) for r in records}
expected["complete-reference-evidence-manifest.json"]=dict(bytes=len(manifest_raw),sha256=sha(manifest_raw),mode=0o644)
seen=set();decoded=0
with tarfile.open(archive,mode="r|xz") as tar:
 for item in tar:
  need(item.isfile() and item.name in expected and item.name not in seen,"exact regular archive membership")
  row=expected[item.name];need(item.size==row["bytes"] and item.mode==row["mode"] and item.uid==item.gid==0 and item.mtime==0 and item.uname==item.gname=="","all member header fields")
  h=hashlib.sha256();n=0
  with tar.extractfile(item) as stream:
   while True:
    block=stream.read(1048576)
    if not block:break
    h.update(block);n+=len(block)
  need(n==row["bytes"] and h.hexdigest()==row["sha256"],"whole decoded member bytes");seen.add(item.name);decoded+=n
need(seen==set(expected),"all archive members consumed")
for row in records:need(identity(S/row["relative_path"])=={k:row[k] for k in ("bytes","sha256","mode")},"original evidence unchanged after archive")
archive_id=identity(archive)
parts=[];whole=hashlib.sha256();offset=0
with archive.open("rb") as f:
 for index in range((archive_id["bytes"]+8999999)//9000000):
  raw=f.read(9000000);need(raw and len(raw)<=9000000,"bounded raw split")
  name="complete-reference-evidence.tar.xz.part-%04d"%index
  put(E/name,raw);put(O/name,raw);whole.update(raw)
  blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
  parts.append(dict(index=index,path=str((E/name).relative_to(R)),physical_path=str(E/name),bytes=len(raw),offset=offset,sha256=sha(raw),git_blob_sha1=blob,mode="100644"));offset+=len(raw)
 need(not f.read(1),"all compressed bytes split")
need(offset==archive_id["bytes"] and whole.hexdigest()==archive_id["sha256"],"split concatenation exact")
split=dict(schema="heptatorch.complete-reference-lossless-split.v1",archive_filename=archive.name,archive_bytes=archive_id["bytes"],archive_sha256=archive_id["sha256"],
 archive_physical_path=str(archive),max_part_bytes=9000000,parts=parts,member_manifest_path=str((E/"complete-reference-evidence-manifest.json").relative_to(R)),member_manifest_sha256=sha(manifest_raw),
 original_reference_files=815,archive_members=len(expected),decoded_archive_member_bytes=decoded,all_original_reference_directory_files_included=True,
 all_archive_members_roundtrip_bytes_modes_sha256_verified=True,original_reference_files_rehashed_unchanged=True,
 full_reference_rows_and_source_snapshots_included=True,Git_blobs_created=False)
put(O/"split-manifest.json",data(split));put(E/"split-manifest.json",data(split))
report=dict(status="PASS_COMPLETE_FIXED_REFERENCE_ARCHIVE_AND_ALL_MEMBERS_ROUNDTRIP_ONLY",archive_sha256=archive_id["sha256"],archive_bytes=archive_id["bytes"],
 original_reference_files=815,original_reference_bytes=185412683,archive_members=len(expected),decoded_archive_bytes=decoded,source_manifest_entries=956,
 reference_rows_sha256=by_rel["reference.jsonl"]["sha256"],source_manifest_sha256=by_rel["source-input-manifest.json"]["sha256"],
 manifest_sha256=sha(manifest_raw),split_manifest_sha256=sha(data(split)),parts=len(parts),whole_coverage=True,all_roundtrip_hashes_modes_lengths_exact=True,
 qualification_rerun=False,native_executed=False,Torch_executed=False,compiler_executed=False)
put(O/"report.json",data(report));put(E/"archive-report.json",data(report));print(json.dumps(report,sort_keys=True),flush=True)
