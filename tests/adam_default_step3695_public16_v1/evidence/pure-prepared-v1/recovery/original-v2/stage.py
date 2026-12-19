import hashlib,json,stat
from pathlib import Path
p=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28c1ac2f9-774e-6fa8/launch.json')
a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
b=p.read_bytes();z=p.lstat()
assert tuple(getattr(a,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns'))==tuple(getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns'))
assert len(b)==820 and hashlib.sha256(b).hexdigest()=='479612dbb248bc4d4784c1f9b5c83bb96bae46edfe3b168230e8e6270a04d4ee'
f=json.loads(b)
assert f['backend']=='retired_unobserved' and f['schema']=='hepta.remote-launch-retirement.v1'
assert f['job_id']=='1a28c1ac2f9-774e-6fa8' and f['request_digest']=='aa19014fff31356fdbde154a8f0dc1bb8ce705dfde2d86ab92dc91a89c81e6a5'
assert f['original_request_must_not_be_replayed'] and f['historical_execution_outcome']=='unknown' and f['current_process_quiescence_verified'] is False
old=Path('/tmp/HeptaTorch-adam-default-step3695-public16-strict-H-v1')
assert not old.exists() and not old.is_symlink()
import hashlib,json,os,sys
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-adam-default-step3695-public16-strict-H-v2')
TRANSPORT=Path('/tmp/HeptaTorch-adam3695-public16-pure-transport-v1.json')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=TRANSPORT.read_bytes()
assert pin(raw)=={'bytes':681766,'sha256':'2231e77d02cfc31951ac4446ec9b513ee24fd66f34b67e04238619c3bfa2a5f7'}
data=json.loads(raw)
assert data['schema']=='heptatorch.adam3695.public16-complete-join-transport.v1' and len(data['files'])==48
assert not ROOT.exists()
ROOT.mkdir();source=ROOT/'source';source.mkdir()
for row in data['files']:
 name=Path(row['path'])
 assert not name.is_absolute() and '..' not in name.parts and name.as_posix()==row['path']
 content=row['content'].encode()
 assert pin(content)=={k:row[k] for k in ('bytes','sha256')}
 path=source/name;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(content)
 path.chmod(0o644)
 assert path.read_bytes()==content and path.stat().st_nlink==1
assert TRANSPORT.read_bytes()==raw
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(source/'check_source.py'),'--output',str(ROOT/'gate/source-admission.json')])
