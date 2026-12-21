#!/usr/bin/env python3
"""Lossless reader for the small frozen UTF-8 observation capsule."""
import argparse,base64,gzip,hashlib,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def load_capsule():
 index=json.loads((ROOT/"evidence/capsule-index.json").read_bytes());parts=[]
 for r in index["parts"]:
  b=(ROOT/"evidence"/r["path"]).read_bytes();assert pin(b)=={k:r[k]for k in("bytes","sha256")};parts.append(b)
 compressed=base64.b85decode(b"".join(parts));assert pin(compressed)==index["compressed"]
 raw=gzip.decompress(compressed);assert pin(raw)==index["decoded"];doc=json.loads(raw);seen=set()
 for f in doc["files"]:
  p=Path(f["path"]);assert not p.is_absolute()and ".."not in p.parts and f["path"]not in seen;seen.add(f["path"])
  assert pin(f["text"].encode())=={k:f[k]for k in("bytes","sha256")}
 assert len(seen)==index["members"];return doc
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);d=load_capsule();rows=[]
 for f in d["files"]:
  p=a.output/f["path"];p.parent.mkdir(parents=True,exist_ok=True);b=f["text"].encode()
  with p.open("xb")as out:out.write(b);out.flush();os.fsync(out.fileno())
  p.chmod(int(f["mode"],8));assert p.read_bytes()==b;rows.append({"path":str(p),**pin(b),"mode":f["mode"]})
 (a.output/"restoration.json").write_text(json.dumps({"status":"PASS_FULL_OBSERVATION_RESTORATION","members":len(rows),"files":rows,"native_executed":False,"torch_executed":False},sort_keys=True,indent=2)+"\n")
 print(json.dumps({"status":"PASS_FULL_OBSERVATION_RESTORATION","members":len(rows)}))
if __name__=="__main__":main()
