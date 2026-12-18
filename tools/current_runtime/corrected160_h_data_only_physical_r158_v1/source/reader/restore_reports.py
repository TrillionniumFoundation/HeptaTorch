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
    "size": 498151,
    "gzip_sha256": "69799dd244f2901a4697976bd78405c8a342b1d13c3c84e27282a6a222813414",
    "raw_bytes": 3105416,
    "raw_sha256": "4ab29cae80432809f817940dee8a7a40bfff74727c96fa32812191a42845831b",
    "version": "2067:3670745:498151:1797622984742751991:1797622984742751991",
    "chunks": [
      "manifest-000000",
      "manifest-065536",
      "manifest-131072",
      "manifest-196608",
      "manifest-262144",
      "manifest-327680",
      "manifest-393216",
      "manifest-458752"
    ]
  },
  "native": {
    "file": "native.json",
    "size": 1719449,
    "gzip_sha256": "184833063f5810c188fe22a92380a6f315d958936c7f6da1cc93bb8a01822436",
    "raw_bytes": 93579210,
    "raw_sha256": "b0eef123855e2af9096d6d2a5f455453c509c19535557dbf736b8116ce32f325",
    "version": "2067:3670746:1719449:1797622988538626767:1797622988538626767",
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
      "native-851968",
      "native-917504",
      "native-983040",
      "native-1048576",
      "native-1114112",
      "native-1179648",
      "native-1245184",
      "native-1310720",
      "native-1376256",
      "native-1441792",
      "native-1507328",
      "native-1572864",
      "native-1638400",
      "native-1703936"
    ]
  },
  "pure": {
    "file": "pure.json",
    "size": 1719475,
    "gzip_sha256": "37d2ebd169f56cf9bdcc95764a5da327dff0b381deb920d9c207ccc529c7a3fa",
    "raw_bytes": 93579227,
    "raw_sha256": "9a7036a9d1c201c7107630757efe1cdb79e7c95dbfebfd147240724cde9c4afa",
    "version": "2067:3670747:1719475:1797622992907482642:1797622992907482642",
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
      "pure-851968",
      "pure-917504",
      "pure-983040",
      "pure-1048576",
      "pure-1114112",
      "pure-1179648",
      "pure-1245184",
      "pure-1310720",
      "pure-1376256",
      "pure-1441792",
      "pure-1507328",
      "pure-1572864",
      "pure-1638400",
      "pure-1703936"
    ]
  }
}
ROOT = "/data/heptatorch-ng6-singlelinear160-v4-complete-transport-r156-v1"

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

