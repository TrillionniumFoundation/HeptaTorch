#!/usr/bin/env python3
"""Restore the complete pinned source union and its three frozen parents."""
import argparse,hashlib,io,json,lzma,os,stat,sys,tarfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
ARCHIVE="0a3ca6a8390174a0ac789c7e266413f14e9eddfdca43170fca651496fd4f1d36"
MANIFEST="b25bea5ba9f126279da4620decaa6f17944f47160d955b940c1edc42647940dc"
def need(v,m):
 if not v:raise ValueError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p,pin):
 a=p.lstat();need(p.resolve()==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical input")
 raw=p.read_bytes();b=p.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b)and len(raw)==a.st_size and sha(raw)==pin,"whole pinned input");return raw
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"use unoptimized -I -S -B")
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 archive=read(HERE/"source-union.tar.xz",ARCHIVE);manifest=json.loads(read(HERE/"manifest.json",MANIFEST));rows=manifest["members"]
 need(len(rows)==manifest["file_count"]and len({r["name"]for r in rows})==len(rows),"complete distinct member list")
 plain=lzma.decompress(archive,memlimit=128*1024*1024);need(len(plain)<=64*1024*1024,"bounded complete source tar")
 out=a.output.absolute();need(out.parent.resolve()==out.parent and not out.exists(),"new output under canonical parent")
 with tarfile.open(fileobj=io.BytesIO(plain),mode="r:")as t:
  members=t.getmembers();need([m.name for m in members]==[r["name"]for r in rows],"exact member order")
  verified=[]
  for m,row in zip(members,rows):
   path=PurePosixPath(m.name)
   need(m.isfile()and not m.issym()and not m.islnk()and not path.is_absolute()and str(path)==m.name and all(q not in("..",".","")for q in path.parts),"regular relative member")
   need(m.size==row["bytes"]and m.mode==row["mode"]==0o600,"complete bytes and original mode")
   raw=t.extractfile(m).read();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole member identity")
   verified.append((path,raw,row))
  out.mkdir()
  for path,raw,row in verified:
   target=out.joinpath(*path.parts);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("xb")as f:f.write(raw)
   target.chmod(row["mode"])
   need(target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==row["mode"],"complete restored bytes and mode")
 print(json.dumps(dict(status="PASS_COMPLETE_SOURCE_UNION_RESTORED",file_count=len(rows),logical_bytes=manifest["logical_bytes"],source_sha256=manifest["source_sha256"],native_execution_performed=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
