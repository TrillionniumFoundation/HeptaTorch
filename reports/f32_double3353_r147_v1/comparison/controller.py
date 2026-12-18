import gzip,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
os.umask(0o022)
C=json.loads(sys.stdin.read());R=Path(__file__).parent
def need(value,message):
 if not value:raise ValueError(message)
def read(path):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'ordinary entire evidence '+str(path))
 raw=path.read_bytes();after=path.lstat()
 need(all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable entire evidence '+str(path))
 return raw
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
 with path.open('xb') as f:f.write(raw)
 return pin(raw)
bound={}
def get(path):
 raw=read(path);bound[str(path)]=pin(raw);return raw
for name,row in C['files'].items():
 need(name in ('compare.py','comparator-inverse.json'),'exact frozen file population')
 raw=row['text'].encode();need(pin(raw)==row['pin'],'whole frozen bytes '+name)
 need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob'],'whole frozen Git blob '+name)
 with (R/name).open('xb') as f:f.write(raw)
 (R/name).chmod(0o644);bound[str(R/name)]=row['pin']
need(set(C['files'])=={'compare.py','comparator-inverse.json'},'whole executable capsule')
inverse=json.loads(get(R/'comparator-inverse.json'));original=inverse['complete_original']
need(pin(original.encode())==inverse['original'],'whole original comparator')
current=original
for edit in inverse['edits']:
 at=edit['offset'];need(current[at:at+len(edit['before'])]==edit['before'],'literal original edit offset')
 current=current[:at]+edit['after']+current[at+len(edit['before']):]
need(current.encode()==get(R/'compare.py') and pin(current.encode())==inverse['derived'],'whole comparator forward derivation')
for edit in reversed(inverse['edits']):
 at=edit['offset'];need(current[at:at+len(edit['after'])]==edit['after'],'literal inverse offset')
 current=current[:at]+edit['before']+current[at+len(edit['after']):]
need(current==original,'entire original comparator inverse')
supervisor=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py')
need(pin(get(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole unchanged original supervisor')
spec=importlib.util.spec_from_file_location('unchanged_original_process',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
get(Path(__file__));get(R/'config.json')
logs=R/'comparison-process';logs.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(R/'compare.py')]
save(logs/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=900))
terminal=P.execute(argv,logs,900,cwd=R,mirror_stderr=True);save(logs/'terminal.json',terminal)
for channel in ('stdout','stderr'):
 need(pin(get(logs/('runner.'+channel)))==dict(bytes=terminal[channel+'_bytes'],sha256=terminal[channel+'_sha256']),'whole original comparison stream')
native=Path('/data/heptatorch-native-gap-r6-double3353-native16-r147-v1/native-f32-double16/actual/report.json')
raw=get(native);need(pin(raw)==dict(bytes=4979542,sha256='d2e13da317f29954ba6c6792b2c3fb90f193bccdc324f4fccfdffc2c90b19959'),'entire original actual native16 observation')
compressed=gzip.compress(raw,compresslevel=9,mtime=0)
need(gzip.decompress(compressed)==raw,'whole lossless native transport inverse')
target=R/'complete-native-observation.json.gz'
with target.open('xb') as f:f.write(compressed)
transport=dict(original_path=str(native),original=pin(raw),gzip_path=str(target),gzip=pin(compressed),all_original_bytes_preserved=True)
comparison=Path('/data/heptatorch-native-gap-r6-double3353-value-comparison-r147-v1/report.json')
comparison_pin=pin(get(comparison)) if comparison.exists() else None
for path,wanted in bound.items():need(pin(read(path))==wanted,'all complete inputs unchanged')
complete=(terminal['stdout_EOF'] and terminal['stderr_EOF'] and not any(terminal.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')))
report=dict(schema='heptatorch.double3353.strict-comparison-and-lossless-transport.r147.v1',status='PASS_ORIGINAL14_AND_NATIVE_TRANSPORT_ONLY' if complete and terminal['exit_code']==0 and terminal['stderr_bytes']==0 else 'FAIL_ORIGINAL14_COMPARISON',terminal=terminal,comparison=bool(comparison_pin),comparison_report=comparison_pin,transport=transport,whole_original_comparator_inverse=True,complete_inputs=bound,fixed_reference_not_reexecuted=True,numerically_qualified=False,full_cold_and_custody_join_completed=False,full_pytorch_rewrite_complete=False)
save(R/'report.json',report)
print(json.dumps({k:report[k] for k in ('status','comparison_report','transport')}),flush=True)
raise SystemExit(0 if report['status']=='PASS_ORIGINAL14_AND_NATIVE_TRANSPORT_ONLY' else 1)
