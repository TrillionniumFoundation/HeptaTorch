#!/usr/bin/env python3
"""Restore the published failed160 data-only archive, including every case gzip."""
import argparse,base64,hashlib,io,json,os,stat,sys,tarfile,zlib
from pathlib import Path,PurePosixPath
def need(value,label):
 if not value:raise ValueError(label)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size<=16777216,"bounded regular file")
 with path.open("rb") as f:b=f.read(s.st_size+1);need(f.read(1)==b"","whole EOF")
 q=path.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(q.st_dev,q.st_ino,q.st_size,q.st_mode,q.st_mtime_ns,q.st_ctime_ns) and len(b)==s.st_size,"stable complete file")
 return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--index",type=Path,required=True);p.add_argument("--sha256",required=True);p.add_argument("--parts-root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated data restoration")
 iraw=read(a.index);need(pin(iraw)["sha256"]==a.sha256,"complete pinned index");D=json.loads(iraw)
 need(pin(read(Path(__file__)))==D["restorer"],"complete pinned restorer")
 chunks=[];bound=[];offset=0
 for row in D["parts"]:
  rel=PurePosixPath(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and len(rel.parts)==1,"literal part name")
  path=a.parts_root/row["path"];b=read(path);need(pin(b)==row["encoded"],"whole encoded fragment")
  need(b.endswith(b"\n") and b.count(b"\n")==1,"exact base64 LF");q=base64.b64decode(b[:-1],validate=True)
  need(pin(q)==row["chunk"] and row["offset"]==offset,"complete decoded fragment and offset")
  chunks.append(q);bound.append((path,b));offset+=len(q)
 packed=b"".join(chunks);need(pin(packed)==D["archive"] and len(chunks)==43,"whole archive and all43 parts")
 dec=zlib.decompressobj(31);raw=dec.decompress(packed,D["raw_tar"]["bytes"]+1)
 need(len(raw)<=D["raw_tar"]["bytes"] and not dec.unconsumed_tail,"bounded tar expansion")
 raw+=dec.flush();need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==D["raw_tar"],"whole gzip CRC EOF and tar identity")
 expected=D["files"];need(len(expected)==164,"all164 original derived artifacts")
 need(not a.output.exists(),"fresh restoration directory");a.output.mkdir(mode=0o700,parents=True)
 actual=[]
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as archive:
  members=archive.getmembers();need([m.name for m in members]==[r["path"] for r in expected],"complete exact tar member order")
  for m,row in zip(members,expected):
   rel=PurePosixPath(m.name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==m.name,"literal artifact path")
   need(m.isfile() and m.size==row["bytes"] and m.mode==row["mode"],"whole member metadata")
   with archive.extractfile(m) as f:b=f.read(m.size+1);need(f.read(1)==b"","whole member EOF")
   need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"complete member bytes")
   path=a.output/"artifacts"/rel;path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
   with path.open("xb") as f:f.write(b)
   os.chmod(path,row["mode"]);need(read(path)==b and stat.S_IMODE(path.lstat().st_mode)==row["mode"],"whole restored bytes and mode")
   actual.append(row)
 for path,b in bound:need(read(path)==b,"all43 full input fragments unchanged")
 need(read(a.index)==iraw,"complete index unchanged")
 result={"status":"PASS_ALL164_PUBLISHED_DATA_READER_ARTIFACTS_RESTORED","files":actual,"file_count":len(actual),"file_bytes":sum(r["bytes"] for r in actual),"archive":D["archive"],"raw_tar":D["raw_tar"],"parts":D["parts"],"original_runtime_failures_preserved":4,"new_native_Torch_or_observer_execution":False}
 out=encode(result)
 with (a.output/"report.json").open("xb") as f:f.write(out)
 need(read(a.output/"report.json")==out,"whole restoration report readback")
 print(json.dumps({"status":result["status"],"files":len(actual),"report":pin(out)},sort_keys=True))
if __name__=="__main__":raise SystemExit(main())
