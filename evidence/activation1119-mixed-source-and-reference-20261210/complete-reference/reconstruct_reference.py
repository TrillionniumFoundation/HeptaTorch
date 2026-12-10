#!/usr/bin/env python3
"""Reconstruct and fully verify the published reference archive without executing its members."""
import argparse,hashlib,json,re,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise AssertionError(message)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--expected-split-manifest-sha256",required=True)
 p.add_argument("--output",required=True,type=lambda x:Path(x).resolve())
 a=p.parse_args();raw=(HERE/"split-manifest.json").read_bytes()
 need(re.fullmatch("[0-9a-f]{64}",a.expected_split_manifest_sha256) is not None and digest(raw)==a.expected_split_manifest_sha256,"complete external split manifest")
 s=json.loads(raw);need(s["schema"]=="heptatorch.complete-reference-lossless-split.v1","split schema")
 total=0;whole=hashlib.sha256()
 with a.output.open("xb") as output:
  for index,row in enumerate(s["parts"]):
   need(row["index"]==index and row["offset"]==total and 0<row["bytes"]<=9000000,"complete ordered bounded parts")
   name=Path(row["path"]).name;need(name=="complete-reference-evidence.tar.xz.part-%04d"%index,"exact part name")
   part=(HERE/name).read_bytes()
   need(len(part)==row["bytes"] and digest(part)==row["sha256"],"entire part bytes")
   need(hashlib.sha1(b"blob "+str(len(part)).encode()+b"\0"+part).hexdigest()==row["git_blob_sha1"],"Git blob identity")
   output.write(part);whole.update(part);total+=len(part)
 need(total==s["archive_bytes"] and whole.hexdigest()==s["archive_sha256"],"complete reconstructed archive")
 manifest_raw=(HERE/"complete-reference-evidence-manifest.json").read_bytes()
 need(digest(manifest_raw)==s["member_manifest_sha256"],"complete member index")
 manifest=json.loads(manifest_raw);expected={r["path"]:r for r in manifest["files"]}
 need(len(expected)==manifest["file_count"]==815,"unique complete reference members")
 expected["complete-reference-evidence-manifest.json"]=dict(bytes=len(manifest_raw),sha256=digest(manifest_raw),mode=0o644)
 seen=set();decoded=0
 with tarfile.open(a.output,mode="r|xz") as tar:
  for member in tar:
   need(member.isfile() and member.name in expected and member.name not in seen,"exact archive member set")
   row=expected[member.name];need(member.size==row["bytes"] and member.mode==row["mode"],"member size/mode")
   need(member.uid==member.gid==0 and member.mtime==0 and member.uname==member.gname=="","deterministic member header")
   h=hashlib.sha256();n=0
   with tar.extractfile(member) as stream:
    while True:
     block=stream.read(1048576)
     if not block:break
     n+=len(block);h.update(block)
   need(n==row["bytes"] and h.hexdigest()==row["sha256"],"entire decoded member bytes")
   seen.add(member.name);decoded+=n
 need(seen==set(expected) and len(seen)==s["archive_members"] and decoded==s["decoded_archive_member_bytes"],"all members fully consumed")
 print(json.dumps(dict(status="PASS_COMPLETE_REFERENCE_ARCHIVE_RECONSTRUCTION_AND_READBACK_ONLY",archive_sha256=whole.hexdigest(),bytes=total,members=len(seen),decoded_bytes=decoded,native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=="__main__":main()
