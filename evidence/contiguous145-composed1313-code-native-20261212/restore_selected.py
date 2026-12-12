#!/usr/bin/env python3
"""Restore only this package's complete selected source/reference/report originals."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,os,tarfile
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def main(a):
 index=json.loads(a.index.read_bytes());encoded=a.archive.read_bytes()
 need(len(encoded)==index["encoded_bytes"]and sha(encoded)==index["encoded_sha256"],"whole encoded archive")
 raw=base64.b64decode(encoded,validate=True);need(len(raw)==index["archive_bytes"]and sha(raw)==index["archive_sha256"],"whole archive")
 a.output.mkdir(parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz")as tf:
  rows=tf.getmembers();names=[r.name for r in rows];need(len(names)==len(set(names))and all(r.isfile()and not PurePosixPath(r.name).is_absolute()and ".."not in PurePosixPath(r.name).parts for r in rows),"exact safe regular archive members")
  mr=tf.extractfile("members.json").read();need(sha(mr)==index["members_sha256"],"complete members")
  members=json.loads(mr);wanted={"members.json"}|{"cas/"+r["sha256"]for r in members["cas"]};need(set(names)==wanted,"complete archive census")
  cas={}
  for r in members["cas"]:
   b=tf.extractfile("cas/"+r["sha256"]).read();need(len(b)==r["bytes"]and sha(b)==r["sha256"],"complete CAS bytes");cas[r["sha256"]]=b
  for r in members["members"]:
   rel=PurePosixPath(r["restored_path"]);need(not rel.is_absolute()and ".."not in rel.parts,"safe restored path")
   p=a.output/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(cas[r["sha256"]])
   os.chmod(p,r["mode"]);need(p.stat().st_size==r["bytes"]and sha(p.read_bytes())==r["sha256"]and p.stat().st_mode&0o7777==r["mode"],"restored full bytes/mode")
 print(json.dumps(dict(status="PASS_ALL_SELECTED_ORIGINALS_RESTORED",members=len(members["members"]),logical_bytes=sum(r["bytes"]for r in members["members"]),large_native_raw_included=False)),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--archive",type=Path,required=True);p.add_argument("--index",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
