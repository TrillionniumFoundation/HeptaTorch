import hashlib,json,os,pathlib,stat
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=pathlib.Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  physical={k:str(getattr(s,k))for k in FIELDS};b=f.read()
  assert physical=={k:str(getattr(os.fstat(f.fileno()),k))for k in FIELDS}
 assert physical=={k:str(getattr(p.lstat(),k))for k in FIELDS}and len(b)==s.st_size
 if expected is not None:assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":physical};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row
 return b
def stable():
 for p,row in list(watch.items()):read(p,row)
def members(p):
 result=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  assert all(not(pathlib.Path(d)/n).is_symlink()for n in ds)
  result.extend(str((pathlib.Path(d)/n).relative_to(p))for n in fs)
 return sorted(result)
def put(p,b,mode=0o644):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert read(p)==b
 return {"path":str(p),**pin(b)}
