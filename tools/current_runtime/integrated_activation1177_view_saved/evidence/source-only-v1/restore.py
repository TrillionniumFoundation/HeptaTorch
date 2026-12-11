#!/usr/bin/env python3
"""Restore every complete final1177 source original, with exact original bytes and modes."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,io,json,stat,tarfile
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 here=Path(__file__).resolve().parent;idx=json.loads((here/"archive-index.json").read_bytes())
 pieces=[]
 for row in idx["parts"]:
  raw=(here/row["path"]).read_bytes()
  assert len(raw)==row["bytes"] and sha(raw)==row["sha256"]
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
  pieces.append(raw)
 archive=b"".join(pieces)
 assert len(archive)==idx["archive_bytes"] and sha(archive)==idx["archive_sha256"]
 manifest=(here/idx["manifest"]).read_bytes();assert sha(manifest)==idx["manifest_sha256"]
 m=json.loads(manifest);expected={r["sha256"] for r in m["files"].values()};objects={};seen=set()
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz") as tf:
  for info in tf:
   assert info.isfile() and info.name not in seen and info.mode==0o444
   seen.add(info.name);content=tf.extractfile(info).read();assert len(content)==info.size
   if info.name=="manifest.json":assert content==manifest
   else:
    assert info.name.startswith("cas/");digest=info.name[4:]
    assert digest in expected and sha(content)==digest;objects[digest]=content
 assert seen=={"manifest.json"}|{"cas/"+x for x in expected} and len(objects)==m["unique_objects"]
 args.output.mkdir(exist_ok=False)
 for name,row in sorted(m["files"].items()):
  rel=PurePosixPath(name);assert not rel.is_absolute() and ".." not in rel.parts
  raw=objects[row["sha256"]];assert len(raw)==row["bytes"]
  p=args.output/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb") as f:f.write(raw)
  p.chmod(row["mode"]);s=p.lstat()
  assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"] and p.read_bytes()==raw
 assert len(m["files"])==m["files_count"] and sum(r["bytes"] for r in m["files"].values())==m["raw_bytes"]
 print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_BYTES_AND_MODES_RESTORATION_ONLY",files=m["files_count"],raw_bytes=m["raw_bytes"],native_qualification_transferred=False)))
if __name__=="__main__":main()
