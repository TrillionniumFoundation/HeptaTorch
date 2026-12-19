import hashlib,json,os,stat,sys
from pathlib import Path
FENCE=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28c1423d9-774e-6f3a/launch.json')
SOURCE=Path('/tmp/HeptaTorch-adam-default-step3695-public16-native-H-v1/source')
OLD=Path('/tmp/HeptaTorch-adam-default-step3695-public16-native-H-v1/native-sampled-v1')
NEW=Path('/tmp/HeptaTorch-adam-default-step3695-public16-native-H-v1/native-sampled-v2')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def read(path):
 a=path.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink()
 raw=path.read_bytes();z=path.lstat()
 assert tuple(getattr(a,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns'))==tuple(getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns'))
 return raw
raw=read(FENCE)
assert pin(raw)=={'bytes':820,'sha256':'50f0b1f217f02fe6ff2f56b433adeed2349d90dbdd1d47840d17153187cd1367'}
fence=json.loads(raw)
assert fence['schema']=='hepta.remote-launch-retirement.v1' and fence['backend']=='retired_unobserved'
assert fence['job_id']=='1a28c1423d9-774e-6f3a' and fence['request_digest']=='cd8b3e329fa4710c10500852874deb85785eaef8a7ce44e3a15a485e43c04707'
assert fence['original_request_must_not_be_replayed'] is True and fence['historical_execution_outcome']=='unknown' and fence['current_process_quiescence_verified'] is False
assert not OLD.exists() and not OLD.is_symlink() and not NEW.exists() and not NEW.is_symlink()
index=read(SOURCE/'native-source-manifest.json')
assert pin(index)=={'bytes':2688,'sha256':'a85f93eaaadede748e749b5fde016f6bde888f6a1c4df79276196cd015f1defa'}
manifest=json.loads(index)
assert {p.relative_to(SOURCE).as_posix() for p in SOURCE.rglob('*') if p.is_file()}==set(manifest['files'])|{'native-source-manifest.json'}
for name,wanted in manifest['files'].items():
 p=SOURCE/name
 assert not Path(name).is_absolute() and '..' not in Path(name).parts and pin(read(p))==wanted and stat.S_IMODE(p.stat().st_mode)==0o644
assert read(FENCE)==raw and read(SOURCE/'native-source-manifest.json')==index
os.execv('/usr/bin/python3',['/usr/bin/python3',*["-I","-S","-B","/tmp/HeptaTorch-adam-default-step3695-public16-native-H-v1/source/run_native.py","--build-output","/tmp/HeptaTorch-adam-default-step3695-native-H-v1/native-sampled-v1","--supervisor","/tmp/HeptaTorch-adam-default-step3695-public16-native-H-v1/source/basis-process.py","--repository","/tmp/HeptaTorch-joint-training3471-H-v1/repository","--manifest-sha256","a85f93eaaadede748e749b5fde016f6bde888f6a1c4df79276196cd015f1defa","--output","/tmp/HeptaTorch-adam-default-step3695-public16-native-H-v1/native-sampled-v2"]])
