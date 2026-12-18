"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,pathlib,stat,sys
def entire(path,size,digest):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==0o600
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
bootstrap_path="/tmp/HeptaTorch-class-index-nd3618-public192-pure-frozen-bootstrap-v2.py"
config_path="/tmp/HeptaTorch-class-index-nd3618-public192-pure-config-v2.json"
body=entire(bootstrap_path,8127,"5ae51b57905d285cfed99a4db011ee34971bf1d607227e9b3009407e15dbb4cc")
config=entire(config_path,1011932,"0f9184b92386188267a9cddb2bbd4aaab735b94c80fd5ca9cb88832bcc8169e4")
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,8127,"5ae51b57905d285cfed99a4db011ee34971bf1d607227e9b3009407e15dbb4cc")==body
    assert entire(config_path,1011932,"0f9184b92386188267a9cddb2bbd4aaab735b94c80fd5ca9cb88832bcc8169e4")==config
