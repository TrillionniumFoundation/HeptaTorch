import base64,hashlib,json,os,sys
from pathlib import Path
r=sys.stdin.buffer.read(214554)
assert len(r)==214553 and hashlib.sha256(r).hexdigest()=='bfd00a17be0a2593fe058b5a88b6bc3c507c9dbca3211211b7c6e00021e1aa74'
v=json.loads(r);root=Path('/tmp/HeptaTorch-saved3840-reshape36-pure-binding-v2-stage-H-v1');assert not root.exists();os.umask(0o022);root.mkdir()
seen=set()
for x in v['files']:
 p=Path(x['path']);assert not p.is_absolute() and '..' not in p.parts and p.as_posix()==x['path'] and x['path'] not in seen;seen.add(x['path']);b=base64.b64decode(x['base64'],validate=True);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'] and x['mode']==420;t=root/p;t.parent.mkdir(parents=True,exist_ok=True)
 with t.open('xb')as f:f.write(b)
 t.chmod(420);assert t.read_bytes()==b
assert len(seen)==18
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(root/'run.py')])
