"""Restore the complete frozen pair evidence; no native or Torch execution."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def physical(path):
    s=path.lstat()
    if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or path.is_symlink():
        raise ValueError(("not a singly linked regular file",str(path)))
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def identity(path):
    before=physical(path); h=hashlib.sha256()
    with path.open("rb") as f:
        for data in iter(lambda:f.read(1048576),b""):h.update(data)
    if before!=physical(path):raise ValueError(("changed during read",str(path)))
    return dict(bytes=before[4],sha256=h.hexdigest(),mode=stat.S_IMODE(before[2]),physical=before)

def read(path):
    before=physical(path);data=path.read_bytes()
    if before!=physical(path):raise ValueError(("changed during read",str(path)))
    return data,dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),
                     mode=stat.S_IMODE(before[2]),physical=before)

def relative(name):
    p=PurePosixPath(name)
    if not name or p.is_absolute() or ".." in p.parts or "." in p.parts or str(p)!=name:
        raise ValueError(("noncanonical member",name))
    return p

def save(path,data,mode=0o600):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:
        os.fchmod(f.fileno(),mode);f.write(data);f.flush();os.fsync(f.fileno())

class Parts(io.RawIOBase):
    def __init__(self,root,index,seen):
        self.root=root;self.rows=iter(index["parts"]);self.buf=b"";self.offset=0;self.seen=seen
    def readable(self):return True
    def readinto(self,out):
        if self.offset==len(self.buf):
            try:row=next(self.rows)
            except StopIteration:return 0
            path=self.root/relative(row["path"]);data,current=read(path)
            if {k:current[k] for k in ("bytes","sha256")}!=row["file"]:raise ValueError(("part identity",str(path)))
            previous=self.seen.setdefault(str(path),current)
            if previous!=current:raise ValueError(("changed public part",str(path)))
            self.buf=base64.b64decode(data.rstrip(b"\n"),validate=True);self.offset=0
            if dict(bytes=len(self.buf),sha256=hashlib.sha256(self.buf).hexdigest())!=row["decoded"]:
                raise ValueError(("decoded part",str(path)))
        n=min(len(out),len(self.buf)-self.offset)
        out[:n]=self.buf[self.offset:self.offset+n];self.offset+=n;return n

def restore(package,output):
    if not __debug__:raise RuntimeError("assertions must remain enabled")
    if output.exists():raise FileExistsError(output)
    index_raw,index_id=read(package/"archive.json");index=json.loads(index_raw)
    if index["schema"]!="heptatorch.complex-pair.complete-archive.v1":raise ValueError("schema")
    if index["format"]!="tar.xz.base64-parts":raise ValueError("format")
    seen={str(package/"archive.json"):index_id}
    whole=hashlib.sha256();total=0
    for row in index["parts"]:
        path=package/relative(row["path"]);data,current=read(path)
        if {k:current[k] for k in ("bytes","sha256")}!=row["file"]:raise ValueError(("part pin",str(path)))
        seen[str(path)]=current
        decoded=base64.b64decode(data.rstrip(b"\n"),validate=True)
        if dict(bytes=len(decoded),sha256=hashlib.sha256(decoded).hexdigest())!=row["decoded"]:raise ValueError("decoded pin")
        whole.update(decoded);total+=len(decoded)
    if dict(bytes=total,sha256=whole.hexdigest())!=index["compressed"]:raise ValueError("whole compressed identity")
    output.mkdir(parents=True,exist_ok=False)
    restored=[];expected=None;position=0
    with io.BufferedReader(Parts(package,index,seen)) as parts, lzma.LZMAFile(parts,"rb") as raw:
        with tarfile.open(fileobj=raw,mode="r|") as archive:
            for member in archive:
                name=member.name;relative(name)
                if not member.isfile() or member.linkname or member.uid or member.gid or member.mtime!=0:
                    raise ValueError(("unexpected tar member",name))
                stream=archive.extractfile(member)
                if stream is None:raise ValueError(("missing regular stream",name))
                if expected is None:
                    if name!="inventory.json" or member.size!=index["inventory"]["bytes"]:raise ValueError("first inventory")
                    data=stream.read()
                    if dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())!=index["inventory"]:raise ValueError("inventory pin")
                    inventory=json.loads(data);expected=inventory["files"]
                    if inventory["schema"]!="heptatorch.complex-pair.inventory.v1" or len(expected)!=index["files"]:raise ValueError("inventory schema/count")
                    names=[row["archive_path"] for row in expected]
                    if len(set(names))!=len(names) or "inventory.json" in names:raise ValueError("duplicate inventory names")
                    for row in expected:
                        relative(row["archive_path"])
                        if row["mode"] & ~0o777:raise ValueError("special mode")
                    save(output/name,data,0o600)
                    continue
                if position>=len(expected):raise ValueError(("extra member",name))
                row=expected[position];position+=1
                if name!=row["archive_path"] or member.size!=row["bytes"] or member.mode!=row["mode"]:
                    raise ValueError(("member descriptor",name))
                target=output/relative(name);target.parent.mkdir(parents=True,exist_ok=True)
                digest=hashlib.sha256();n=0
                with target.open("xb") as f:
                    os.fchmod(f.fileno(),row["mode"])
                    for data in iter(lambda:stream.read(1048576),b""):
                        n+=len(data);digest.update(data);f.write(data)
                    f.flush();os.fsync(f.fileno())
                if n!=row["bytes"] or digest.hexdigest()!=row["sha256"]:raise ValueError(("member content",name))
                actual=identity(target)
                if {k:actual[k] for k in ("bytes","sha256","mode")}!={k:row[k] for k in ("bytes","sha256","mode")}:
                    raise ValueError(("restored identity",name))
                restored.append(dict(archive_path=name,restored_path=str(target),**actual))
        if any(raw.read()):raise ValueError("nonzero trailing uncompressed archive data")
    if expected is None or position!=len(expected):raise ValueError("missing archive members")
    for path,previous in seen.items():
        if identity(Path(path))!=previous:raise ValueError(("public input changed",path))
    save(output/"restored-identities.json",encode(restored))
    report=dict(schema="heptatorch.complex-pair.restore-result.v1",status="PASS_COMPLETE_RESTORATION",
                files=len(restored),bytes=sum(x["bytes"] for x in restored),compressed=index["compressed"],
                inventory=index["inventory"],public_inputs=len(seen),all_public_inputs_physically_unchanged=True,
                original_physical_identity_inherited=False,native_executed=False,torch_executed=False,
                source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False)
    save(output/"restore-report.json",encode(report));return report

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    result=restore(Path(__file__).resolve().parent,args.output.resolve())
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
