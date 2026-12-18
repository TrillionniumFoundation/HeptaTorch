"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,json,pathlib,stat,sys
def entire(path,size,digest,mode=0o600):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==mode
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
bootstrap_path="/tmp/HeptaTorch-common3675-nd192-sdk-envelope-source-H-v1/bootstrap.py"
config_path="/tmp/HeptaTorch-common3675-nd192-admission-H-v3/exact-config.json"
body=entire(bootstrap_path,9605,"13745f1fe8cff7b45806c98e802c87a85662ed58383d86fc70d9f65233457d24")
seed=entire(config_path,116429,"e1114c2d26354b2f2dba9185441f40249e1428158ef77e04999c9138c5b26cb6",0o644)
cfg=json.loads(seed)
assert cfg['admission_only'] is True and cfg['root']=='/tmp/HeptaTorch-common3675-nd192-admission-H-v3'
cfg['admission_only']=False
cfg['root']='/tmp/HeptaTorch-common3675-nd192-native-H-v1'
config=(json.dumps(cfg,sort_keys=True,allow_nan=False)+'\n').encode()
assert len(config)==116227 and hashlib.sha256(config).hexdigest()=='a0398e290b30e019879382dd46f044fdbdc96774764a964772b6fcc490e0af28'
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,9605,"13745f1fe8cff7b45806c98e802c87a85662ed58383d86fc70d9f65233457d24")==body
    assert entire(config_path,116429,"e1114c2d26354b2f2dba9185441f40249e1428158ef77e04999c9138c5b26cb6",0o644)==seed
