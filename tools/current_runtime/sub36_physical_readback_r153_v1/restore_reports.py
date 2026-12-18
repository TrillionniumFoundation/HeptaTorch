"""Restore complete archived reports from pinned read-only chunk responses."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import zlib

SPEC = {
 "manifest": dict(file="manifest.json", size=154588,
  gzip_sha256="27568f8ade0746a986fb1458032d2e1c4070d30a86b8a77a568f35fd6033cbe3",
  raw_bytes=855108, raw_sha256="48f3c0227efce1541f3aafab66cf24c72427265bd59e19a9ae0bef7455b56c06",
  version="2067:4588581:154588:1797592038446600455:1797592038446600455",
  chunks=["manifest-000000","manifest-016384","manifest-032768","manifest-098304"]),
 "native": dict(file="native-report.json", size=438698,
  gzip_sha256="836789381f19c8b695fe48b7e6733eef44be04f52b5f9e76cfd5901eae855e8d",
  raw_bytes=23526589, raw_sha256="9da33f1ec384af8b20aaba68dbbea57a2823917a4a142658f1068f25ed974ee3",
  version="2067:4588577:438698:1797592024194066372:1797592024194066372",
  chunks=["native-000000-single","native-065536-retry","native-131072-retry","native-196608","native-262144","native-327680","native-393216"]),
 "pure": dict(file="pure-report.json", size=438725,
  gzip_sha256="8810775bc85d4a07fc1636f1adfb20f9166603e87d72a5fcd145ca7e37e78a02",
  raw_bytes=23526606, raw_sha256="9f1996d4dd21bec3928440191ff8aae7600c126b4ec069d19581b81b5069f222",
  version="2067:4588578:438725:1797592025086783341:1797592025086783341",
  chunks=["pure-000000","pure-016384","pure-081920-retry","pure-147456","pure-212992","pure-278528","pure-344064","pure-409600"])
}
ROOT = "/data/heptatorch-ng6-sub36-complete-transport-r153-v2"

def need(ok, why):
 if not ok: raise ValueError(why)

def sha(b): return hashlib.sha256(b).hexdigest()

def pin(b): return dict(bytes=len(b),sha256=sha(b))

def read(path):
 before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link input")
 b=path.read_bytes(); after=path.lstat()
 fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
 need(all(getattr(before,x)==getattr(after,x) for x in fields) and len(b)==before.st_size,
      "complete unchanged input")
 return b

def write(path,b):
 if path.exists(): need(read(path)==b,"existing complete output has identical bytes")
 else:
  fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  with os.fdopen(fd,"wb") as f:f.write(b)
 need(read(path)==b,"complete output reread")

def restore(directory,kind):
 import base64
 spec=SPEC[kind];complete=bytearray();rows=[];inputs={}
 for name in spec["chunks"]:
  p=directory/"incoming"/(name+".json"); raw=read(p); inputs[str(p)]=pin(raw)
  item=json.loads(raw)
  if "content" in item:
   need(item.get("isError",False) is False,"successful immutable chunk response")
   blocks=item["content"]
   need(len(blocks)==1 and blocks[0]["type"]=="text","complete single JSON chunk block")
   item=json.loads(blocks[0]["text"])
  chunk=base64.b64decode(item["data_base64"],validate=True)
  start=len(complete)
  need(item["path"]==ROOT+"/"+spec["file"]+".gz" and item["version"]==spec["version"],
       "exact original immutable file version")
  need(item["size"]==spec["size"] and item["offset"]==start
       and 0<len(chunk)<=65536 and item["next_offset"]==start+len(chunk)<=spec["size"],
       "every complete contiguous chunk")
  need(type(item["eof"]) is bool and item["eof"]==(start+len(chunk)==spec["size"]),
       "exact final physical file EOF")
  need(sha(chunk)==item["chunk_sha256"],"whole independent chunk SHA256")
  complete.extend(chunk)
  rows.append(dict(path=str(p),offset=start,next_offset=len(complete),eof=item["eof"],**pin(chunk)))
 packed=bytes(complete)
 need(len(packed)==spec["size"] and sha(packed)==spec["gzip_sha256"],"whole original gzip bytes")
 z=zlib.decompressobj(16+zlib.MAX_WBITS)
 raw=z.decompress(packed,spec["raw_bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail,"single complete gzip stream")
 raw+=z.flush()
 need(len(raw)==spec["raw_bytes"] and sha(raw)==spec["raw_sha256"],"whole original decoded JSON bytes")
 parsed=json.loads(raw)
 write(directory/(spec["file"]+".gz"),packed)
 write(directory/spec["file"],raw)
 for p,expected in inputs.items():need(pin(read(Path(p)))==expected,"all complete chunk inputs reread")
 result=dict(status="PASS_COMPLETE_ORIGINAL_REPORT_BYTES",kind=kind,gzip=pin(packed),raw=pin(raw),
  version=spec["version"],chunks=rows,inputs=inputs,
  decoder_source=pin(read(Path(__file__))),all_chunk_inputs_reread_unchanged=True,
  original_native_or_reference_reexecuted=False,report_values_parsed_with_exact_python_integers=True)
 out=json.dumps(result,sort_keys=True,indent=2).encode()+b"\n"
 write(directory/("restored-"+kind+".json"),out)
 return result

def main():
 parser=argparse.ArgumentParser();parser.add_argument("--directory",type=Path,required=True)
 parser.add_argument("--kind",choices=tuple(SPEC),required=True);args=parser.parse_args()
 r=restore(args.directory,args.kind)
 print(json.dumps({k:r[k] for k in ("status","kind","gzip","raw")},sort_keys=True))

if __name__=="__main__":main()

