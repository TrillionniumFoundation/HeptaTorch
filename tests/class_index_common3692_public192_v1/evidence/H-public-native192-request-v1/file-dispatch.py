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
config_path="/tmp/HeptaTorch-common3692-nd192-admission-H-v1/exact-config.json"
planned_path="/tmp/HeptaTorch-common3692-nd192-source-H-v1/native-config.json"
admission_path="/tmp/HeptaTorch-common3692-nd192-admission-H-v1/report.json"
body=entire(bootstrap_path,11110,"690c31aa1a2d0716d58f9fa6c6cef166f90043d089becb35c1c2ffcf4e827a35")
seed=entire(config_path,445647,"815d8eb2e3f21ceb83611c0bee2b2900f088cceab3278a2e82e63cb566ae3022",0o644)
planned=entire(planned_path,445386,"295b093172e4dead7ef84df4bca9e50afc59d58c1ccebfbea9d72cb3468ea530",0o644)
admission=entire(admission_path,1475,"6cfae95ba5c905a53c789b6adb2f62372c75acd1c0ab2c412ff707df6416d1ec",0o644)
cfg=json.loads(seed)
assert cfg['admission_only'] is True and cfg['root']=='/tmp/HeptaTorch-common3692-nd192-admission-H-v1'
checked=json.loads(admission)
assert checked['status']=='PASS_COMPLETE_SPATIAL192_ADMISSION_ONLY' and checked['admission_only'] is True
assert checked['HIA_native_executed'] is False and checked['original_process_and_resource_gates_preserved'] is True
assert all(checked[k]==cfg[k] for k in ('source','native','pair'))
cfg['admission_only']=False
cfg['root']='/tmp/HeptaTorch-common3692-nd192-native-H-v1'
config=(json.dumps(cfg,sort_keys=True,allow_nan=False)+'\n').encode()
assert config[:-1]==planned and config[-1:]==b'\n'
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,11110,"690c31aa1a2d0716d58f9fa6c6cef166f90043d089becb35c1c2ffcf4e827a35")==body
    assert entire(config_path,445647,"815d8eb2e3f21ceb83611c0bee2b2900f088cceab3278a2e82e63cb566ae3022",0o644)==seed
    assert entire(planned_path,445386,"295b093172e4dead7ef84df4bca9e50afc59d58c1ccebfbea9d72cb3468ea530",0o644)==planned
    assert entire(admission_path,1475,"6cfae95ba5c905a53c789b6adb2f62372c75acd1c0ab2c412ff707df6416d1ec",0o644)==admission
