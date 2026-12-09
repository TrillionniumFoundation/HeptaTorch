#!/usr/bin/env python3
"""Verify one complete empty-view evidence archive without extracting its members."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path, PurePosixPath
import re
import tarfile
import tempfile

SOURCE="3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9"
NATIVE="cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"
CRITICAL={
 "raw/original-eight/report.json":"43b626b2527b5879b315ba814e61b6df6a89a698a47a552508ee956536965ac8",
 "raw/native-lifecycle/report.json":"aa5f6d86c5120e3ce6573d26bed3e0c49f7f4262c7f520f4c3d3c0e1e5e002f6",
 "raw/native-replay/report.json":"d1263369e9a7f99cd5ae074b47648d55e0746bda9e8a7ca1d5b878c240c74cf2",
 "raw/reference/report.json":"ab94d2d5696209603a536d5fe126b7ba204418cef37d91172984cd7049932ac0",
 "raw/comparison/report.json":"7909ddff13e77a0486963f95231086119eb60f1e5c1c39710cdb3d9cd773f988",
 "raw/parent-bounds/report.json":"f3d45af42e1de0689197ea653ece0ad04329b42f26394ccf333bae9acb3f7144",
}
COUNTS={"cases":188,"positive_cases":148,"version_cases":32,"bounds_cases":8,
 "backward_successes":460,"saved_version_refusals":64,"nonempty_bounds_refusals":7,"stale_handle_refusals":752}

def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(name):
 p=PurePosixPath(name)
 return bool(name) and not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--archive",required=True,type=Path)
 p.add_argument("--expected-sha256",required=True)
 p.add_argument("--output",required=True,type=Path)
 p.add_argument("--scratch-directory",type=Path)
 a=p.parse_args()
 need(re.fullmatch("[0-9a-f]{64}",a.expected_sha256) is not None,"explicit trusted archive SHA256")
 need(not a.archive.is_symlink(),"archive symlink refused")
 archive_hash=hashlib.sha256();archive_bytes=0;tar_bytes=0
 with tempfile.TemporaryFile(dir=a.scratch_directory) as unpacked:
  decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
  with a.archive.open("rb") as source:
   while True:
    compressed=source.read(1<<20)
    if not compressed:break
    need(not decoder.eof,"no concatenated XZ stream or trailing compressed bytes")
    archive_hash.update(compressed);archive_bytes+=len(compressed)
    pending=compressed
    while True:
     raw=decoder.decompress(pending,max_length=1<<20);pending=b""
     unpacked.write(raw);tar_bytes+=len(raw)
     need(tar_bytes<=8*(1<<30),"bounded complete uncompressed TAR")
     if decoder.eof:
      need(not decoder.unused_data,"exactly one complete XZ stream")
      break
     if decoder.needs_input:break
  need(decoder.eof and archive_hash.hexdigest()==a.expected_sha256,"complete archive EOF and trusted SHA256")
  unpacked.seek(0);table={};cache={};owner_raw={};last_end=0
  with tarfile.open(fileobj=unpacked,mode="r:") as tar:
   first=tar.next()
   need(first is not None and first.name=="BUNDLE-MANIFEST.json" and first.isfile()
        and first.size<=32*(1<<20),"first bounded manifest member")
   manifest_raw=tar.extractfile(first).read();manifest=json.loads(manifest_raw)
   need(manifest["schema"]=="heptatorch.empty-saved-view.complete-evidence.v1"
        and manifest["source_sha256"]==SOURCE and manifest["native_sha256"]==NATIVE,
        "dedicated full evidence manifest")
   expected=manifest["entries"]
   need(isinstance(expected,dict) and 1<=len(expected)<=100000
        and all(canonical(name) for name in expected),"complete normalized unique member map")
   need(manifest["critical_sha256"]==CRITICAL,"all authoritative report identities remain fixed")
   while first is not None:
    member=first
    need(member.isfile() and member.type in (tarfile.REGTYPE,tarfile.AREGTYPE)
         and canonical(member.name) and member.name not in table
         and member.offset==last_end and not member.pax_headers
         and member.uid==member.gid==member.mtime==0
         and member.uname==member.gname=="","one regular canonical USTAR member at the exact next header")
    data=tar.extractfile(member);digest=hashlib.sha256();size=0;parts=[]
    retain=member.name in CRITICAL or member.name in (
      "raw/native-lifecycle/owner-manifest.json","raw/native-lifecycle/case-results.jsonl",
      "raw/reference/case-results.jsonl") or member.name.endswith(".owner.xz")
    while True:
     block=data.read(1<<20)
     if not block:break
     digest.update(block);size+=len(block)
     if retain:parts.append(block)
    need(size==member.size,"every actual complete member")
    observed=dict(bytes=size,sha256=digest.hexdigest(),mode=member.mode)
    if member.name=="BUNDLE-MANIFEST.json":
     need(observed==dict(bytes=len(manifest_raw),sha256=sha(manifest_raw),mode=0o444),"exact manifest bytes")
    else:need(member.name in expected and observed==expected[member.name],"every member SHA256, size and mode: "+member.name)
    table[member.name]=observed
    if retain:
     raw=b"".join(parts)
     if member.name.endswith(".owner.xz"):
      token=PurePosixPath(member.name).name.removesuffix(".owner.xz")
      need(re.fullmatch("[0-9a-f]{64}",token) is not None,"raw owner identity in its filename")
      dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
      owner=dec.decompress(raw,max_length=67108865)
      need(dec.eof and not dec.unused_data and len(owner)<=67108864 and sha(owner)==token,
           "single XZ and complete physical owner raw SHA")
      owner_raw[member.name]=dict(bytes=len(owner),sha256=token)
     else:cache[member.name]=raw
    padding=(-member.size)%512
    unpacked.seek(member.offset_data+member.size)
    need(unpacked.read(padding)==bytes(padding),"zero member padding")
    last_end=member.offset_data+member.size+padding
    first=tar.next()
  need(set(table)==set(expected)|{"BUNDLE-MANIFEST.json"},"entire exact member census")
  unpacked.seek(last_end);tail_size=0
  while True:
   block=unpacked.read(1<<20)
   if not block:break
   need(block==bytes(len(block)),"no hidden nonzero TAR tail")
   tail_size+=len(block)
  need(tail_size>=1024 and tar_bytes%512==0,"complete zero TAR terminator and tail")
  for path,digest in CRITICAL.items():need(table[path]["sha256"]==digest,"bound original successful report")
  for index in (1,2):
   prefix="raw/cold-build/native-"+str(index)+"/"
   need(table[prefix+"runtime.hepta"]["sha256"]==SOURCE
        and table[prefix+"heptatorch"]["sha256"]==NATIVE
        and table[prefix+"heptatorch"]["mode"]==0o500,"both original cold source/ELF byte identities")
  n=json.loads(cache["raw/native-lifecycle/report.json"])
  r=json.loads(cache["raw/reference/report.json"])
  c=json.loads(cache["raw/comparison/report.json"])
  w=json.loads(cache["raw/original-eight/report.json"])
  need(n["counts"]==COUNTS and n["frames"]==7794 and n["native_processes"]==188
       and r["counts"]=={k:v for k,v in COUNTS.items() if k!="stale_handle_refusals"}
       and c["counts"]==COUNTS and c["status"]=="PASS_ALL_188_NATIVE_STRICT_TORCH_AND_PHYSICAL_REPLAY"
       and c["native_report_sha256"]==CRITICAL["raw/native-lifecycle/report.json"]
       and c["native_replay_report_sha256"]==CRITICAL["raw/native-replay/report.json"]
       and c["strict_reference_report_sha256"]==CRITICAL["raw/reference/report.json"],
       "complete successful native/reference/replay report chain")
  need(w["cases"]==8 and w["frames"]==100 and w["whole_file_inverse_exact"]
       and w["output_release_success_required"] and w["source_sha256"]==SOURCE and w["native_sha256"]==NATIVE,
       "unchanged original eight-witness successor chain")
  owner_manifest=json.loads(cache["raw/native-lifecycle/owner-manifest.json"])
  need(len(owner_manifest["files"])==1844,"all successful physical owner snapshots")
  for digest,row in owner_manifest["files"].items():
   path="raw/native-lifecycle/"+row["path"]
   need(owner_raw[path]==dict(bytes=row["bytes"],sha256=digest)
        and table[path]["bytes"]==row["compressed_bytes"]
        and table[path]["sha256"]==row["compressed_sha256"],"all complete owner raw and packed byte identities")
  native=[json.loads(line) for line in cache["raw/native-lifecycle/case-results.jsonl"].splitlines()]
  reference=[json.loads(line) for line in cache["raw/reference/case-results.jsonl"].splitlines()]
  need(len(native)==len(reference)==188,"every actual native/reference result row archived")
  for index,(x,y) in enumerate(zip(native,reference)):
   need(x["index"]==y["index"]==index and x["name"]==y["name"] and x["family"]==y["family"],"same exact indexed case")
   for key in ("rounds","backward_successes","saved_version_refusals","nonempty_bounds_refusals"):
    need(x[key]==y[key],"exact actual native/strict-reference observations")
  result=dict(schema="heptatorch.empty-saved-view.complete-archive-verification.v1",
   status="PASS_COMPLETE_ARCHIVE_AND_BOUND_REPORT_CHAIN",archive_sha256=a.expected_sha256,
   archive_bytes=archive_bytes,uncompressed_tar_bytes=tar_bytes,manifest_sha256=sha(manifest_raw),
   files=len(expected),member_count=len(table),file_bytes=sum(v["bytes"] for v in expected.values()),
   single_XZ_stream=True,complete_XZ_EOF=True,zero_member_padding=True,zero_TAR_tail=True,
   all_member_sha256_size_mode_verified=True,all_compressed_owner_raw_sha256_verified=True,
   owner_files=len(owner_raw),owner_raw_bytes=sum(v["bytes"] for v in owner_raw.values()),
   original_eight_witnesses=8,native_reference_cases=188,source_sha256=SOURCE,native_sha256=NATIVE,
   original_cold_images_identical=True,complete_archive_verified=True,
   numerical_jobs_reexecuted=False,all_predicates_independently_reimplemented=False,
   external_official_wheel_and_installed_tree_embedded=False,
   scope="complete archived execution outputs, selected provenance, source bytes and bound actual report chain; original numerical/owner predicate replay and full external wheel custody are separately recorded")
  a.output.parent.mkdir(parents=True,exist_ok=True)
  need(not a.output.exists(),"verification report path is new")
  a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
  print(json.dumps(result,sort_keys=True))

if __name__=="__main__":main()
