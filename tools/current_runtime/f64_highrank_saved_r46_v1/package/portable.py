"""Strict file binding for the two-function F64 high-rank correction."""
import hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
WATCH={}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not any(p.is_symlink()for p in(path,*path.parents)),"direct single regular file: "+str(path));physical={k:str(getattr(a,k))for k in FIELDS};raw=path.read_bytes();need(physical=={k:str(getattr(path.lstat(),k))for k in FIELDS},"stable file: "+str(path))
 if isinstance(expected,str):need(pin(raw)["sha256"]==expected,"digest: "+str(path))
 elif expected is not None:need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"bytes/digest: "+str(path))
 row={**pin(raw),"physical":physical};need(str(path)not in WATCH or WATCH[str(path)]==row,"same file throughout: "+str(path));WATCH[str(path)]=row;return raw
def put(path,raw):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 need(read(path)==raw,"durable exact output");return {"path":str(path),**pin(raw)}
def tree(root,pins):
 root=Path(root);need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),"exact tree: "+str(root));return {n:read(root/n,e)for n,e in pins.items()}
def stable():
 for path,row in list(WATCH.items()):read(path,row)
def source_inputs(root,expected):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"run with -I -B -S and assertions")
 root=Path(root);index=json.loads(read(root/"SOURCE_INPUTS.json",expected))
 for name,row in index["files"].items():
  p=Path(name);need(not p.is_absolute()and ".."not in p.parts,"relative package member");read(root/p,row)
 return index,json.loads(read(root/"SOURCE_CONTRACT.json"))
def archive(raw,pins):
 result={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz")as tar:
  for member in tar:
   p=Path(member.name);need(member.isfile()and not p.is_absolute()and ".."not in p.parts and member.name in pins and member.name not in result,"exact regular archive member")
   need(member.size==pins[member.name]["bytes"],"bounded archive member");stream=tar.extractfile(member);need(stream is not None,"archive stream");data=stream.read(member.size+1);need(pin(data)==pins[member.name],"archive member bytes");result[member.name]=data
 need(set(result)==set(pins),"complete archive membership");return result
