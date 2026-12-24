import sys
if sys.flags.optimize:raise RuntimeError('Python assertions must remain enabled')
"""Restore the exact content-addressed source bundle into a fresh directory."""
import argparse,base64,hashlib,json,lzma,os,re,stat
from pathlib import Path,PurePosixPath
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def obj(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=obj)
def safe(name):
 p=PurePosixPath(name)
 assert isinstance(name,str)and name and not p.is_absolute()and p.as_posix()==name and all(x not in("",".","..")for x in p.parts)and "\\"not in name and "\x00"not in name
 return p
def read(p):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents))
 fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;s=tuple(getattr(a,k)for k in fields);b=f.read();assert s==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert s==tuple(getattr(p.stat(),k)for k in fields);return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args();N=Path(__file__).resolve().parent;O=Path(a.output).absolute()
 assert not O.exists()and not any(x.is_symlink()for x in O.parents)
 lock=parse(read(N/"NAMESPACE.json"));expected=lock["files"]
 assert {p.relative_to(N).as_posix()for p in N.rglob("*")if p.is_file()}==set(expected)|{"NAMESPACE.json"}
 for name,e in expected.items():
  safe(name);assert pin(read(N/name))=={k:e[k]for k in("bytes","sha256")}and stat.S_IMODE((N/name).stat().st_mode)==e["mode"]
 index_raw=read(N/"SOURCE_BUNDLE.json");index=parse(index_raw);compressed=[]
 for i,e in enumerate(index["shards"]):
  safe(e["name"]);b=read(N/e["name"]);assert pin(b)=={k:e[k]for k in("bytes","sha256")}
  q=parse(b);assert q["index"]==i
  chunk=base64.b64decode(q["data"],validate=True);assert pin(chunk)==q["decoded"];compressed.append(chunk)
 compressed=b"".join(compressed);assert pin(compressed)==index["compressed"]
 z=lzma.LZMADecompressor();raw=z.decompress(compressed,max_length=index["uncompressed"]["bytes"]+1)
 assert z.eof and not z.unused_data and pin(raw)==index["uncompressed"]
 payload=parse(raw);files=payload["files"];blobs={}
 assert len(files)==index["file_count"]and len(payload["blobs"])==index["blob_count"]
 for digest,e in payload["blobs"].items():
  assert re.fullmatch("[0-9a-f]{64}",digest)
  b=base64.b64decode(e["data"],validate=True);assert pin(b)=={"bytes":e["bytes"],"sha256":digest};blobs[digest]=b
 assert {v["sha256"]for v in files.values()}==set(blobs)
 for name,e in files.items():
  safe(name);assert type(e["mode"])is int and e["mode"]in(0o600,0o644,0o664,0o700,0o755)
  assert pin(blobs[e["sha256"]])=={k:e[k]for k in("bytes","sha256")}
 O.mkdir(parents=True,mode=0o700)
 for name,e in sorted(files.items()):
  p=O/name;p.parent.mkdir(parents=True,exist_ok=True,mode=0o700);b=blobs[e["sha256"]]
  with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),e["mode"]);f.flush();os.fsync(f.fileno())
  assert pin(read(p))=={k:e[k]for k in("bytes","sha256")}and stat.S_IMODE(p.stat().st_mode)==e["mode"]
 assert {p.relative_to(O).as_posix()for p in O.rglob("*")if p.is_file()}==set(files)
 report={"schema":"heptatorch.source-restoration.r46.v1","status":"PASS_EXACT_MEMBERS_BYTES_MODES","bundle":pin(index_raw),"files":files,"count":len(files),"bytes":sum(v["bytes"]for v in files.values()),"native_or_worker_executed":False}
 b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
 with (O/"RESTORATION.json").open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 print(json.dumps({"status":report["status"],"count":report["count"],"bytes":report["bytes"],"restoration":pin(b)},sort_keys=True))
if __name__=="__main__":main()
