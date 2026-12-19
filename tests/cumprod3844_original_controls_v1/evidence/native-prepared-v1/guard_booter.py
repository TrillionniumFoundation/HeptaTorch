import hashlib,stat,sys
from pathlib import Path
p=Path(sys.argv[1]);s=p.lstat();b=p.read_bytes()
assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
assert len(b)==4573 and hashlib.sha256(b).hexdigest()=="e9a8d81d17745939e988ca3653d8bf8d7dfcc17b4be6a8947c02835ddf7134f2"
sys.argv=sys.argv[1:]
exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),dict(__name__="__main__",__file__=str(p)))
