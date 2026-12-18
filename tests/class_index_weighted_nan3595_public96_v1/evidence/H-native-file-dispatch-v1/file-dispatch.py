"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,json,pathlib,stat,sys
def entire(path,size,digest):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==0o600
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
bootstrap_path="/tmp/HeptaTorch-weighted-nan3595-public96-frozen-bootstrap-v1.py"
config_path="/tmp/HeptaTorch-weighted-nan3595-public96-admission-config-v4.json"
body=entire(bootstrap_path,6559,"23e925e74ed6e36ce91e2374f893ecd202b0103a38878e52b500dede8d28ff04")
seed=entire(config_path,465250,"f94cfc439d56e3c9a7838a6f83e7be34a15240da35cbee86b307a86dd8cee00c")
cfg=json.loads(seed)
assert cfg['admission_only'] is True and cfg['root']=='/tmp/HeptaTorch-weighted-nan3595-public96-admission-H-v4'
cfg['admission_only']=False
cfg['root']='/tmp/HeptaTorch-weighted-nan3595-public96-native-H-v1'
config=(json.dumps(cfg,sort_keys=True,allow_nan=False)+'\n').encode()
assert len(config)==465248 and hashlib.sha256(config).hexdigest()=='5f2ddc0c30a16488882c71b51003cff5320e189d7480f7bfc8a1c42e19c09595'
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,6559,"23e925e74ed6e36ce91e2374f893ecd202b0103a38878e52b500dede8d28ff04")==body
    assert entire(config_path,465250,"f94cfc439d56e3c9a7838a6f83e7be34a15240da35cbee86b307a86dd8cee00c")==seed
