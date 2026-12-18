#!/usr/bin/env python3
"""Bounded byte-exact reconstruction of existing gzip transport parts."""
import argparse,base64,hashlib,json,os,stat,sys,zlib
from pathlib import Path,PurePosixPath
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def key(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and a.st_size<=33554432,"bounded regular whole input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  need(key(a)==key(os.fstat(fd)),"open identity")
  with os.fdopen(fd,"rb",closefd=False) as f:b=f.read(33554433)
  need(key(a)==key(os.fstat(fd))==key(p.lstat()) and len(b)==a.st_size,"stable whole read")
 finally:os.close(fd)
 return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(read(p)==b,"whole output readback")
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def decode(b):return json.loads(b,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--sha256",required=True);a=p.parse_args()
 raw=read(a.config);need(pin(raw)["sha256"]==a.sha256,"whole frozen configuration");D=decode(raw)
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated reconstruction")
 O=Path(D["output"]);O.mkdir(parents=True,exist_ok=False);parts=[];bound={};offset=0;version=None
 for row in D["parts"]:
  f=Path(row["path"]);b=read(f);need(pin(b)==row["pin"],"whole immutable response bytes");bound[str(f)]=pin(b);r=decode(b)
  if "content" in r:
   need(not r.get("isError"),"successful original read")
   r=r.get("structuredContent") or decode(next(x["text"].encode() for x in r["content"] if x["type"]=="text"))
  q=base64.b64decode(r["data_base64"],validate=True)
  if version is None:version=r["version"]
  need(r["path"]==D["remote_path"] and r["size"]==D["gzip"]["bytes"] and r["version"]==version and r["offset"]==offset and r["next_offset"]==offset+len(q) and hashlib.sha256(q).hexdigest()==r["chunk_sha256"],"complete bound chunk")
  offset+=len(q);need(r["eof"]==(offset==D["gzip"]["bytes"]),"literal original EOF");parts.append(q)
 compressed=b"".join(parts);need(pin(compressed)==D["gzip"],"entire original gzip identity")
 d=zlib.decompressobj(31);b=d.decompress(compressed,D["raw"]["bytes"]+1)
 need(len(b)<=D["raw"]["bytes"] and not d.unconsumed_tail,"bounded deflate output")
 b+=d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==D["raw"],"whole gzip CRC/EOF and raw identity")
 write(O/"payload.json.gz",compressed);write(O/"payload.json",b)
 files={}
 if D["kind"]!="numeric":
  bundle=decode(b)
  for name,row in bundle["files"].items():
   rel=PurePosixPath(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"literal relative file path")
   if "text" in row:q=row["text"].encode()
   elif "data_base64" in row:
    need(set(row)=={"bytes","sha256","mode","data_base64"},"exact current archive row schema")
    q=base64.b64decode(row["data_base64"],validate=True)
    row={**row,"pin":{"bytes":row["bytes"],"sha256":row["sha256"]}}
   elif row["encoding"]=="utf-8":q=row["content"].encode()
   else:need(row["encoding"]=="base64","known byte encoding");q=base64.b64decode(row["content"],validate=True)
   need(pin(q)==row["pin"],"whole archived file payload");f=O/"files"/rel;write(f,q);os.chmod(f,row["mode"]);need(read(f)==q and stat.S_IMODE(f.stat().st_mode)==row["mode"],"all bytes and mode readback");files[name]=row["pin"]
 for name,want in bound.items():need(pin(read(Path(name)))==want,"all original responses reread")
 result=dict(status="PASS_COMPLETE_GZIP_AND_ALL_PAYLOAD_BYTES",kind=D["kind"],gzip=pin(compressed),raw=pin(b),files=files,parts=bound,all_modes_preserved=True,native_executed=False,Torch_executed=False)
 out=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();write(O/"report.json",out);print(json.dumps(dict(status=result["status"],kind=D["kind"],files=len(files),report=pin(out),raw=pin(b))))
if __name__=="__main__":main()
