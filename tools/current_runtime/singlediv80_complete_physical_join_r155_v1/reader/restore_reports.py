"""Restore complete archived reports from pinned read-only chunk responses."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import zlib
from decimal import Decimal

SPEC = {
  "manifest": {
    "file": "manifest.json",
    "size": 266695,
    "gzip_sha256": "424dea4d1f9c6274f6cff67308a262cb623e1e3247d74b13b7057112e2c294f3",
    "raw_bytes": 1607337,
    "raw_sha256": "6f48d4dd3b6cd5bce45693ca11e2de7b9585c893c4e088e76533932fb1418e96",
    "version": "2067:3014972:266695:1797609855743253663:1797609855743253663",
    "chunks": [
      "manifest-000000",
      "manifest-065536",
      "manifest-131072",
      "manifest-196608",
      "manifest-262144"
    ]
  },
  "native": {
    "file": "native-report.json",
    "size": 867947,
    "gzip_sha256": "b40c3f5f089cecdd8ca379c47fdb2ab003d1fe88c36ce122ef8ff751bc7b6f0c",
    "raw_bytes": 46206558,
    "raw_sha256": "f90f1f5f68a7accfb34422d772450ecb70add5d3713b7674c7f6726b30a7d527",
    "version": "2067:3014660:867947:1797609827153438858:1797609827153438858",
    "chunks": [
      "native-000000",
      "native-065536",
      "native-131072",
      "native-196608",
      "native-262144",
      "native-327680",
      "native-393216",
      "native-458752",
      "native-524288",
      "native-589824",
      "native-655360",
      "native-720896",
      "native-786432",
      "native-851968"
    ]
  },
  "pure": {
    "file": "pure-report.json",
    "size": 867976,
    "gzip_sha256": "7f729d093bedeff1d8caecb9122bc24899cfbe5aa2e7c92cc571ee0528aa0eea",
    "raw_bytes": 46206575,
    "raw_sha256": "bd5beb0cb870980b2196bdb4f5af35156906b7cfdf2f82596343358fee50205d",
    "version": "2067:3014968:867976:1797609828867960352:1797609828867960352",
    "chunks": [
      "pure-000000",
      "pure-065536",
      "pure-131072",
      "pure-196608",
      "pure-262144",
      "pure-327680",
      "pure-393216",
      "pure-458752",
      "pure-524288",
      "pure-589824",
      "pure-655360",
      "pure-720896",
      "pure-786432",
      "pure-851968"
    ]
  }
}
ROOT = "/data/heptatorch-ng6-singlediv80-complete-transport-r155-v1"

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
 parsed=json.loads(raw,parse_int=int,parse_float=Decimal)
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

