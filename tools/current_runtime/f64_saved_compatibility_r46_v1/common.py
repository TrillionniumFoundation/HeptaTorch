"""Exact byte and physical-identity binding for the public Saved compatibility extension."""
import ast,base64,copy,hashlib,io,json,lzma,os,pathlib,stat,tarfile,types
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row,str(p);watch[str(p)]=row;return b
def stable():
 for p,e in list(watch.items()):read(p,e)
def put(p,b,mode=0o600):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def relpath(n):
 p=pathlib.PurePosixPath(n);assert not p.is_absolute()and".."not in p.parts and all(x not in("","." )for x in p.parts);return p
def tree(root,pins,count):
 root=pathlib.Path(root);assert len(pins)==count and members(root)==sorted(pins),str(root)
 return {n:read(root.joinpath(*relpath(n).parts),e)for n,e in pins.items()}
def dependency(root,index,expected,complete=True):
 root=pathlib.Path(root);I=json.loads(read(root/index,expected))
 if complete:assert members(root)==sorted([index]+list(I["files"]))
 for n,e in I["files"].items():read(root.joinpath(*relpath(n).parts),e)
 return I
def decode_tar(raw,expected):
 assert pin(raw)==expected["compressed"]
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=536870912);plain=dec.decompress(raw,max_length=expected["raw"]["bytes"]+1)
 assert dec.eof and not dec.unused_data and pin(plain)==expected["raw"]
 return tarfile.open(fileobj=io.BytesIO(plain),mode="r:")
def objects(P,L):
 e=L["objects"];encoded=b"".join(read(P/x["file"],x)for x in e["chunks"]);raw=base64.b64decode(encoded,validate=True)
 out={}
 with decode_tar(raw,e)as tf:
  for m in tf:
   assert m.isfile()and not m.linkname and m.name in e["files"]and m.name not in out;relpath(m.name);b=tf.extractfile(m).read();assert len(b)==m.size and pin(b)==e["files"][m.name];out[m.name]=b
 assert set(out)==set(e["files"]);return out
def historical_inputs(P,C):
 dependency(P,"INPUTS.json",C["partial_dependency"]["inputs"],True)
 coverage=C["historical_inputs"];wanted={}
 for n,e in coverage.items():
  d=e["dependency"]
  if d["kind"]=="asset":wanted.setdefault(d["asset"],set()).add(d["member"])
 E=json.loads(read(P/"EVIDENCE.json",C["partial_dependency"]["evidence"]));blobs={}
 for name,needed in wanted.items():
  e=E["evidence_assets"][name];encoded=b"".join(read(P/x["file"],x)for x in e["chunks"]);packed=base64.b64decode(encoded,validate=True)
  seen=set()
  with decode_tar(packed,e)as tf:
   ms=tf.getmembers();assert len({m.name for m in ms})==len(ms)
   mr=tf.extractfile("ARCHIVE_MANIFEST.json").read();assert pin(mr)==e["manifest"];idx=json.loads(mr);assert set(m.name for m in ms)==set(idx["files"])|{"ARCHIVE_MANIFEST.json"}
   for m in ms:
    assert m.isfile()and not m.linkname;relpath(m.name);b=tf.extractfile(m).read();assert len(b)==m.size
    if m.name=="ARCHIVE_MANIFEST.json":continue
    assert pin(b)==idx["files"][m.name]
    if m.name in needed:blobs[(name,m.name)]=b;seen.add(m.name)
  assert seen==needed
 out={}
 for n,e in coverage.items():
  d=e["dependency"];b=read(P/d["file"],e)if d["kind"]=="direct"else blobs[(d["asset"],d["member"])]
  assert pin(b)=={k:e[k]for k in("bytes","sha256")};out[n]=b
 assert len(out)==227 and sum(n.startswith("payload/")for n in out)==208 and sum(n.startswith("old57/")for n in out)==14 and sum(n.startswith("messages/")for n in out)==5
 return out
def derive(raw,edits):
 out=raw
 for e in edits:
  a,b=e["before"].encode(),e["after"].encode();assert a!=b and out.count(a)==e["count"];out=out.replace(a,b,e["count"])
 restore=out
 for e in reversed(edits):
  a,b=e["before"].encode(),e["after"].encode();assert restore.count(b)==e["count"];restore=restore.replace(b,a,e["count"])
 assert restore==raw;return out
