"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,pathlib,stat,sys
def entire(path,size,digest):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==0o600
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
bootstrap_path="/tmp/HeptaTorch-class-index-nd3613-public192-pure-frozen-bootstrap-v1.py"
config_path="/tmp/HeptaTorch-class-index-nd3613-public192-pure-config-v1.json"
body=entire(bootstrap_path,8127,"18bed1f15ad975f742f213f8225256b8dea225ab4d2e4ee63a1e9ce1a0eda47f")
config=entire(config_path,920216,"186ba725272ea07cc845e24ac33590071f8200daba84b7bcd422ebe3c2b91177")
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,8127,"18bed1f15ad975f742f213f8225256b8dea225ab4d2e4ee63a1e9ce1a0eda47f")==body
    assert entire(config_path,920216,"186ba725272ea07cc845e24ac33590071f8200daba84b7bcd422ebe3c2b91177")==config
