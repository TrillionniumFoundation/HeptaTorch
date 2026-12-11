#!/usr/bin/env python3
"""Restore the complete frozen LogSoftmax SLEEF source and recorded artifacts without executing them."""
import argparse, hashlib, io, json, lzma, os, stat, sys, tarfile
from pathlib import Path, PurePosixPath
MANIFEST_SHA256 = "7c53e389181462801791cd5679772d0977a8c06ee81dc67b9ec4dcbf47ea7f62"
PARENT = "5e83785215e51c75a44b20941acd4c4903513cca2bcbeaa2d61e5622df067ea2"
CANDIDATE = "50b085028e6877705089bb4a8fcb8f76bd174fb7d4efbf1689cd5cde1bffb50b"

def need(ok, why):
    if not ok:
        raise ValueError(why)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"single regular bundle input")
    raw=path.read_bytes();after=path.lstat()
    identity=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(identity(before)==identity(after) and len(raw)==before.st_size,"complete unchanged bundle input")
    return raw

def canonical(name):
    p=PurePosixPath(name)
    need(type(name) is str and name and not p.is_absolute() and str(p)==name and
         all(c not in ("",".","..") for c in p.parts) and "\\" not in name and "\x00" not in name and
         p.parts[0] in ("layer","workspace") and len(p.parts)>1,"canonical archive path")
    return p.parts

def main():
    if sys.flags.optimize:
        raise SystemExit("Refusing optimized Python (-O/-OO); this artifact preserves assertion-enabled historical contracts.")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--archive",type=Path,default=Path(__file__).with_name("complete-evidence.tar.xz"))
    parser.add_argument("--manifest",type=Path,default=Path(__file__).with_name("manifest.json"))
    args=parser.parse_args()
    out=args.output.absolute()
    need(not out.exists() and not out.is_symlink(),"restore output must not exist")
    need(out.parent.is_dir(),"restore parent must exist")
    need(all(not p.is_symlink() for p in (out.parent,*out.parents)),"no output ancestor symlinks")
    manifest_raw=read(args.manifest)
    need(sha(manifest_raw)==MANIFEST_SHA256,"complete pinned manifest identity")
    manifest=json.loads(manifest_raw)
    need(manifest["schema"]=="heptatorch.logsoftmax-sleef-complete-evidence.v1" and
         manifest["parent_source_sha256"]==PARENT and manifest["source_sha256"]==CANDIDATE and
         manifest["file_count"]==141 and manifest["content_bytes"]==80015431,
         "exact frozen artifact domain")
    files=manifest["files"]
    need(len(files)==141 and len({r["path"] for r in files})==141 and
         sum(r["bytes"] for r in files)==manifest["content_bytes"],"complete unique manifest population")
    for row in files:
        canonical(row["path"])
        need(type(row["bytes"]) is int and row["bytes"]>=0 and type(row["mode"]) is int and
             row["mode"] in (0o500,0o600,0o660,0o700) and len(row["sha256"])==64,"frozen file metadata")
    compressed=read(args.archive)
    need(len(compressed)==manifest["archive"]["bytes"] and sha(compressed)==manifest["archive"]["sha256"],
         "complete compressed archive identity")
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    tar_bytes=decoder.decompress(compressed,max_length=manifest["tar"]["bytes"]+1)
    need(decoder.eof and not decoder.unused_data and len(tar_bytes)==manifest["tar"]["bytes"] and
         sha(tar_bytes)==manifest["tar"]["sha256"],"one complete exact expanded tar")
    verified=[]
    with tarfile.open(fileobj=io.BytesIO(tar_bytes),mode="r:") as archive:
        members=archive.getmembers()
        need([m.name for m in members]==[r["path"] for r in files],"exact ordered member population")
        for member,row in zip(members,files):
            canonical(member.name)
            need(member.type==tarfile.REGTYPE and not member.linkname and not member.pax_headers and
                 member.mode==row["mode"] and member.size==row["bytes"] and
                 member.uid==member.gid==0 and member.uname==member.gname=="" and member.mtime==0,
                 "regular canonical member with exact mode and metadata")
            stream=archive.extractfile(member)
            need(stream is not None,"complete member stream")
            raw=stream.read()
            need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"every complete member identity")
            verified.append((row,raw))
    by_name={row["path"]:raw for row,raw in verified}
    need(sha(by_name["workspace/parent.hepta"])==PARENT and
         by_name["workspace/explicit-parent-input.hepta"]==by_name["workspace/parent.hepta"] and
         sha(by_name["workspace/candidate.hepta"])==CANDIDATE,"full parent and candidate preserved")
    out.mkdir(mode=0o700,exist_ok=False)
    for row,raw in verified:
        target=out.joinpath(*canonical(row["path"]))
        target.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,"wb") as handle:
            handle.write(raw)
        target.chmod(row["mode"])
        need(read(target)==raw and stat.S_IMODE(target.lstat().st_mode)==row["mode"],"physical restored byte and mode readback")
    need(sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())==sorted(by_name),
         "no missing or additional restored files")
    print(json.dumps(dict(status="RESTORED_COMPLETE_RECORDED_EVIDENCE_ONLY",files=141,content_bytes=80015431,
          archive_sha256=sha(compressed),manifest_sha256=sha(manifest_raw),
          parent_source_sha256=PARENT,source_sha256=CANDIDATE,
          native_or_torch_execution_performed=False,full_pytorch_rewrite_complete=False),sort_keys=True),flush=True)

if __name__=="__main__":
    main()
