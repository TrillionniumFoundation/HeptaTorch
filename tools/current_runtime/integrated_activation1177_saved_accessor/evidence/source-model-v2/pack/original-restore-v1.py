#!/usr/bin/env python3
"""Verify all archive parts, complete CAS objects, and restore every original byte and physical mode."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,stat,tarfile,tempfile
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def restore(here,out):
 here=Path(here);out=Path(out)
 idx=json.loads((here/"archive-index.json").read_bytes())
 mraw=(here/"pack/complete-members.json").read_bytes()
 assert sha(mraw)==idx["manifest_sha256"];m=json.loads(mraw)
 assert m["files_count"]==len(m["files"]) and m["raw_bytes"]==sum(r["bytes"] for r in m["files"].values())
 expected={r["sha256"] for r in m["files"].values()};assert len(expected)==m["unique_objects"]
 assert not out.exists()
 with tempfile.TemporaryDirectory(prefix="verified-source-cas-",dir=out.parent) as tmp:
  tmp=Path(tmp);archive=tmp/"complete.tar.xz";hh=hashlib.sha256();total=0
  with archive.open("xb") as dest:
   for row in idx["parts"]:
    rel=PurePosixPath(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
    raw=(here/row["path"]).read_bytes();assert len(raw)==row["bytes"] and sha(raw)==row["sha256"]
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
    dest.write(raw);hh.update(raw);total+=len(raw)
  assert total==idx["archive_bytes"] and hh.hexdigest()==idx["archive_sha256"]
  seen=set()
  with tarfile.open(archive,"r:xz") as tf:
   for info in tf:
    assert info.isfile() and info.name not in seen and info.mode==0o444;seen.add(info.name)
    content=tf.extractfile(info).read();assert len(content)==info.size
    if info.name=="manifest.json":assert content==mraw
    else:
     assert info.name.startswith("cas/");h=info.name[4:];assert h in expected and sha(content)==h
     with (tmp/h).open("xb") as f:f.write(content)
  assert seen=={"manifest.json"}|{"cas/"+h for h in expected}
  out.mkdir()
  for name,row in sorted(m["files"].items()):
   rel=PurePosixPath(name);assert not rel.is_absolute() and ".." not in rel.parts
   raw=(tmp/row["sha256"]).read_bytes();assert len(raw)==row["bytes"]
   p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb") as f:f.write(raw)
   p.chmod(row["mode"]);s=p.lstat()
   assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"]
   assert p.read_bytes()==raw and sha(raw)==row["sha256"]
 return dict(status="PASS_COMPLETE_ORIGINAL_BYTES_MODES_AND_ALL_PARTS_RESTORATION",files=m["files_count"],bytes=m["raw_bytes"],objects=m["unique_objects"],tar_members=len(expected)+1,qualification_transferred=False)
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 print(json.dumps(restore(Path(__file__).resolve().parent,args.output),sort_keys=True))
if __name__=="__main__":main()
