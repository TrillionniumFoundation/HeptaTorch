#!/usr/bin/env python3
import argparse,base64,hashlib,json,re,zlib
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=Path(__file__).resolve().parent;idx=json.loads((root/"index.json").read_bytes())
 assert not a.output.exists();a.output.mkdir(parents=True)
 data=bytearray();offset=0
 for r in idx["parts"]:
  assert r["offset"]==offset and r["path"]==f"parts/{offset:08d}.b64"
  text=(root/r["path"]).read_bytes();assert text.endswith(b"\n") and b"\n" not in text[:-1]
  chunk=base64.b64decode(text[:-1],validate=True);assert pin(chunk)=={k:r[k] for k in ("bytes","sha256")}
  data.extend(chunk);offset+=len(chunk)
 assert pin(data)==idx["gzip"]
 d=zlib.decompressobj(31);raw=d.decompress(data,idx["source"]["bytes"]+1);raw+=d.flush()
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==idx["source"]
 names=re.findall(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(",raw,re.M)
 assert len(names)==len(set(names))==idx["functions"]
 for n,b in [("aggregate.hepta.gz",bytes(data)),("aggregate.hepta",raw)]:
  q=a.output/n
  with q.open("xb") as f:f.write(b)
  q.chmod(0o644);assert q.read_bytes()==b
 report={"status":"PASS","source":pin(raw),"gzip":pin(data),"functions":len(names),"native_executed":False,"Torch_executed":False,"gzip_CRC_EOF_and_full_SHA":True}
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
