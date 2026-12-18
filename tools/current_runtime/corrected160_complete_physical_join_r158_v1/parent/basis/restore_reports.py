"""Restore complete archived reports from pinned read-only chunk responses."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import zlib

SPEC = {
  "manifest": {
    "file": "manifest.json",
    "size": 183651,
    "gzip_sha256": "3f2b8664c5d574930521d6bfe8386fa62a8f38a392cba178025430d245d26a78",
    "raw_bytes": 1061299,
    "raw_sha256": "777b93c2d8e578aad9a92112b85843451b1b5f6bc98932a761a42653e7888c60",
    "version": "2067:2359429:183651:1797600390953021958:1797600390953021958",
    "chunks": [
      "manifest-000000",
      "manifest-065536",
      "manifest-131072"
    ]
  },
  "native": {
    "file": "native-report.json",
    "size": 550274,
    "gzip_sha256": "61f737013c9115a3588f0f3d4efa41c38fd6cbaef9cab0151888d1df117693dc",
    "raw_bytes": 29194445,
    "raw_sha256": "aaa54e69b0800ee69a730ee0d6ea376f17b8e8d13dad7e0d1d265c736ce00890",
    "version": "2067:2359425:550274:1797600373176659177:1797600373176659177",
    "chunks": [
      "native-000000",
      "native-065536",
      "native-131072",
      "native-196608",
      "native-262144",
      "native-327680",
      "native-393216",
      "native-458752",
      "native-524288"
    ]
  },
  "pure": {
    "file": "pure-report.json",
    "size": 550300,
    "gzip_sha256": "0c702fc914f0c92332114c89706c6b43d17c97c87cfe3f6f81bc6b4fb0e9b20a",
    "raw_bytes": 29194462,
    "raw_sha256": "693e6493a81d947ae3673ad0a1996ea921f97ec035224cc17ad0dad0ca9f02c1",
    "version": "2067:2359426:550300:1797600374278876506:1797600374278876506",
    "chunks": [
      "pure-000000",
      "pure-065536",
      "pure-131072",
      "pure-196608",
      "pure-262144",
      "pure-327680",
      "pure-393216",
      "pure-458752",
      "pure-524288"
    ]
  }
}
ROOT = "/data/heptatorch-ng6-div48-complete-transport-r154-v1"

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

