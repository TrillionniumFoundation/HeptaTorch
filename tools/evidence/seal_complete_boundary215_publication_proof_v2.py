#!/usr/bin/env python3
"""Preserve all successful final-assembly controls and every Git command stream."""
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import shutil
import stat
import sys
import tarfile
import types

ASSEMBLER="0f30a499d50c258f7e9a1ac0070abdb9bfafe223ae2db1a7fbd27d0a2f90cd7c"
def need(v,m):
    if not v:raise AssertionError(m)
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"whole ordinary immutable publication evidence")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"complete stable publication evidence")
    return raw
def identity(p):
    raw=read(p);return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pin(p):return dict(**identity(p),mode=stat.S_IMODE(Path(p).stat().st_mode))
def save(p,value):
    with Path(p).open("x") as f:
        json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
def population(root):
    out={}
    for directory,dirs,names in os.walk(root,followlinks=False):
        here=Path(directory)
        if here==root:dirs[:]=[d for d in dirs if d!="objects"]
        for d in dirs:need((here/d).is_dir() and not (here/d).is_symlink(),"ordinary complete publication directories")
        for name in names:
            p=here/name;need(p.is_file() and not p.is_symlink(),"ordinary complete publication files");out[str(p.relative_to(root))]=p
    return out
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ("assembly","assembler","authority","output"):ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated complete publication evidence sealing")
    os.umask(0o077);root=a.assembly.resolve(strict=True);producer=a.assembler.resolve(strict=True)
    raw=read(producer);need(hashlib.sha256(raw).hexdigest()==ASSEMBLER,"whole frozen successful assembler")
    M=types.ModuleType("fixed_complete_raw_assembler");M.__file__=str(producer);exec(compile(raw,str(producer),"exec",dont_inherit=True,optimize=0),M.__dict__)
    report=M.load(root/"report.json");need(report["status"]=="PASS_ALL29920_RAW_TREES_CONTROLS_AND_PARENTS_PUBLISHED"
        and report["full29920_raw_publication_complete"] is True and report["completed_cases"]==29920 and report["completed_batches"]==484
        and report["source"]==identity(producer) and report["remote_readback"]==report["commit"]
        and report["shared_worktree_not_modified"] is True and report["independent_raw_heads_preserved"] is True,"actual complete raw assembly qualification")
    summary={k:report[k] for k in ("status","commit","tree","branch","remote_readback","completed_cases","completed_batches","full29920_raw_publication_complete","shared_worktree_not_modified")}
    authority_path=a.authority.resolve(strict=True);authority=M.terminal(authority_path,root,{ASSEMBLER},summary)
    request=authority["request"]["args"];manifest=Path(request[request.index("--manifest")+1]).resolve(strict=True)
    need(identity(manifest)==report["input_manifest"],"exact original whole assembly input")
    out=a.output.absolute();need(out.is_relative_to(Path("/data")) and not out.is_relative_to(root),"independent data publication proof directory")
    need(shutil.disk_usage(out.parent).free>=12*1024**3,"ten GiB reserve plus archive margin");out.mkdir(parents=True,exist_ok=False)
    original=population(root);sources={"assembly/"+name:p for name,p in original.items()}
    sources.update({"inputs/assembly-input.json":manifest,"inputs/assembly-authority.json":authority_path,
        "producer/assemble_complete_boundary215_raw_v2.py":producer,
        "producer/seal_complete_boundary215_publication_proof_v2.py":Path(__file__).resolve()})
    pins={name:pin(path) for name,path in sources.items()}
    manifest_path=out/"files.json";save(manifest_path,dict(schema="heptatorch.boundary215.complete-publication-proof-files.v1",
        files=pins,source_paths={name:str(path) for name,path in sources.items()},
        excluded_directory="assembly/objects",excluded_reason="regenerable Git object database; all original raw blobs are retained in the published trees",
        full_raw_git_command_streams_preserved=True,total_original_bytes=sum(x["bytes"] for x in pins.values())))
    sources["files.json"]=manifest_path;pins["files.json"]=pin(manifest_path)
    partial=out/"complete.tar.xz.partial";archive=out/"complete.tar.xz"
    with lzma.open(partial,"xb",preset=6) as compressed:
        with tarfile.open(fileobj=compressed,mode="w|") as tar:
            for name,path in sorted(sources.items()):
                raw=read(path);need(pin(path)==pins[name],"all original complete publication bytes unchanged")
                m=tarfile.TarInfo(name);m.size=len(raw);m.mode=pins[name]["mode"];m.mtime=0;tar.addfile(m,io.BytesIO(raw))
    os.rename(partial,archive);seen=set()
    with tarfile.open(archive,"r:xz") as tar:
        for m in tar:
            need(m.isfile() and m.name in pins and m.name not in seen,"all and only complete ordinary proof members")
            raw=tar.extractfile(m).read();p=pins[m.name]
            need(len(raw)==m.size==p["bytes"] and hashlib.sha256(raw).hexdigest()==p["sha256"] and m.mode==p["mode"],"every complete publication proof member reopened")
            seen.add(m.name)
    need(seen==set(pins) and set(population(root))==set(original),"whole original publication proof census unchanged")
    for name,path in sources.items():need(pin(path)==pins[name],"all original publication proof input bytes unchanged after sealing")
    raw=read(archive);receipt=dict(schema="heptatorch.boundary215.complete-publication-proof-receipt.v1",
        status="PASS_COMPLETE_RAW_ASSEMBLY_PUBLICATION_PROOF_ARCHIVE",
        published_commit=report["commit"],published_tree=report["tree"],branch=report["branch"],
        actual_assembly_report=identity(root/"report.json"),actual_assembly_authority=identity(authority_path),
        archive=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()),
        manifest=identity(manifest_path),files=len(pins),uncompressed_bytes=sum(x["bytes"] for x in pins.values()),
        every_archive_member_fully_read_back=True,all_original_inputs_unchanged=True,
        complete_git_command_streams_preserved=True,native_spawned_by_archiver=0,remote_publication_of_this_archive_claimed=False)
    save(out/"archive-receipt.json",receipt);print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=="__main__":main()
