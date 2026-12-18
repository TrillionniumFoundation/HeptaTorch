#!/usr/bin/env python3
"""Restore the whole failed native report from every original version-bound gzip chunk."""
import argparse,base64,gzip,hashlib,json
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--archive",type=Path,default=Path(__file__).resolve().parent);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 manifest=json.loads((a.archive/"complete-index.json").read_bytes());data=[];offset=0;version=None
 for row in manifest["chunks"]:
  raw=(a.archive/row["name"]).read_bytes();need(pin(raw)==row["pin"],"whole chunk envelope")
  doc=json.loads(raw)
  if "data_base64" not in doc:doc=doc.get("structuredContent") or json.loads(next(x["text"] for x in doc["content"] if x["type"]=="text"))
  chunk=base64.b64decode(doc["data_base64"],validate=True)
  need(doc["offset"]==offset and doc["next_offset"]==offset+len(chunk) and hashlib.sha256(chunk).hexdigest()==doc["chunk_sha256"],"entire ordered chunk")
  if version is None:version=doc["version"]
  need(doc["version"]==version,"one immutable complete gzip")
  offset+=len(chunk);data.append(chunk)
 compressed=b"".join(data);need(pin(compressed)==manifest["gzip"] and doc["eof"] is True,"whole gzip identity and EOF")
 raw=gzip.decompress(compressed);need(pin(raw)==manifest["native_report"],"whole original native report")
 report=json.loads(raw);need(report["cases"]==report["sessions"]==36 and report["failed_cases"]==6,"original failed population retained")
 need([i for i,row in enumerate(report["results"]) if row["result"]["status"]=="FAIL_NATIVE_F64_BINARY_CASE"]==[18,19,20,21,24,25],"exact original failed case IDs")
 with a.output.open("xb") as f:f.write(raw)
 need(a.output.read_bytes()==raw,"whole output byte equality")
 print(json.dumps(dict(status="RESTORED_COMPLETE_ORIGINAL_FAILED_REPORT_WITH_PYTHON_LOSSLESS_INTEGERS",native_report=pin(raw),cases=36,failed_cases=6,native_executed=False,Torch_executed=False)),flush=True)
if __name__=="__main__":main()
