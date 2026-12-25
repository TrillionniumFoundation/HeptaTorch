import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Restore the qualified AdamW source increment and verify exact parent inverses."""
import argparse,collections,copy,hashlib,json,lzma,os,re,stat,struct,subprocess,types
from pathlib import Path,PurePosixPath
sys.dont_write_bytecode=True
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def safe(s):
 p=PurePosixPath(s)
 assert isinstance(s,str)and s and not p.is_absolute()and p.as_posix()==s and "\\"not in s and "\x00"not in s and all(x not in("",".","..")for x in p.parts)
 return p
def read(p,e=None):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents))
 fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  identity=tuple(getattr(a,k)for k in fields);b=f.read();assert identity==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert identity==tuple(getattr(p.stat(),k)for k in fields)
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def put(p,b,mode=0o600):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),mode);f.flush();os.fsync(f.fileno())
 assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode
def inventory(ns,name,expected=None):
 lock=parse(read(ns/name,expected));files=lock["files"]
 assert {p.relative_to(ns).as_posix()for p in ns.rglob("*")if p.is_file()}==set(files)|{name}
 assert not any(p.is_symlink()for p in ns.rglob("*"))
 for rel,e in files.items():safe(rel);read(ns/rel,e);assert stat.S_IMODE((ns/rel).stat().st_mode)==e["mode"]
 return lock
def module(p,name):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(read(p),str(p),"exec"),m.__dict__);return m
def run(root,label,argv,timeout=900,parse_output=True):
 p=subprocess.run(argv,capture_output=True,env={"PATH":""},timeout=timeout)
 put(root/"processes"/(label+".stdout"),p.stdout);put(root/"processes"/(label+".stderr"),p.stderr)
 put(root/"processes"/(label+".json"),enc({"argv":argv,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True}))
 assert p.returncode==0 and not p.stderr,label
 return parse(p.stdout)if parse_output else {"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr)}

import base64,io,tarfile
def restore(ns,out):
 inventory(ns,"LOCK.json");Q=parse(read(ns/"RECORDS_BUNDLE.json"))
 assert not out.exists();out.mkdir(parents=True,mode=0o700)
 archive=out/"records.tar.xz";total=0;digest=hashlib.sha256()
 with archive.open("xb")as f:
  for e in Q["shards"]:
   safe(e["path"]);text=read(ns/e["path"],e["stored"]);assert text.endswith(b"\n")
   b=base64.b64decode(text[:-1],validate=True);assert pin(b)==e["decoded"];f.write(b);digest.update(b);total+=len(b)
  f.flush();os.fsync(f.fileno())
 assert {"bytes":total,"sha256":digest.hexdigest()}==Q["archive"]
 seen=set();I=None
 with lzma.open(archive,"rb")as z:
  with tarfile.open(fileobj=z,mode="r|")as tar:
   for t in tar:
    safe(t.name);assert t.isfile()and not t.issym()and not t.islnk()and t.name not in seen and t.mode==0o644 and t.uid==t.gid==t.mtime==0
    seen.add(t.name);f=tar.extractfile(t);b=f.read();assert len(b)==t.size
    if I is None:
     assert t.name=="INDEX.json"and pin(b)==Q["index"];I=parse(b);put(out/"INDEX.json",b);continue
    assert t.name.startswith("blobs/");sha=t.name.removeprefix("blobs/");assert "/"not in sha and sha in I["blobs"];assert pin(b)==I["blobs"][sha]and pin(b)["sha256"]==sha;put(out/"blobs"/sha,b)
 assert I is not None and seen=={"INDEX.json"}|{"blobs/"+s for s in I["blobs"]}
 assert len(I["files"])==Q["logical_files"]and len(I["blobs"])==Q["unique_blobs"]
 assert sum(x["public"]["bytes"]for x in I["files"].values())==Q["logical_bytes"]and sum(x["bytes"]for x in I["blobs"].values())==Q["unique_bytes"]
 for rel,e in I["files"].items():
  safe(rel);assert e["blob"]==e["public"]["sha256"]and e["public"]==I["blobs"][e["blob"]]
  b=read(out/"blobs"/e["blob"],e["public"]);put(out/"files"/rel,b,0o644)
 files={p.relative_to(out/"files").as_posix()for p in(out/"files").rglob("*")if p.is_file()}
 assert files==set(I["files"])
 for rel,e in I["files"].items():read(out/"files"/rel,e["public"])
 result={"status":"PASS_COMPLETE_PUBLIC_RECORDS_MEMBERS_BYTES","files":len(I["files"]),"blobs":len(I["blobs"]),"bytes":Q["logical_bytes"],"archive":Q["archive"],"index":Q["index"],"private_originals_publicly_recoverable":False,"new_native_Torch_or_comparer_executed":False}
 put(out/"RESTORATION.json",enc(result));inventory(ns,"LOCK.json");return result
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args()
 result=restore(Path(__file__).absolute().parent,Path(a.output).absolute());print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
