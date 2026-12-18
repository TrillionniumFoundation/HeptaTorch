import base64,gzip,hashlib,json,stat
from pathlib import Path
root=Path("/dev/shm/heptatorch-ng6-singlediv3400-r155-v1/out-v1")
files={}
for name in ("source-admission.json","whole-function-inverses.json","function-provenance.json"):
 p=root/name;a=p.lstat()
 assert p.resolve()==p and not p.is_symlink() and stat.S_ISREG(a.st_mode) and a.st_nlink==1
 raw=p.read_bytes();b=p.lstat()
 assert len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 z=gzip.compress(raw,mtime=0)
 files[name]={"raw":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},"gzip":{"bytes":len(z),"sha256":hashlib.sha256(z).hexdigest()},"data_base64":base64.b64encode(z).decode("ascii")}
print(json.dumps({"schema":"heptatorch.single-grad-div.complete-source-metadata.r155.v1","files":files},sort_keys=True))
