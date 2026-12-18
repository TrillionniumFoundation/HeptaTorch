#!/usr/bin/env python3
"""Verify or materialize every byte of the frozen 1021-file evidence archive."""
import argparse,base64,gzip,hashlib,json,stat
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
GZIP={"bytes":4529890,"sha256":"3295c686d59f2b814a3e26a8f591efb240f5ffd2ef10b297c433817527722999"}
BUNDLE={"bytes":43814996,"sha256":"a73ce1ace86a6b86f220597464bc6c70e3c3c9cd9473178de863210bd830a75c"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def safe(n):
 p=PurePosixPath(n);need(not p.is_absolute() and all(x not in ("",".","..") for x in p.parts),"relative archive path");return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path);a=ap.parse_args()
 manifest=json.loads((HERE/"archive-parts.json").read_bytes());chunks=[];offset=0
 for row in manifest["parts"]:
  p=HERE/safe(row["path"]);st=p.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not p.is_symlink(),"ordinary archive part")
  raw=p.read_bytes();need(pin(raw)==row["encoded"],"complete encoded part")
  data=base64.b64decode(raw.strip(),validate=True);need(pin(data)==row["raw"] and row["offset"]==offset,"ordered complete raw part")
  chunks.append(data);offset+=len(data)
 packed=b"".join(chunks);need(pin(packed)==manifest["gzip"]==GZIP,"entire frozen compressed archive")
 payload=gzip.decompress(packed);need(pin(payload)==manifest["bundle"]==BUNDLE,"entire frozen uncompressed archive")
 bundle=json.loads(payload);need(bundle["schema"]=="heptatorch.rankn-adam3449.complete-raw-evidence.v1" and len(bundle["files"])==manifest["files"]==1021 and len(bundle["blobs"])==manifest["unique_blobs"]==837,"complete declared archive")
 blobs={}
 for digest,row in bundle["blobs"].items():
  data=row["data"].encode("utf-8") if row["encoding"]=="utf-8" else base64.b64decode(row["data"],validate=True)
  need(hashlib.sha256(data).hexdigest()==digest,"complete content-addressed blob");blobs[digest]=data
 for name,row in bundle["files"].items():
  safe(name);need(pin(blobs[row["sha256"]])=={k:row[k] for k in ("bytes","sha256")},"complete original file "+name)
 if a.output is not None:
  a.output.mkdir(parents=True,exist_ok=False)
  for name,row in bundle["files"].items():
   p=a.output/safe(name);p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb") as f:f.write(blobs[row["sha256"]])
   p.chmod(0o644);need(pin(p.read_bytes())=={k:row[k] for k in ("bytes","sha256")} and p.stat().st_nlink==1,"ordinary materialized complete file")
 print(json.dumps({"status":"PASS_ALL_COMPLETE_EVIDENCE_BYTES","files":1021,"unique_blobs":837,"gzip":GZIP,"bundle":BUNDLE,"materialized":a.output is not None},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
