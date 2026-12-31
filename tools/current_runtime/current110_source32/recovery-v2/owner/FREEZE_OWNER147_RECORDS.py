#!/usr/bin/env python3
"""Archive complete immutable Owner147 execution and post-return recovery records."""
import base64,hashlib,json,os,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
BASE=Path("/tmp/heptatorch-source32-ci-recovery-v2")
CURRENT=dict(bytes=3024844,sha256="4aa57ce2667134d1d0265d9474e6fc9b038d320a0de9b142bc318fcf76c83448")
RECOVERY=dict(bytes=15083,sha256="ba59c828fc09f928acffadd2a2c183ffb42cb816f41fb680764ed27d221eaac9")
def main():
 actual=BASE/"owner147-actual-v2";recovery=BASE/"owner147-completed-record-v4"
 files={}
 for name in("WAIT4.json","stderr.log","stdout.log","REQUEST.original.json","CONTROL.original.py","result/INPUTS.before.json","result/COMPLETE_OWNER147_RETURNED.json","result/COMPLETE_OWNER147_RETURNED.json.zlib"):
  p=actual/name;before=p.stat();raw=p.read_bytes();after=p.stat();assert before==after and p.is_file()and not p.is_symlink()and before.st_nlink==1
  files["original/"+name]=dict(pin=pin(raw),**({"base64":base64.b64encode(raw).decode()}if name.endswith(".zlib")else{"utf8":raw.decode("utf-8","strict")}))
 for name in("REPORT.json","COMPLETE_OWNER134_TO147_DIFFERENCE.json","JSON_BOUNDARY_REGRESSIONS.json"):
  p=recovery/name;before=p.stat();raw=p.read_bytes();after=p.stat();assert before==after and before.st_nlink==1
  files["record-recovery/"+name]=dict(pin=pin(raw),utf8=raw.decode("utf-8","strict"))
 assert files["original/result/COMPLETE_OWNER147_RETURNED.json"]["pin"]==CURRENT
 assert files["record-recovery/REPORT.json"]["pin"]==RECOVERY
 decoded=enc(dict(schema="heptatorch.current110.complete-owner147-actual-and-record-recovery.v3",files=files))
 compressed=zlib.compress(decoded,9);raw=enc(dict(schema="heptatorch.current110.complete-owner147-actual-envelope.v3",compressed=pin(compressed),decoded=pin(decoded),whole_compressed_base64=base64.b64encode(compressed).decode()))
 E=json.loads(raw);packed=base64.b64decode(E["whole_compressed_base64"],validate=True);assert pin(packed)==E["compressed"]
 d=zlib.decompressobj();full=d.decompress(packed,E["decoded"]["bytes"]+1)
 assert d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b""and full==decoded and pin(full)==E["decoded"]
 check=json.loads(full);assert check["files"]==files
 for name,row in check["files"].items():
  value=row["utf8"].encode()if"utf8"in row else base64.b64decode(row["base64"],validate=True)
  assert pin(value)==row["pin"]
 path=BASE/"OWNER147_COMPLETE_ACTUAL.envelope.json"
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==raw
 print(json.dumps(dict(path=str(path),envelope=pin(raw),compressed=pin(compressed),decoded=pin(decoded),files={n:r["pin"]for n,r in files.items()},original_child_exit_code=1,complete_model_returned_PASS=True,record_recovery_PASS=True,full_SOURCE_admission=None),sort_keys=True))
if __name__=="__main__":main()
