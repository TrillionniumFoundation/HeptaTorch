#!/usr/bin/env python3
"""Restore every catalogued original byte and original physical mode; no runtime execution."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,lzma,os,shutil,stat,tarfile
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_nlink==1,"regular single-link input")
 b=p.read_bytes();z=p.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_mode)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns,z.st_mode)and len(b)==a.st_size,"complete stable bytes");return b
def safe(name):
 p=PurePosixPath(name);need(not p.is_absolute()and p.parts and all(x not in("..",".","")for x in p.parts),"safe relative member");return p
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
 here=Path(__file__).resolve().parent;idx=json.loads(raw(here/"archive-index.json"))
 packed=raw(here/idx["catalog"]["path"]);need(len(packed)==idx["catalog"]["compressed_bytes"]and sha(packed)==idx["catalog"]["compressed_sha256"],"whole compressed catalog")
 dec=lzma.LZMADecompressor();catalog=dec.decompress(packed,max_length=idx["catalog"]["bytes"]+1)
 need(dec.eof and not dec.unused_data and len(catalog)==idx["catalog"]["bytes"]and sha(catalog)==idx["catalog"]["sha256"],"complete catalog")
 m=json.loads(catalog);need(len(m["files"])==m["files_count"]and sum(x["bytes"]for x in m["files"].values())==m["raw_bytes"],"catalog census")
 a.output.mkdir(parents=True,exist_ok=False);work=a.output/".restore-cas";work.mkdir()
 whole=work/"complete.cas.tar.xz";hs=hashlib.sha256();total=0
 with whole.open("xb")as stream:
  for row in idx["parts"]:
   b=raw(here/safe(row["path"]));need(len(b)==row["bytes"]and sha(b)==row["sha256"],"whole ordered archive volume")
   need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"],"whole Git blob identity")
   stream.write(b);hs.update(b);total+=len(b)
 need(total==idx["archive_bytes"]and hs.hexdigest()==idx["archive_sha256"],"entire reconstructed archive")
 wanted={x["sha256"]for x in m["files"].values()};seen=set()
 with tarfile.open(whole,"r:xz")as tf:
  for member in tf:
   need(member.isfile()and member.name not in seen and member.mode==0o600,"one regular immutable tar member");seen.add(member.name)
   fp=tf.extractfile(member);need(fp is not None,"whole member stream")
   if member.name=="catalog.json":
    b=fp.read();need(len(b)==member.size and b==catalog,"identical archive/catalog");continue
   need(member.name.startswith("cas/"),"CAS member domain");digest=member.name[4:];need(digest in wanted and len(digest)==64,"declared CAS object")
   dest=work/digest;hs=hashlib.sha256();n=0
   with dest.open("xb")as out:
    while True:
     block=fp.read(1<<20)
     if not block:break
     out.write(block);hs.update(block);n+=len(block)
   need(n==member.size and hs.hexdigest()==digest,"every complete restored CAS object")
 need(seen=={"catalog.json"}|{"cas/"+x for x in wanted}and len(wanted)==m["unique_objects"],"no missing or extra archive member")
 for name,row in sorted(m["files"].items()):
  target=a.output/safe(name);target.parent.mkdir(parents=True,exist_ok=True);src=work/row["sha256"]
  with src.open("rb")as inp,target.open("xb")as out:shutil.copyfileobj(inp,out,1<<20)
  target.chmod(row["mode"]);b=raw(target)
  need(len(b)==row["bytes"]and sha(b)==row["sha256"]and stat.S_IMODE(target.stat().st_mode)==row["mode"],"every original byte and mode restored")
 shutil.rmtree(work)
 got={str(x.relative_to(a.output))for x in a.output.rglob("*")if x.is_file()}
 need(got==set(m["files"]),"complete materialized original census")
 print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_BYTES_MODES_AND_CENSUS_RESTORED",files=m["files_count"],raw_bytes=m["raw_bytes"],unique_objects=m["unique_objects"],native_or_Torch_executed=False),sort_keys=True))
if __name__=="__main__":main()
