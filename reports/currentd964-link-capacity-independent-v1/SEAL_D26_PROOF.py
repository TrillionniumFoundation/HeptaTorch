#!/usr/bin/env python3
import base64,gzip,hashlib,json,os,stat,zlib
from pathlib import Path
root=Path("/workspace/library-files/heptatorch-execution-cp175/owner/d964-link-capacity-independent-v1/d26-composition-v1")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
rows=[]
for name in ["REPORT.json","COMPLETE_SOURCE_AND_OBJECT_BINDINGS.json","COMPLETE_SOURCE_DERIVED_GUARD_TRACE.json"]:
 p=root/name
 with p.open("rb")as f:
  a=os.fstat(f.fileno());raw=f.read();assert f.read(1)==b"";b=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode)and(a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
 compressed=gzip.compress(raw,compresslevel=9,mtime=0);d=zlib.decompressobj(31);back=d.decompress(compressed)+d.flush();assert back==raw and d.eof and not d.unused_data and not d.unconsumed_tail
 carrier=enc({"schema":"heptatorch.currentd26.complete-readonly-proof-carrier.v1","original_name":name,"raw":pin(raw),"gzip":pin(compressed),"gzip_base64":base64.b64encode(compressed).decode(),"original_path":str(p),"no_native_or_VM_execution":True})
 q=root/(name+".carrier.json")
 with q.open("xb")as f:assert f.write(carrier)==len(carrier)
 assert q.read_bytes()==carrier
 rows.append({"path":q.name,**pin(carrier),"decoded":pin(raw)})
out=enc({"files":rows,"all_complete_gzip_CRC_ISIZE_EOF_and_raw_inverses":True})
with(root/"CARRIER_INDEX.json").open("xb")as f:assert f.write(out)==len(out)
assert(root/"CARRIER_INDEX.json").read_bytes()==out
print(out.decode(),end="")
