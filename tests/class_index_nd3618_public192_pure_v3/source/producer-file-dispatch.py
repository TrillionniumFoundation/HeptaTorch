"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,json,pathlib,stat,sys
def entire(path,size,digest):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==0o600
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
bootstrap_path="/tmp/HeptaTorch-class-index-nd3618-public192-frozen-bootstrap-v2.py"
config_path="/tmp/HeptaTorch-class-index-nd3618-public192-admission-config-v2.json"
body=entire(bootstrap_path,6567,"ed4b11f1b2afdc228760bb27889cec79c9cbe7e3fd19ac984affda28bb79252b")
seed=entire(config_path,914737,"427537cc720537375ec5d31aacc1e62240fc148a86506a536203caaabd7e7ec4")
cfg=json.loads(seed)
assert cfg['admission_only'] is True and cfg['root']=='/tmp/HeptaTorch-class-index-nd3618-public192-admission-H-v2'
cfg['admission_only']=False
cfg['root']='/tmp/HeptaTorch-class-index-nd3618-public192-native-H-v3'
config=(json.dumps(cfg,sort_keys=True,allow_nan=False)+'\n').encode()
assert len(config)==914625 and hashlib.sha256(config).hexdigest()=='4be23c3642d05c333b9c3c7f44f496128e96fdc0ecd1852efb3c19ae2ce15de4'
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,6567,"ed4b11f1b2afdc228760bb27889cec79c9cbe7e3fd19ac984affda28bb79252b")==body
    assert entire(config_path,914737,"427537cc720537375ec5d31aacc1e62240fc148a86506a536203caaabd7e7ec4")==seed
