"""Complete byte readers for this portable package; no execution of recorded jobs."""
import base64,hashlib,json,pathlib,stat,sys,types,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
class Data:
 def __init__(self,root):
  self.root=pathlib.Path(root).resolve();self.cache={};self.index=json.loads(self.file("ARTIFACTS.json"));self.lock=json.loads(self.file("LOCK.json"))
 def file(self,rel):
  p=pathlib.PurePosixPath(rel);need(not p.is_absolute()and".."not in p.parts and p.as_posix()==rel,"safe member")
  f=self.root/rel;s=f.lstat();need(stat.S_ISREG(s.st_mode)and not f.is_symlink()and s.st_nlink==1,"regular member")
  return f.read_bytes()
 def verify_files(self):
  files=self.lock["files"];need({p.relative_to(self.root).as_posix()for p in self.root.rglob("*")if p.is_file()}==set(files)|{"LOCK.json","MANIFEST.json"},"complete physical membership")
  for n,e in files.items():
   b=self.file(n);need(pin(b)=={k:e[k]for k in("bytes","sha256")}and git(b)==e["git_blob_sha1"],"public exact member "+n)
  need(json.loads(self.file("MANIFEST.json"))["files"]==dict(files,**{"LOCK.json":dict(**pin(self.file("LOCK.json")),git_blob_sha1=git(self.file("LOCK.json")))}),"complete manifest")
 def raw(self,name):
  e=self.index[name];key=e["published"]["sha256"]
  if key not in self.cache:
   need(e["encoding"]=="zlib+base64-parts"and e["parts"],"original complete encoding")
   pieces=[self.file(n)for n in e["parts"]];need(all(0<len(x)<=48000 for x in pieces),"physical part limit")
   packed=base64.b64decode(b"".join(pieces),validate=True);d=zlib.decompressobj();b=d.decompress(packed)+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==e["published"],"logical whole identity")
   self.cache[key]=b
  need(pin(self.cache[key])==e["published"],"deduplicated whole bytes");return self.cache[key]
 def obj(self,name):return json.loads(self.raw(name))
 def original(self,name,p):need(self.index[name]["original"]=={k:p[k]for k in("bytes","sha256")},"original logical pin "+name)
 def load(self,name,rel):
  m=types.ModuleType(name);m.__file__=str(self.root/"logical"/rel);sys.modules[name]=m;exec(compile(self.raw(rel),m.__file__,"exec"),m.__dict__);return m
 def all_artifacts(self):
  for n in self.index:self.raw(n)
