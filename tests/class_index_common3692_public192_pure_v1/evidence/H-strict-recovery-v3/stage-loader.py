"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,json,pathlib,stat,sys
def entire(path,size,digest,mode=0o600):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==mode
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
path="/tmp/HeptaTorch-common3692-nd192-strict-dispatch-v3.py"
body=entire(path,3296,"6f2a681c1c5ff2a47aaa717dbe00314dc7842cb481f86165b86e3c812e9a65ed",0o600)
try:
    exec(compile(body,path,'exec'),{'__name__':'__main__','__file__':path})
finally:
    assert entire(path,3296,"6f2a681c1c5ff2a47aaa717dbe00314dc7842cb481f86165b86e3c812e9a65ed",0o600)==body
