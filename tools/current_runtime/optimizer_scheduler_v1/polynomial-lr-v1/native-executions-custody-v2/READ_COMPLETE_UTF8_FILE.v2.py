import pathlib,sys,json,hashlib,os,resource,signal,stat
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));resource.setrlimit(resource.RLIMIT_CPU,(5,5));signal.alarm(10)
p=pathlib.Path(sys.argv[1]);assert not any(x.is_symlink()for x in(p,*p.parents))
with p.open('rb')as f:
 a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
fields=['st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns']
assert [getattr(a,k)for k in fields]==[getattr(z,k)for k in fields]==[getattr(p.lstat(),k)for k in fields]and len(b)==a.st_size
print(json.dumps({'raw':b.decode('utf-8'),'pin':{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()},'physical':[str(getattr(a,k))for k in fields]},ensure_ascii=False))