"""Complete byte readers for this portable package; no execution of recorded jobs."""
import base64,hashlib,json,pathlib,stat,sys,types,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
class Data:
 def __init__(self,root,complex_package=None):
  self.root=pathlib.Path(root).resolve();self.cache={};self.index=json.loads(self.file("ARTIFACTS.json"));self.lock=json.loads(self.file("LOCK.json"));self.complex_package=complex_package;self.parent_data=None
 def file(self,rel):
  p=pathlib.PurePosixPath(rel);need(not p.is_absolute()and".."not in p.parts and p.as_posix()==rel,"safe member")
  f=self.root/rel;s=f.lstat();need(stat.S_ISREG(s.st_mode)and not f.is_symlink()and s.st_nlink==1,"regular member")
  return f.read_bytes()
 def verify_files(self):
  files=self.lock["files"];need({p.relative_to(self.root).as_posix()for p in self.root.rglob("*")if p.is_file()}==set(files)|{"LOCK.json","MANIFEST.json"},"complete physical membership")
  for n,e in files.items():
   b=self.file(n);need(pin(b)=={k:e[k]for k in("bytes","sha256")}and git(b)==e["git_blob_sha1"],"public exact member "+n)
  need(json.loads(self.file("MANIFEST.json"))["files"]==dict(files,**{"LOCK.json":dict(**pin(self.file("LOCK.json")),git_blob_sha1=git(self.file("LOCK.json")))}),"complete manifest")
  claims={};seen=set()
  for entry in self.index.values():
   if entry["encoding"]!="zlib+base64-slices"or entry["published"]["sha256"]in seen:continue
   seen.add(entry["published"]["sha256"]);need(entry["slices"],"complete packed artifact")
   for part in entry["slices"]:
    need(set(part)=={"file","offset","length"}and part["file"].startswith("evidence/pool-")and type(part["offset"])is int and type(part["length"])is int,"explicit packed slice")
    a,n=part["offset"],part["length"];raw=self.file(part["file"])
    need(0<=a and 0<n and a+n<=len(raw)<=48000,"bounded packed slice")
    claims.setdefault(part["file"],[]).append((a,a+n))
  need(set(claims)=={n for n in files if n.startswith("evidence/pool-")},"complete packed physical membership")
  for name,intervals in claims.items():
   end=0
   for a,b in sorted(intervals):need(a==end,"packed content has no gap or overlap");end=b
   need(end==len(self.file(name)),"all packed bytes belong to an exact artifact")
 def parent(self):
  if self.parent_data is None:
   spec=json.loads(self.file("PARENT_PACKAGES.json"))["complex"]
   path=pathlib.Path(self.complex_package).resolve()if self.complex_package else self.root.parent/spec["directory"]
   for rel,p in spec["files"].items():
    f=path/rel;need(f.is_file()and not f.is_symlink()and f.stat().st_nlink==1,"regular parent member")
    need(pin(f.read_bytes())==p,"exact immutable parent "+rel)
   m=types.ModuleType("sixth_frozen_parent_data");m.__file__=str(path/"PORTABLE_DATA.py");sys.modules[m.__name__]=m
   exec(compile((path/"PORTABLE_DATA.py").read_bytes(),m.__file__,"exec"),m.__dict__)
   self.parent_data=m.Data(path);self.parent_data.verify_files()
  return self.parent_data
 def raw(self,name):
  e=self.index[name];key=e["published"]["sha256"]
  if key not in self.cache:
   if e["encoding"]=="parent-artifact":
    P=self.parent();entry=P.index[e["parent_logical"]]
    need(entry["published"]==e["published"],"whole borrowed parent identity")
    b=P.raw(e["parent_logical"]);need(pin(b)==e["published"],"all borrowed parent bytes")
    self.cache[key]=b;return b
   if e["encoding"]=="zlib+base64-slices":
    pieces=[]
    for part in e["slices"]:
     raw=self.file(part["file"]);a,n=part["offset"],part["length"]
     need(type(a)is int and type(n)is int and 0<=a and 0<n and a+n<=len(raw)<=48000,"exact bounded artifact slice")
     pieces.append(raw[a:a+n])
   else:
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
