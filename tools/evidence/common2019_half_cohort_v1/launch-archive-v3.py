import hashlib,io,json,os,stat,sys
from pathlib import Path
A=json.load(sys.stdin)
J=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a27b29dcf5-10ced-1e5a4")
def read(p,pin):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 v=p.read_bytes();b=p.lstat()
 assert (a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
 assert hashlib.sha256(v).hexdigest()==pin
 return v
raw=read(J/"request.json","0b5656d9dde0b9e2af8680c7374ced85bed86a47ae4788066317d4255744dad2")
stdin=read(J/"stdin.bin","dddf54dddbb5ec6d39a1efa02781b14ac52b9e17e86aa372e99a10f616965f14")
prior=json.loads(raw)["args"][4];assert hashlib.sha256(prior.encode()).hexdigest()==A["old_source_sha256"]
E=json.loads(stdin)
E.update(current_driver=A["current_source"],capacity_v2_driver=prior,capacity_v2_driver_sha256=A["old_source_sha256"],
 capacity_v2_request_hex=raw.hex(),capacity_v2_stdin_hex=stdin.hex(),capacity_v2_authority=A["capacity_authority"])
namespace={"__name__":"__main__","__file__":"<explicit-original-v2-to-data-v3-archive>"}
sys.stdin=io.StringIO(json.dumps(E))
exec(compile(A["current_source"],namespace["__file__"],"exec",dont_inherit=True,optimize=0),namespace)
