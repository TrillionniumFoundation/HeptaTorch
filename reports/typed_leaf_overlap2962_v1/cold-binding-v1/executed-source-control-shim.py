import hashlib,os,pathlib,stat,sys
p=pathlib.Path('/tmp/heptatorch-typed-overlap2962-source-preparation-c10d-v1.py')
r=sys.stdin.buffer.read()
assert len(r)==336457 and hashlib.sha256(r).hexdigest()=='3dda4c75fc8bbcbae9d5c95217d1cd0e3dc2ba637ef93c8e4c1487f4894d3a12'
with p.open('xb')as f:f.write(r);f.flush();os.fsync(f.fileno())
p.chmod(0o600)
s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and p.read_bytes()==r
os.execv('/usr/bin/python3',['/usr/bin/python3','-I','-S','-B',str(p)])
