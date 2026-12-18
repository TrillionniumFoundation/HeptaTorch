import hashlib,os,pathlib,stat,sys
p=pathlib.Path('/tmp/heptatorch-typed-overlap2960-originals-git-transport-c10d-v2.py')
r=sys.stdin.buffer.read()
assert len(r)==6278 and hashlib.sha256(r).hexdigest()=='5cdfab5738e26b80160563bfe58d9c2975d5bf27693ca16660c6cfea7bd6da0b'
with p.open('xb')as f:f.write(r);f.flush();os.fsync(f.fileno())
p.chmod(0o600)
s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and p.read_bytes()==r
os.execv('/usr/bin/python3',['/usr/bin/python3','-I','-S','-B',str(p)])
