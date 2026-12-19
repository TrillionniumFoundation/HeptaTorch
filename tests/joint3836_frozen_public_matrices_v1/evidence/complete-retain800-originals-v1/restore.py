#!/usr/bin/env python3
"""Verify or reconstruct every complete sealed workbench file without running native or Torch."""
import argparse,base64,hashlib,io,json,pathlib,stat,tarfile
HERE=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(o):return json.dumps(o,sort_keys=True,indent=2)+"\n"
def relative(name):
 p=pathlib.PurePosixPath(name)
 assert not p.is_absolute() and p.parts and all(x not in ("",".","..") for x in p.parts)
 assert str(p)==name
 return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--transport-root",type=pathlib.Path,default=HERE)
 ap.add_argument("--output",type=pathlib.Path)
 ap.add_argument("--verify-only",action="store_true")
 ap.add_argument("--report",type=pathlib.Path,required=True)
 a=ap.parse_args();assert __debug__
 assert (a.output is None)==a.verify_only
 indexraw=(a.transport_root/"transport-index.json").read_bytes();transport=json.loads(indexraw)
 assert transport["schema"]=="heptatorch.complete-archive-transport.v1"
 data=bytearray();names=set()
 for row in transport["parts"]:
  name=row["path"];relative(name);assert name not in names;names.add(name)
  encoded=(a.transport_root/name).read_bytes();assert pin(encoded)==row["encoded"]
  assert row["offset"]==len(data) and encoded.endswith(b"\n")
  decoded=base64.b64decode(encoded[:-1],validate=True);assert pin(decoded)==row["decoded"]
  data.extend(decoded)
 assert pin(data)==transport["archive"]
 with tarfile.open(fileobj=io.BytesIO(data),mode="r:xz") as tf:
  members=tf.getmembers();lookup={m.name:m for m in members};assert len(lookup)==len(members)
  ib=tf.extractfile(lookup["complete-index.json"]).read();assert pin(ib)==transport["index"];index=json.loads(ib)
  assert index["schema"]=="heptatorch.scalar66.complete-workbench-index.v1"
  assert index["file_count"]==len(index["files"])
  assert set(lookup)=={"complete-index.json",*["workbench/"+x["path"] for x in index["files"]]}
  if a.output is not None:a.output.mkdir(parents=True,exist_ok=False)
  total=0;validated=[]
  for row in index["files"]:
   name=row["path"];relative(name);member=lookup["workbench/"+name]
   assert member.isfile() and member.uid==member.gid==member.mtime==0
   assert member.mode==row["mode"] and member.size==row["bytes"]
   raw=tf.extractfile(member).read();assert pin(raw)=={k:row[k] for k in ("bytes","sha256")}
   if a.output is not None:
    dest=a.output/name;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("xb") as stream:stream.write(raw)
    dest.chmod(row["mode"]);assert pin(dest.read_bytes())=={k:row[k] for k in ("bytes","sha256")}
    assert stat.S_IMODE(dest.stat().st_mode)==row["mode"]
   validated.append(row);total+=len(raw)
 assert total==index["total_file_bytes"]
 report=dict(status="PASS_COMPLETE_ARCHIVE_VERIFIED" if a.verify_only else "PASS_COMPLETE_ARCHIVE_RECONSTRUCTED",file_count=len(validated),total_file_bytes=total,archive=transport["archive"],index=transport["index"],transport_index=pin(indexraw),output=str(a.output) if a.output else None,all_complete_bytes_and_modes_checked=True,Torch_executed=False,native_executed=False,original_H_physical_identity_claimed_for_copies=False)
 with a.report.open("x") as f:f.write(dump(report))
 print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()

