"""Read the existing oracle-lock identity; acquire no lock and alter no prefix file."""
import hashlib,json,os,stat,time
from pathlib import Path
OUT=Path("/home/qian-qi/heptatorch-1b03-private-oracle-lock-audit-v1")
PREFIX=Path("/data/heptatorch-1b03-original35/private-v2")
LOCK=PREFIX/"strict-oracle.lock"
def fields(s):
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,links=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
assert PREFIX.resolve(strict=True)==PREFIX and PREFIX.is_dir() and not PREFIX.is_symlink()
a=PREFIX.lstat();before=LOCK.lstat()
assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_size==0
fd=os.open(LOCK,os.O_RDONLY|os.O_NOFOLLOW)
try:
 opened=os.fstat(fd);assert fields(opened)==fields(before)
 assert os.read(fd,1)==b""
 after=LOCK.lstat();b=PREFIX.lstat()
 assert fields(before)==fields(after) and fields(a)==fields(b)
finally:os.close(fd)
report=dict(schema="heptatorch.private-oracle.existing-lock-identity.v1",status="PASS_STABLE_EXISTING_LOCK_IDENTITY_READ_ONLY",
 observed_unix_ns=time.time_ns(),prefix=str(PREFIX),prefix_identity=fields(a),
 lock=str(LOCK),lock_identity=fields(before),lock_sha256=hashlib.sha256(b"").hexdigest(),
 flags=["O_RDONLY","O_NOFOLLOW"],created_or_modified_lock=False,flock_acquired=False,
 prefix_changed=False,native_executed=False,Torch_executed=False,
 concurrent_shared_oracle_qualified=False,
 scope="A point-in-time identity observation. A future lease must compare this device/inode and hold the same descriptor; this read itself grants no lock.")
OUT.mkdir(exist_ok=False)
with(OUT/"lock-identity.json").open("x")as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(report,sort_keys=True),flush=True)
