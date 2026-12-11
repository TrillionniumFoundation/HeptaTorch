#!/usr/bin/env python3
"""Restore all included selected failure/boundary originals; never execute product code."""
import argparse,base64,hashlib,json,stat,zlib
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument("--capsule",required=True);p.add_argument("--output",required=True);a=p.parse_args();c=json.loads(Path(a.capsule).read_bytes());o=Path(a.output).absolute();o.mkdir(parents=True,exist_ok=False);names=set()
 for r in c["files"]:
  rel=Path(r["path"]);need(not rel.is_absolute()and".."not in rel.parts and r["path"]not in names,"safe unique original path");names.add(r["path"]);v=c["objects"][r["sha256"]];z=base64.b64decode(v["base64"],validate=True)
  need(len(z)==v["compressed_bytes"]and sha(z)==v["compressed_sha256"],"whole compressed object");b=zlib.decompress(z)
  need(len(b)==v["bytes"]==r["bytes"]and sha(b)==r["sha256"],"whole restored object");need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==r["git_blob_sha1"],"whole Git object")
  q=o/rel;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open("xb")as f:f.write(b)
  q.chmod(r["mode"]);need(q.read_bytes()==b and stat.S_IMODE(q.stat().st_mode)==r["mode"],"actual full original bytes and mode")
 need({q.relative_to(o).as_posix()for q in o.rglob("*")if q.is_file()}==names,"complete original file census")
 print(json.dumps(dict(status="PASS_COMPLETE_INCLUDED_SELECTED_EVIDENCE_RESTORED",files=len(names),full250_archive_included=False),sort_keys=True))
if __name__=="__main__":main()
