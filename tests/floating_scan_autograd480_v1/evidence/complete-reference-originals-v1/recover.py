#!/usr/bin/env python3
"""Recover the ten original fixed scan480 reference files without executing Torch."""
import argparse,base64,hashlib,io,json,os,stat,tarfile,zlib
from pathlib import Path
def need(condition,message):
    if not condition: raise ValueError(message)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    need(not path.is_symlink() and path.is_file(),"regular input "+str(path))
    a=path.stat();raw=path.read_bytes();b=path.stat()
    need((a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_nlink,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"input identity "+str(path))
    need(a.st_nlink==1,"single input link "+str(path))
    return raw
def main():
    p=argparse.ArgumentParser();p.add_argument("--package",type=Path,default=Path(__file__).resolve().parent);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root=a.package.resolve()
    index_raw=read(root/"transport-index.json")
    need(pin(index_raw)=={'bytes':17044,'sha256':"2733aaf32fe65c24c6589b4fdf17aa1c9797d63a2c1fcde0e62d514066c1fb13"},"complete transport index")
    index=json.loads(index_raw);pieces=[]
    need(len(index["chunks"])==44,"all 44 transport parts")
    for i,row in enumerate(index["chunks"]):
        need(row["path"]=="chunks/%04d.base64"%i and row["offset"]==sum(map(len,pieces)),"contiguous ordered chunks")
        text=read(root/row["path"])
        need(pin(text)=={k:row[k] for k in ("bytes","sha256")},"complete chunk text")
        need(hashlib.sha1(b"blob "+str(len(text)).encode()+b"\0"+text).hexdigest()==row["git_blob"],"chunk Git object")
        part=base64.b64decode(text,validate=True)
        need(pin(part)==row["decoded"],"decoded chunk");pieces.append(part)
    compressed=b"".join(pieces);del pieces
    need(pin(compressed)==dict(bytes=2124323,sha256="537e3a6f314baebcd18ac437ba8aed55d4cbb9bb2bab0c0b661f56de884faea6")==index["archive"],"whole compressed archive")
    d=zlib.decompressobj(31);raw=d.decompress(compressed,23490561)
    need(d.eof and not d.unused_data and not d.unconsumed_tail,"one whole gzip stream/CRC/EOF")
    need(pin(raw)==dict(bytes=23490560,sha256="85367ec01e87f24c76d0ab5e702029b7037f61c2f4b171e2c5f7eb28426781a6"),"whole tar identity")
    manifest_raw=read(root/"manifest.json")
    need(pin(manifest_raw)==dict(bytes=5775,sha256="bd9e9f7580bafed6cd287bba719f9c8c394f508fe224f2046384db01b1cd9f5b"),"whole original manifest")
    m=json.loads(manifest_raw);blobs={}
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as t:
        members=t.getmembers();names=[x.name for x in members]
        need(len(names)==len(set(names)) and set(names)=={"manifest.json"}|{"blobs/"+x for x in m["blobs"]},"complete unique tar census")
        for member in members:
            need(member.isfile() and not member.issym() and not member.islnk(),"regular tar member")
            b=t.extractfile(member).read()
            if member.name=="manifest.json":need(b==manifest_raw,"embedded whole manifest")
            else:
                sha=member.name[6:];need(pin(b)==m["blobs"][sha],"complete original blob");blobs[sha]=b
    need(len(m["files"])==10 and len(blobs)==9 and sum(x["bytes"] for x in m["files"])==36654153,"ten original files and nine unique blobs")
    paths=[]
    for row in m["files"]:
        q=Path(row["path"])
        need(not q.is_absolute() and ".." not in q.parts and str(q)==row["path"],"safe original relative path")
        need(pin(blobs[row["sha256"]])=={k:row[k] for k in ("bytes","sha256")},"original bytes")
        need(type(row["mode"]) is int and 0<=row["mode"]<=0o777,"original POSIX mode")
        paths.append(row["path"])
    need(len(set(paths))==10,"unique original paths")
    a.output.mkdir(parents=True,exist_ok=False)
    for row in m["files"]:
        p=a.output/"originals"/row["path"];p.parent.mkdir(parents=True,exist_ok=True)
        with p.open("xb") as f:f.write(blobs[row["sha256"]])
        p.chmod(row["mode"])
        need(pin(read(p))=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(p.stat().st_mode)==row["mode"],"full restored original readback")
    before=blobs[next(x["sha256"] for x in m["files"] if x["path"]=="complete-private-before.json")]
    after=blobs[next(x["sha256"] for x in m["files"] if x["path"]=="complete-private-after.json")]
    need(before==after,"complete before/after custody byte equality")
    report=dict(schema="heptatorch.fixed-scan480.independent-recovery.v1",status="PASS",archive=pin(compressed),tar=pin(raw),files=m["files"],original_bytes=m["original_bytes"],unique_blobs=len(blobs),full_custody_equal=True,original_job=m["original_job"],original_request_digest=m["original_request_digest"],mathematics=m["mathematics"],cases=480,snapshots=5976,successful_backward=928,Saved_errors=16,Torch_executed=False,native_executed=False,old_reference_reexecuted=False,original35_qualified=False,original_Owner_tables_qualified=False)
    text=json.dumps(report,sort_keys=True,indent=2)+"\n"
    (a.output/"recovery-report.json").write_text(text)
    print(json.dumps(dict(status=report["status"],files=10,unique_blobs=9,output=str(a.output),report=pin(text.encode())),sort_keys=True))
if __name__=="__main__":main()
