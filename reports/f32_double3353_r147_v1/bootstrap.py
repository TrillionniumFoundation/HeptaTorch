import hashlib,json,os,sys
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
C=json.loads(sys.stdin.read());R=Path(C['root']);R.mkdir(exist_ok=False);os.umask(0o022)
assert set(C['files'])=={'controller.py','config.json'}
for name,row in C['files'].items():
 b=row['text'].encode();assert len(b)==row['pin']['bytes'] and hashlib.sha256(b).hexdigest()==row['pin']['sha256']
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['blob']
 with (R/name).open('xb') as f:f.write(b)
 (R/name).chmod(0o644)
f=os.open(R/'config.json',os.O_RDONLY);os.dup2(f,0);os.close(f)
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(R/'controller.py')])
