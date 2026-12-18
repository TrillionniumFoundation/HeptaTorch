import hashlib,os,pathlib,sys
p=pathlib.Path("/tmp/heptatorch-typed-overlap2960-binding-c10d-v1.py")
assert p.parent.resolve(strict=True)==p.parent and not p.exists()
b=sys.stdin.buffer.read()
assert len(b)==16760 and hashlib.sha256(b).hexdigest()=="df45f74ffb5b4ecc0267e3baf0ff44019324c185d845f0ab9dc5ec31f019ba90"
with p.open('xb') as f:
 f.write(b);f.flush();os.fsync(f.fileno())
os.chmod(p,0o600)
assert p.read_bytes()==b and p.stat().st_nlink==1
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(p)])
