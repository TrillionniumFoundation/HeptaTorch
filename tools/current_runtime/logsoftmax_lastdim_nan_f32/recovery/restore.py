#!/usr/bin/env python3
"""Verify every archived byte and mode before restoring this frozen evidence set."""
import argparse, hashlib, io, json, lzma, os, tarfile
from pathlib import Path, PurePosixPath
if not __debug__:
    raise RuntimeError("restoration refuses -O and -OO")
MANIFEST_SHA256="9babe00ef607980306f02ec075c18ae0d908312fd3d3f320381c0859fd2c6d6f"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(condition,message):
    if not condition:raise ValueError(message)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    here=Path(__file__).resolve().parent
    raw=(here/"manifest.json").read_bytes()
    need(sha(raw)==MANIFEST_SHA256,"complete manifest identity")
    manifest=json.loads(raw)
    packed=(here/"complete-evidence.tar.xz").read_bytes()
    need(len(packed)==manifest["archive_bytes"] and sha(packed)==manifest["archive_sha256"],"complete compressed archive identity")
    unpacked=lzma.decompress(packed)
    need(len(unpacked)==manifest["tar_bytes"] and sha(unpacked)==manifest["tar_sha256"],"complete tar identity")
    pins={row["name"]:row for row in manifest["members"]}
    need(len(pins)==len(manifest["members"])==manifest["file_count"],"unique complete manifest")
    with tarfile.open(fileobj=io.BytesIO(unpacked),mode="r:") as archive:
        members=archive.getmembers()
        need(len(members)==len(pins) and len({m.name for m in members})==len(members),"complete member count without duplicates")
        verified=[]
        for member in members:
            parts=PurePosixPath(member.name).parts
            need(parts and not PurePosixPath(member.name).is_absolute() and all(p not in ("",".","..") for p in parts),"relative regular member name")
            need(member.isfile() and not member.issym() and not member.islnk() and member.name in pins,"only declared regular members")
            pin=pins[member.name]
            need(member.mode==pin["mode"] and member.size==pin["bytes"],"exact member size and mode: "+member.name)
            need(member.uid==0 and member.gid==0 and member.mtime==0,"deterministic archive metadata")
            stream=archive.extractfile(member)
            need(stream is not None,"readable complete member")
            content=stream.read()
            need(len(content)==pin["bytes"] and sha(content)==pin["sha256"],"complete member bytes: "+member.name)
            verified.append((member.name,content,member.mode))
    destination=a.output.absolute()
    need(not destination.exists(),"restore destination must not exist")
    destination.mkdir(parents=True,exist_ok=False)
    for name,content,mode in verified:
        path=destination/Path(*PurePosixPath(name).parts)
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as output:output.write(content)
        path.chmod(mode)
        need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1 and path.stat().st_mode&0o7777==mode and sha(path.read_bytes())==pins[name]["sha256"],"restored member identity and mode: "+name)
    print(json.dumps(dict(status="PASS_ALL_ARCHIVE_MEMBERS_RESTORED",files=len(verified),archive_sha256=manifest["archive_sha256"],manifest_sha256=sha(raw),destination=str(destination)),sort_keys=True),flush=True)
if __name__=="__main__":main()
