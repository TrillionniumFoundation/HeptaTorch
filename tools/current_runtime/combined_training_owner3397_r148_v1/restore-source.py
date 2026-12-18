#!/usr/bin/env python3
"""Restore the complete, pinned3397 source from its published archive."""
import argparse,base64,gzip,hashlib,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
ARCHIVE=ROOT/"reports/combined_training_owner3397_r148_v1/source/aggregate.hepta.gz.b64"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 before=ARCHIVE.lstat();need(stat.S_ISREG(before.st_mode) and not ARCHIVE.is_symlink(),"ordinary full archive")
 encoded=ARCHIVE.read_bytes();after=ARCHIVE.lstat()
 need(all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete archive")
 need(pin(encoded)==dict(bytes=2389985,sha256="89206a690cc2ebb9162aacc5d2f1d349345687795c09098f7b083fa1e5f6e9b5"),"whole archive identity")
 need(encoded.endswith(b"\n") and b"\n" not in encoded[:-1],"canonical complete archive encoding")
 compressed=base64.b64decode(encoded[:-1],validate=True)
 need(pin(compressed)==dict(bytes=1792486,sha256="c6b273b63eac193fa0a02cff0adbe342c9e253837bc258e2f43323acce0ab8d4"),"whole gzip identity")
 source=gzip.decompress(compressed)
 need(pin(source)==dict(bytes=11126583,sha256="dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a"),"whole3397 source identity")
 need(source.count(b"\nfn ")==3397,"complete function census")
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open("xb") as f:f.write(source)
 need(a.output.read_bytes()==source,"whole created source readback")
 print("Restored3397 source:11126583 bytes /dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a")
 return 0
if __name__=="__main__":raise SystemExit(main())
