import hashlib,json,os,sys
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-adam-default-step3695-public16-strict-H-v1')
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
