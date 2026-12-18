import hashlib,os,pathlib,stat,sys
p=pathlib.Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3]
s=p.lstat();fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
if not (stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size==n and 0<n<=65536):raise ValueError("exact bounded frozen bootstrap file")
fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
with os.fdopen(fd,"rb") as f:
 if not all(getattr(s,k)==getattr(os.fstat(f.fileno()),k) for k in fields):raise ValueError("same opened frozen bootstrap")
 b=f.read(n+1);t=p.lstat()
 if not all(getattr(s,k)==getattr(t,k)==getattr(os.fstat(f.fileno()),k) for k in fields):raise ValueError("whole frozen bootstrap stable")
if len(b)!=n or hashlib.sha256(b).hexdigest()!=h:raise ValueError("complete frozen bootstrap SHA256")
exec(compile(b,str(p),"exec",dont_inherit=True),{"__name__":"__main__","__file__":str(p)})
