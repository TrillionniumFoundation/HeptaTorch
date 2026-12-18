import hashlib,os,pathlib,stat,sys
p=pathlib.Path('/tmp/heptatorch-typed-overlap2960-complete-originals-c10d-v1.py')
r=sys.stdin.buffer.read()
assert len(r)==210562 and hashlib.sha256(r).hexdigest()=='54f2f09396822ab7426ce2ed57a49faaca4445061892129b7719bb88aa269e6e'
with p.open('xb')as f:f.write(r);f.flush();os.fsync(f.fileno())
p.chmod(0o600)
s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and p.read_bytes()==r
os.execv('/usr/bin/python3',['/usr/bin/python3','-I','-S','-B',str(p)])
