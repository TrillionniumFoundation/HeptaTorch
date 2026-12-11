#!/usr/bin/env python3
"""Restore every complete source/model original, preserving bytes and original physical modes."""
from pathlib import Path, PurePosixPath
import argparse,hashlib,json,stat,tarfile
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",required=True);args=a.parse_args()
 here=Path(__file__).resolve().parent;idx=json.loads((here/"archive-index.json").read_bytes())
 raw=(here/idx["archive"]).read_bytes()
 assert len(raw)==idx["archive_bytes"] and sha(raw)==idx["archive_sha256"]
 mraw=(here/idx["manifest"]).read_bytes();assert sha(mraw)==idx["manifest_sha256"]
 m=json.loads(mraw);expected={row["sha256"] for row in m["files"].values()};seen=set();objects={}
 with tarfile.open(here/idx["archive"],"r:xz") as tf:
  for info in tf:
   assert info.isfile() and info.name not in seen;seen.add(info.name);content=tf.extractfile(info).read();assert len(content)==info.size
   if info.name=="manifest.json":assert content==mraw
   else:
    assert info.name.startswith("cas/");digest=info.name[4:];assert digest in expected and sha(content)==digest;objects[digest]=content
 assert seen=={"manifest.json"}|{"cas/"+x for x in expected} and len(objects)==m["unique_objects"]
 out=Path(args.output);out.mkdir(exist_ok=False)
 for name,row in sorted(m["files"].items()):
  rel=PurePosixPath(name);assert not rel.is_absolute() and ".." not in rel.parts
  content=objects[row["sha256"]];assert len(content)==row["bytes"]
  p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb") as f:f.write(content)
  p.chmod(row["mode"]);assert p.read_bytes()==content and stat.S_IMODE(p.stat().st_mode)==row["mode"]
 assert sum(x["bytes"] for x in m["files"].values())==m["raw_bytes"] and len(m["files"])==m["files_count"]
 print(json.dumps(dict(status="PASS_COMPLETE_BYTES_AND_MODES_RESTORATION_ONLY",files=m["files_count"],bytes=m["raw_bytes"],source_models_are_not_native_qualification=True)))
if __name__=="__main__":main()
