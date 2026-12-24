import base64,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(p):
 q=PurePosixPath(p)
 assert isinstance(p,str)and p and not q.is_absolute()and "\\"not in p and str(q)==p and all(x not in("",".","..")for x in q.parts),p
 return q
def read(p,e=None):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1
  fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");a=tuple(getattr(st,k)for k in fields);b=f.read();assert a==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert a==tuple(getattr(p.stat(),k)for k in fields)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 return b
def put(p,b,mode):
 p=Path(p);assert mode in(0o600,0o644,0o700,0o755)
 p.parent.mkdir(parents=True,exist_ok=True);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode
def namespace(root):
 root=Path(root);m=json.loads(read(root/"PUBLIC_MANIFEST.json"));members={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
 assert members==set(m["files"])|{"PUBLIC_MANIFEST.json"} and not any(p.is_symlink()for p in root.rglob("*"))
 for name,e in m["files"].items():safe(name);read(root/name,e);assert stat.S_IMODE((root/name).stat().st_mode)==e["mode"]
 return m
def payload(root,ns):
 root=Path(root);B=json.loads(read(Path(ns)/"SOURCE_BUNDLE.json"))
 assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(B["files"])and not any(p.is_symlink()for p in root.rglob("*"))
 for name,e in B["files"].items():safe(name);read(root/name,e);assert stat.S_IMODE((root/name).stat().st_mode)==e["mode"]
 return B
