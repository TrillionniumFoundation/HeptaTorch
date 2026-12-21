#!/usr/bin/env python3
"""Verify or restore every frozen original in the complex-scalar evidence packet."""
import argparse,gzip,hashlib,io,json,lzma,os,stat,tarfile,time
from pathlib import Path,PurePosixPath
def require(v,m):
    if not v:raise ValueError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def physical(s):
    return {"dev":str(s.st_dev),"ino":str(s.st_ino),"mode":s.st_mode,"nlink":s.st_nlink,
            "bytes":s.st_size,"mtime_ns":str(s.st_mtime_ns),"ctime_ns":str(s.st_ctime_ns),
            "uid":s.st_uid,"gid":s.st_gid}
def safe_path(root,name):
    p=PurePosixPath(name)
    require(not p.is_absolute()and str(p)==name and ".."not in p.parts and "\\"not in name,"invalid path")
    result=root
    for part in p.parts:
        result=result/part;require(not result.is_symlink(),"symlinked path: "+str(result))
    return result
def json_bytes(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    choice=ap.add_mutually_exclusive_group(required=True)
    choice.add_argument("--verify-only",action="store_true");choice.add_argument("--output",type=Path)
    ap.add_argument("--compare-originals",action="store_true")
    ap.add_argument("--report",type=Path);args=ap.parse_args()
    require(not args.compare_originals or args.verify_only,"original comparison requires --verify-only")
    started=time.monotonic();root=Path(__file__).resolve().parent;observed={}
    def read_public(path):
        fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
        with os.fdopen(fd,"rb")as f:
            before=physical(os.fstat(f.fileno()))
            require(stat.S_ISREG(before["mode"])and before["nlink"]==1,"regular public file required")
            raw=f.read();after=physical(os.fstat(f.fileno()))
        require(before==after==physical(path.lstat()),"public file changed: "+str(path))
        require(path not in observed or observed[path]==before,"public file rebound")
        observed[path]=before;return raw
    meta=json.loads(read_public(root/"archive.json"))
    require(meta["schema"]=="heptatorch.complex.complete-archive.v1","archive schema")
    mr=meta["originals_manifest"];compressed=read_public(safe_path(root,mr["path"]))
    require(len(compressed)==mr["bytes"]and sha(compressed)==mr["sha256"],"manifest compressed identity")
    manifest_raw=gzip.decompress(compressed)
    require(len(manifest_raw)==mr["decoded_bytes"]and sha(manifest_raw)==mr["decoded_sha256"],"manifest identity")
    manifest=json.loads(manifest_raw);rows=manifest["files"]
    require(manifest["schema"]=="heptatorch.complex.complete-originals.v1","originals schema")
    require(len(rows)==manifest["files_count"]==meta["originals"],"original count")
    require(sum(r["bytes"]for r in rows)==manifest["bytes"]==meta["original_bytes"],"original byte count")
    names=[r["member"]for r in rows]
    require(names==sorted(names)and len(set(names))==len(names),"original order or duplicates")
    for r in rows:
        p=PurePosixPath(r["member"])
        require(len(p.parts)>=3 and p.parts[0]=="originals"and p.parts[1]==r["root_label"],"member mapping")
        safe_path(Path("."),r["member"])
        require(r["physical"]==r["physical_after"]and r["bytes"]==r["physical"]["bytes"],"capture identity")
        require(r["mode"]==stat.S_IMODE(r["physical"]["mode"])and not(r["mode"]&0o7000),"original mode")
    ar=meta["archive"];paths=[];total=0;whole=hashlib.sha256()
    for item in ar["parts"]:
        p=safe_path(root,item["path"]);raw=read_public(p)
        require(len(raw)==item["bytes"]and sha(raw)==item["sha256"],"archive part identity: "+item["path"])
        paths.append(p);total+=len(raw);whole.update(raw)
    require(total==ar["bytes"]and whole.hexdigest()==ar["sha256"],"complete archive identity")
    require(len(set(paths))==len(paths),"duplicate archive part")
    class PartStream(io.RawIOBase):
        def __init__(self):
            self.index=0;self.file=None;self.position=0
        def readable(self):return True
        def seekable(self):return False
        def tell(self):return self.position
        def read(self,size=-1):
            if size==0:return b""
            chunks=[];remaining=size
            while size<0 or remaining>0:
                if self.file is None:
                    if self.index==len(paths):break
                    self.path=paths[self.index]
                    fd=os.open(self.path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
                    self.file=os.fdopen(fd,"rb")
                    require(physical(os.fstat(fd))==observed[self.path],"archive part rebound")
                raw=self.file.read(-1 if size<0 else remaining)
                if raw:
                    chunks.append(raw);self.position+=len(raw)
                    if size>=0:remaining-=len(raw)
                if not raw:
                    require(physical(os.fstat(self.file.fileno()))==observed[self.path],"part changed during decode")
                    self.file.close();self.file=None;self.index+=1
            return b"".join(chunks)
        def close(self):
            if self.file is not None:
                require(physical(os.fstat(self.file.fileno()))==observed[self.path],"part changed at close")
                self.file.close();self.file=None
            super().close()
    if args.output is not None:args.output.mkdir(parents=True,exist_ok=False)
    stream=PartStream();count=0;captured_bytes=0;compared=0;restored=0
    with lzma.LZMAFile(stream,"rb")as decoded:
        with tarfile.open(fileobj=decoded,mode="r|")as tf:
            for member in tf:
                require(count<len(rows),"extra tar member");row=rows[count]
                require(member.isfile()and member.name==row["member"]and member.size==row["bytes"]
                        and member.mode==row["mode"],"tar member mismatch: "+member.name)
                source=tf.extractfile(member);require(source is not None,"missing member payload")
                target=None;target_file=None;original_file=None
                if args.output is not None:
                    target=safe_path(args.output,member.name);target.parent.mkdir(parents=True,exist_ok=True)
                    target_file=target.open("xb")
                if args.compare_originals:
                    original_path=Path(row["absolute_path"])
                    fd=os.open(original_path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
                    original_file=os.fdopen(fd,"rb")
                    require(physical(os.fstat(fd))==row["physical"],"original physical identity changed: "+str(original_path))
                digest=hashlib.sha256();size=0
                try:
                    while True:
                        chunk=source.read(65536)
                        if not chunk:break
                        digest.update(chunk);size+=len(chunk)
                        if target_file is not None:target_file.write(chunk)
                        if original_file is not None:
                            require(original_file.read(len(chunk))==chunk,"original bytes mismatch: "+member.name)
                    require(size==row["bytes"]and digest.hexdigest()==row["sha256"],"member bytes mismatch: "+member.name)
                    if original_file is not None:
                        require(original_file.read(1)==b"","original has extra bytes")
                        require(physical(os.fstat(original_file.fileno()))==row["physical"]
                                ==physical(original_path.lstat()),"original changed during comparison")
                        compared+=1
                    if target_file is not None:
                        target_file.flush();os.fsync(target_file.fileno());os.fchmod(target_file.fileno(),row["mode"])
                finally:
                    if original_file is not None:original_file.close()
                    if target_file is not None:target_file.close()
                    source.close()
                if target is not None:
                    with target.open("rb")as f:restored_hash=hashlib.file_digest(f,"sha256").hexdigest()
                    require(target.stat().st_size==row["bytes"]and restored_hash==row["sha256"]
                            and stat.S_IMODE(target.stat().st_mode)==row["mode"],"restored bytes/mode mismatch")
                    restored+=1
                count+=1;captured_bytes+=size
        while True:
            tail=decoded.read(65536)
            if not tail:break
            require(not tail.strip(b"\0"),"nonzero data after the complete tar member set")
    require(stream.read(1)==b""and stream.position==ar["bytes"],"compressed archive not fully consumed")
    stream.close()
    require(count==len(rows)and captured_bytes==manifest["bytes"],"incomplete archive recovery")
    if args.output is not None:
        for d in sorted(manifest["directories"],key=lambda r:len(PurePosixPath(r["relative"]).parts),reverse=True):
            name="originals/"+d["root_label"]
            if d["relative"]!=".":name+="/"+d["relative"]
            p=safe_path(args.output,name);p.mkdir(parents=True,exist_ok=True);p.chmod(d["mode"])
    require(all(physical(p.lstat())==v for p,v in observed.items()),"public input changed")
    report={"status":"PASS_COMPLETE_ARCHIVE_RECOVERY","elapsed_seconds":time.monotonic()-started,
            "originals":count,"original_bytes":captured_bytes,"archive_bytes":ar["bytes"],
            "archive_sha256":ar["sha256"],"restored_files":restored,"whole_originals_compared":compared,
            "original_physical_identity_compared":bool(args.compare_originals),
            "restored_physical_identity_is_new":args.output is not None,"public_inputs":len(observed),
            "all_public_inputs_physically_unchanged":True,"native_executed":False,"compiler_executed":False,
            "Torch_executed":False,"default_promoted":False,"source33_qualified":False,
            "original35_qualified":False,"global_ownership_qualified":False,"full_rewrite_complete":False}
    if args.report is not None:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        with args.report.open("xb")as f:f.write(json_bytes(report));f.flush();os.fsync(f.fileno())
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__":raise SystemExit(main())
