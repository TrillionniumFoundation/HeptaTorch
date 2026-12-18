"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,pathlib,stat,sys
def entire(path,size,digest):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==0o600
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
bootstrap_path="/tmp/HeptaTorch-weighted-nan3595-public96-pure-frozen-bootstrap-v1.py"
config_path="/tmp/HeptaTorch-weighted-nan3595-public96-pure-config-v1.json"
body=entire(bootstrap_path,8101,"2a643d489e5d26276bc0e2e9ce85e2816048843f48e22cbe2032aa67db7d19cd")
config=entire(config_path,523798,"4e13524b8ce9670b70aab3abe4c44f28758b5f86aa2e6888a75e36958b94a908")
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,8101,"2a643d489e5d26276bc0e2e9ce85e2816048843f48e22cbe2032aa67db7d19cd")==body
    assert entire(config_path,523798,"4e13524b8ce9670b70aab3abe4c44f28758b5f86aa2e6888a75e36958b94a908")==config
