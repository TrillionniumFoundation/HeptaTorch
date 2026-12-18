"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,pathlib,stat,sys
def entire(path,size,digest):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==0o644
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
bootstrap_path="/tmp/HeptaTorch-common3675-nd192-pure-source-H-v2/bootstrap.py"
config_path="/tmp/HeptaTorch-common3675-nd192-pure-source-H-v2/pure-config.json"
body=entire(bootstrap_path,9659,"b75338e5d4ea41cc90f2cbc360429067274e2164fc1a6e07f64f4f2b256bc24d")
config=entire(config_path,2191,"f8f9fdfe652fae23c14d7df1bd52023fdabe041fac0bf0a4e1b34f3fd1dc347f")
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,9659,"b75338e5d4ea41cc90f2cbc360429067274e2164fc1a6e07f64f4f2b256bc24d")==body
    assert entire(config_path,2191,"f8f9fdfe652fae23c14d7df1bd52023fdabe041fac0bf0a4e1b34f3fd1dc347f")==config
