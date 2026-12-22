"""Restore exact compressed evidence to a new directory; executes no native code."""
import argparse,base64,gzip,hashlib,json,os
from pathlib import Path
if not __debug__:raise SystemExit("optimized execution rejected")
def main():
 os.umask(0o077);p=argparse.ArgumentParser();p.add_argument("--output",required=True,type=Path);a=p.parse_args()
 if not a.output.is_absolute()or a.output.exists():raise ValueError("new absolute output required")
 root=Path(__file__).resolve().parent;index=json.loads((root/"EVIDENCE_INPUTS.json").read_bytes());a.output.mkdir(parents=True)
 for name,row in index["files"].items():
  data=(root/name).read_bytes()
  if len(data)!=row["bytes"]or hashlib.sha256(data).hexdigest()!=row["sha256"]:raise ValueError("encoded pin")
  raw=gzip.decompress(base64.b64decode(data))
  if len(raw)!=row["decoded_bytes"]or hashlib.sha256(raw).hexdigest()!=row["decoded_sha256"]:raise ValueError("decoded pin")
  dest=a.output/Path(name).name.removesuffix(".gz.b64")
  with dest.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  if dest.read_bytes()!=raw:raise ValueError("whole output readback")
 print(json.dumps({"restored":len(index["files"]),"native_executions":0}))
if __name__=="__main__":main()
