"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,json,pathlib,stat,sys
def entire(path,size,digest,mode=0o600):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==mode
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
bootstrap_path="/tmp/HeptaTorch-common3692-nd192-source-H-v1/bootstrap.py"
config_path="/tmp/HeptaTorch-common3692-nd192-source-H-v1/admission-config.json"
body=entire(bootstrap_path,11110,"690c31aa1a2d0716d58f9fa6c6cef166f90043d089becb35c1c2ffcf4e827a35")
config=entire(config_path,445647,"815d8eb2e3f21ceb83611c0bee2b2900f088cceab3278a2e82e63cb566ae3022",0o644)
cfg=json.loads(config)
assert cfg['admission_only'] is True and cfg['root']=='/tmp/HeptaTorch-common3692-nd192-admission-H-v1'
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,11110,"690c31aa1a2d0716d58f9fa6c6cef166f90043d089becb35c1c2ffcf4e827a35")==body
    assert entire(config_path,445647,"815d8eb2e3f21ceb83611c0bee2b2900f088cceab3278a2e82e63cb566ae3022",0o644)==config
