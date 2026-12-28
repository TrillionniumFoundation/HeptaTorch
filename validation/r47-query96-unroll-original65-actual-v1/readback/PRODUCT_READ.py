import base64,hashlib,json,os,stat,zlib
from pathlib import Path
p=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-original65-numeric-v1/original-cold-v1/ORIGINAL65_PRODUCT_READBACK.json")
with p.open("rb") as f:
 a=os.fstat(f.fileno()); b=f.read(); z=os.fstat(f.fileno())
assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
assert len(b)==95041 and hashlib.sha256(b).hexdigest()=="690dedc4c3c7daa0af0b9fb2d883bc045a92aedd493cd671095bc046e5349c42"
c=zlib.compress(b,9)
print("UNROLL_COLD_PRODUCT_RAW_BEGIN",flush=True)
print(json.dumps(dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),compressed_bytes=len(c),compressed_sha256=hashlib.sha256(c).hexdigest(),zlib_b64=base64.b64encode(c).decode()),sort_keys=True),flush=True)
print("UNROLL_COLD_PRODUCT_RAW_END",flush=True)
