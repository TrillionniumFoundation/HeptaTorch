#!/usr/bin/env python3
"""Restore every complete archived original into one new directory."""
import argparse,hashlib,json,lzma,stat,tarfile
from pathlib import Path
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(path):
    h=hashlib.sha256();n=0
    with path.open("rb")as f:
        while b:=f.read(1<<20):h.update(b);n+=len(b)
    return n,h.hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--index-xz",type=Path,required=True);p.add_argument("--index-bytes",type=int,required=True)
    p.add_argument("--index-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    with lzma.open(a.index_xz,"rb")as f:raw=f.read()
    need(len(raw)==a.index_bytes and hashlib.sha256(raw).hexdigest()==a.index_sha256,"whole explicit index pin")
    index=json.loads(raw);need(sha(a.archive)==(index["archive"]["bytes"],index["archive"]["sha256"]),"whole archive pin")
    need(not a.output.exists(),"fresh restoration root");a.output.mkdir(parents=True)
    seen=set()
    with tarfile.open(a.archive,"r|xz")as tar:
        for row in index["files"]:
            member=tar.next();rel=Path(row["path"])
            need(not rel.is_absolute()and".."not in rel.parts and row["path"]not in seen,"safe unique indexed path")
            need(member is not None and member.isfile()and member.name==row["path"]and member.size==row["bytes"]and member.mode==row["mode"],"whole tar order and mode")
            target=a.output/rel;target.parent.mkdir(parents=True,exist_ok=True)
            h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(member.size).encode()+b"\0");n=0
            with tar.extractfile(member)as source,target.open("xb")as out:
                while b:=source.read(1<<20):out.write(b);h.update(b);g.update(b);n+=len(b)
            target.chmod(row["mode"])
            need(n==row["bytes"]and h.hexdigest()==row["sha256"]and g.hexdigest()==row["git_blob"]
                 and stat.S_IMODE(target.stat().st_mode)==row["mode"],"full restored bytes SHA256 Git blob and mode")
            seen.add(row["path"])
        need(tar.next()is None and len(seen)==index["member_count"],"complete indexed member population")
    need({x.relative_to(a.output).as_posix()for x in a.output.rglob("*")if x.is_file()}==seen,"no extra or missing restored file")
    print(json.dumps(dict(status="PASS_FULL_INDEXED_RESTORATION",files=len(seen),bytes=index["member_bytes"])),flush=True)
if __name__=="__main__":main()
