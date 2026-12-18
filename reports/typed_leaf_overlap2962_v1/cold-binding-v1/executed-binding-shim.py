import hashlib,os,pathlib,stat,sys
p=pathlib.Path('/tmp/heptatorch-typed-overlap2962-binding-source-check-c10d-v1.py')
r=sys.stdin.buffer.read()
assert len(r)==97232 and hashlib.sha256(r).hexdigest()=='0db685536e6a02d9cba5bb2fa9247a4ad62598fce05a3fc4b1571423c9914af5'
with p.open('xb')as f:f.write(r);f.flush();os.fsync(f.fileno())
p.chmod(0o600)
s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and p.read_bytes()==r
os.execv('/usr/bin/python3',['/usr/bin/python3','-I','-S','-B',str(p)])
