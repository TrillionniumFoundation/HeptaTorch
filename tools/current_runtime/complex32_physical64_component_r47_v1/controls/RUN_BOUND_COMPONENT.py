import hashlib,os,stat,sys
runner,rs,qn,qs=sys.argv[1:]
def read(p,d):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 finally:os.close(fd)
 assert hashlib.sha256(b).hexdigest()==d
 return b
code=read(runner,rs);read(qn,qs);sys.argv=[runner,qn,qs]
exec(compile(code,runner,"exec"),{"__name__":"__main__","__file__":runner})
