#!/usr/bin/env python3
"""Reassemble the pinned selected archive and restore every selected original."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,io,json,os,tarfile
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def main(a):
 index=json.loads(a.index.read_bytes());parts=[]
 for r in index["parts"]:
  p=a.parts/Path(r["path"]).name;b=p.read_bytes()
  need(len(b)==r["bytes"]and sha(b)==r["sha256"],"complete original archive part");parts.append(b)
 raw=b"".join(parts);need(len(raw)==index["archive_bytes"]and sha(raw)==index["archive_sha256"],"complete selected archive")
 a.output.mkdir(parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz")as tf:
  entries=tf.getmembers();names=[r.name for r in entries]
  need(len(names)==len(set(names))and all(r.isfile()and not PurePosixPath(r.name).is_absolute()and ".."not in PurePosixPath(r.name).parts for r in entries),"exact regular safe archive census")
  mr=tf.extractfile("members.json").read();need(sha(mr)==index["members_sha256"],"complete original member index")
  manifest=json.loads(mr);need(set(names)=={"members.json"}|{"cas/"+r["sha256"]for r in manifest["cas"]},"no extra or missing CAS member")
  data={}
  for r in manifest["cas"]:
   b=tf.extractfile("cas/"+r["sha256"]).read();need(len(b)==r["bytes"]and sha(b)==r["sha256"],"complete original CAS")
   data[r["sha256"]]=b
  for r in manifest["members"]:
   rel=PurePosixPath(r["restored_path"]);need(not rel.is_absolute()and ".."not in rel.parts,"safe original restore path")
   p=a.output/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(data[r["sha256"]])
   os.chmod(p,r["mode"]);b=p.read_bytes()
   need(len(b)==r["bytes"]and sha(b)==r["sha256"]and p.stat().st_mode&0o7777==r["mode"],"complete restored bytes and POSIX mode")
 print(json.dumps(dict(status="PASS_ALL_SELECTED_ORIGINALS_RESTORED",members=len(manifest["members"]),logical_bytes=sum(r["bytes"]for r in manifest["members"]),full_native_model_raw_included=False)),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--parts",type=Path,required=True);p.add_argument("--index",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
