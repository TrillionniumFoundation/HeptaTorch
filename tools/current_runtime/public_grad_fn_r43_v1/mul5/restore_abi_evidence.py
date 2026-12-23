#!/usr/bin/env python3
"""Restore the complete Mul ABI archive into a fresh verified tree."""
import argparse,hashlib,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def need(x,m):
    if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def put(p,b,mode=0o600):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    p.chmod(mode);need(p.read_bytes()==b,"complete restored bytes")
def name(s):
    p=PurePosixPath(s)
    need(str(p)==s and not p.is_absolute()and ".."not in p.parts and "."not in p.parts and s,"safe exact member name")
    return p
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--index",required=True,type=Path);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
    I=a.index.resolve(strict=True);O=a.output.absolute()
    need(O.is_absolute()and not O.exists()and not any(x.is_symlink()for x in(O.parent,*O.parents)),"fresh physical output")
    index=json.loads(I.read_bytes());need(index["schema"]=="heptatorch.mul5.abi16.archive-index.v1","archive schema")
    O.mkdir(parents=True,exist_ok=False);archive=O/"complete.tar.xz";h=hashlib.sha256();total=0
    with archive.open("xb")as out:
        for row in index["parts"]:
            part=I.parent/str(name(row["file"]));st=part.lstat()
            need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"ordinary archive volume")
            b=part.read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"volume identity")
            out.write(b);h.update(b);total+=len(b)
        out.flush();os.fsync(out.fileno())
    need({"bytes":total,"sha256":h.hexdigest()}==index["archive"],"whole archive identity")
    target=O/"restored";target.mkdir()
    with tarfile.open(archive,"r:xz")as tar:
        members=tar.getmembers();names=[m.name for m in members]
        need(len(names)==len(set(names))and names.count("MANIFEST.json")==1,"unique members")
        for m in members:name(m.name);need(m.isfile()and not m.issym()and not m.islnk(),"regular members only")
        raw=tar.extractfile("MANIFEST.json").read();need(pin(raw)==index["manifest"],"archive manifest identity")
        manifest=json.loads(raw);files=manifest["files"]
        need(set(names)==set(files)|{"MANIFEST.json"},"exact archive population")
        count=0;size=0
        for path,row in sorted(files.items()):
            member=tar.getmember(path);b=tar.extractfile(member).read()
            need(pin(b)=={k:row[k]for k in("bytes","sha256")}and member.mode==row["mode"],"member bytes and mode")
            dest=target/str(name(path));put(dest,b,row["mode"])
            need(dest.stat().st_nlink==1 and stat.S_IMODE(dest.stat().st_mode)==row["mode"],"independent file identity and mode")
            count+=1;size+=len(b)
        put(O/"MANIFEST.json",raw)
    need(count==index["files"]and size==index["payload_bytes"],"complete restored population")
    result={"schema":"heptatorch.mul5.abi16.restore.v1","status":"PASS_ALL_ARCHIVED_BYTES_AND_MODES",
            "files":count,"payload_bytes":size,"archive":index["archive"],"manifest":index["manifest"],
            "fresh_physical_identities":True,"historical_physical_identities_not_reused":True,
            "native_execution":False,"restored":str(target)}
    put(O/"RESTORE.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
