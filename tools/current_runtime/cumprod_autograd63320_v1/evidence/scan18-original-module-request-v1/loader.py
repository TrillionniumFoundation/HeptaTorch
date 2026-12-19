from pathlib import Path
import hashlib,os,sys
os.umask(0o022)
b=sys.stdin.buffer.read(7489)
assert len(b)==7488 and hashlib.sha256(b).hexdigest()=="cbab4dfc5740dbf214dd5e0dcd812d7f28e6408e5b379ae4fa1a8e3a08c1d4af"
r=Path("/tmp/HeptaTorch-scanad18-math-check-request-H-v1");r.mkdir(parents=True,exist_ok=False)
p=r/'check.py'
with p.open('xb') as f:f.write(b)
p.chmod(0o644)
assert p.read_bytes()==b
exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})
