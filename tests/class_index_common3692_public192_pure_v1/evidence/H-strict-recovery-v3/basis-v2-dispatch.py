"""Execute the entire frozen controller with its exact file-backed stdin."""
import hashlib,io,json,pathlib,stat,sys
def entire(path,size,digest,mode=0o600):
    p=pathlib.Path(path);a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==mode
    raw=p.read_bytes();z=p.lstat()
    assert len(raw)==size==a.st_size and hashlib.sha256(raw).hexdigest()==digest
    assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return raw
bootstrap_path="/tmp/HeptaTorch-common3692-nd192-pure-source-H-v1/bootstrap.py"
config_path="/tmp/HeptaTorch-common3692-nd192-pure-source-H-v1/pure-config.json"
preparation_path="/tmp/HeptaTorch-common3692-nd192-pure-source-H-v1/report.json"
native_path="/tmp/HeptaTorch-common3692-nd192-native-H-v1/report.json"
body=entire(bootstrap_path,11707,"60b11c68851506eccb1065b344806046831ed0560584397f492cd8a8f56d9373",0o644)
config=entire(config_path,4810,"a2d702e39c9d8acd01336c0dbf27b394125438d9276cf8f215250ff7f16fe5d5",0o644)
preparation=entire(preparation_path,2779,"3375e0cdf6b17aebf60ab32d353d81e372ccabf449e49b94ec632e8543655e78",0o644)
native=entire(native_path,1488,"725f5090546dfbd170bfb585924d8dd18b28ad02e378e19b8522df93bedf8082",0o644)
cfg=json.loads(config);prepared=json.loads(preparation);actual=json.loads(native)
assert cfg['root']=='/tmp/HeptaTorch-common3692-nd192-pure-H-v1'
original_config=config
cfg['root']='/tmp/HeptaTorch-common3692-nd192-pure-H-v2'
config=(json.dumps(cfg,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
assert len(config)==4810 and hashlib.sha256(config).hexdigest()=="23447a81e87d80dbb27a12b304922a3eddc70fd9cbc4d0804d4c5dd6c61c60af"
assert prepared['status']=='PASS_COMPLETE_COMMON3692_PUBLIC192_PURE_SOURCE_ONLY'
assert prepared['files']==432 and prepared['source_files']==423 and prepared['wrapper_files']==9
assert prepared['configuration']==dict(bytes=4810,sha256="a2d702e39c9d8acd01336c0dbf27b394125438d9276cf8f215250ff7f16fe5d5")
assert prepared['all_original_source_process_resource_gates_preserved'] is True
assert actual['status']=='PASS_COMPLETE_SPATIAL192_NATIVE_CONTROLLER' and actual['admission_only'] is False
assert actual['only_public_protocol_used'] is True and actual['original_fourteen_field_qualification'] is False
assert (actual['cases'],actual['cycles'],actual['snapshots'],actual['frames'])==(192,384,2850,9444)
assert all(actual[k]==prepared[k]==cfg['comparison'][k] for k in ('source','native','pair'))
original_stdin=sys.stdin
stream=io.TextIOWrapper(io.BytesIO(config),encoding='utf-8')
sys.stdin=stream
try:
    exec(compile(body,bootstrap_path,'exec'),{'__name__':'__main__','__file__':bootstrap_path})
finally:
    sys.stdin=original_stdin
    stream.close()
    assert entire(bootstrap_path,11707,"60b11c68851506eccb1065b344806046831ed0560584397f492cd8a8f56d9373",0o644)==body
    assert entire(config_path,4810,"a2d702e39c9d8acd01336c0dbf27b394125438d9276cf8f215250ff7f16fe5d5",0o644)==original_config
    assert entire(preparation_path,2779,"3375e0cdf6b17aebf60ab32d353d81e372ccabf449e49b94ec632e8543655e78",0o644)==preparation
    assert entire(native_path,1488,"725f5090546dfbd170bfb585924d8dd18b28ad02e378e19b8522df93bedf8082",0o644)==native
