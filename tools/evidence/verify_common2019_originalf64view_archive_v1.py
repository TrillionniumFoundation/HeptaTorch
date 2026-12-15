#!/usr/bin/env python3
"""Verify every original resource7 archive member and its complete physical source census."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile

def need(ok, message):
    if not ok:
        raise ValueError(message)

def file_digest(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode),"ordinary full evidence input")
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):
            digest.update(block)
    after=path.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(key(before)==key(after),"stable complete evidence input")
    return dict(bytes=before.st_size,sha256=digest.hexdigest())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-directory",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    directory=args.archive_directory.resolve(strict=True)
    manifest_path=directory/"manifest.json"
    manifest_identity=file_digest(manifest_path)
    manifest=json.loads(manifest_path.read_bytes())
    need(manifest["schema"]=="heptatorch-evidence-archive-v1"
         and manifest["qualification"]=="transport-only" and manifest["missing_inputs"]==[],
         "complete original archive with no missing selections")
    archive=directory/manifest["archive"]["path"]
    need(archive.name=="native-evidence.tar","fixed tar name")
    archive_identity=file_digest(archive)
    need(archive_identity==dict(bytes=manifest["archive"]["size"],sha256=manifest["archive"]["sha256"]),
         "entire archive byte identity")
    rows=manifest["members"]
    expected={row["path"]:row for row in rows}
    need(len(rows)==len(expected),"unique complete archive population")
    roots={name:Path(path).resolve(strict=True) for name,path in manifest["source_roots"].items()}
    actual=set()
    def census(path,name):
        info=path.lstat()
        actual.add(name)
        if stat.S_ISDIR(info.st_mode):
            for child in sorted(path.iterdir(),key=lambda p:os.fsencode(p.name)):
                census(child,name+"/"+child.name)
        else:
            need(stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode),"no special evidence entry")
    for selection in manifest["requested_inputs"]:
        relative=PurePosixPath(selection)
        need(not relative.is_absolute() and ".." not in relative.parts and str(relative)==selection,
             "canonical selected evidence name")
        census(roots[relative.parts[0]].joinpath(*relative.parts[1:]),selection)
    need(actual==set(expected),"all and only every physical selected file and directory")
    kinds={"file":0,"directory":0,"symlink":0}
    payload_bytes=0
    with tarfile.open(archive,"r:") as tar:
        members=tar.getmembers()
        need(len(members)==len(expected) and {m.name for m in members}==set(expected),
             "complete unique tar member census")
        for member in members:
            row=expected[member.name]
            parts=PurePosixPath(member.name).parts
            source=roots[parts[0]].joinpath(*parts[1:])
            info=source.lstat()
            need(member.mode==int(row["mode"],8)==stat.S_IMODE(info.st_mode)
                 and member.uid==row["uid"]==info.st_uid and member.gid==row["gid"]==info.st_gid,
                 "every original permission and ownership record")
            need(info.st_mtime_ns==row["mtime_ns"],"every physical member timestamp unchanged")
            kind=row["kind"];kinds[kind]+=1
            if kind=="directory":
                need(member.isdir() and stat.S_ISDIR(info.st_mode),"actual directory type")
            elif kind=="symlink":
                need(member.issym() and stat.S_ISLNK(info.st_mode)
                     and member.linkname==row["target"]==os.readlink(source),
                     "unfollowed symbolic link preserved")
                need(hashlib.sha256(os.fsencode(row["target"])).hexdigest()==row["target_sha256"],
                     "whole symbolic target identity")
            else:
                need(stat.S_ISREG(info.st_mode),"physical ordinary file")
                if "hardlink_to" in row:
                    need(member.islnk() and member.linkname==row["hardlink_to"]
                         and member.linkname in expected,"recorded internal hardlink")
                else:
                    need(member.isfile() and member.size==row["size"],"whole ordinary tar member")
                digest=hashlib.sha256();size=0
                stream=tar.extractfile(member)
                need(stream is not None,"complete archive member stream")
                with stream:
                    for block in iter(lambda:stream.read(1024*1024),b""):
                        size+=len(block);digest.update(block)
                expected_identity=dict(bytes=row["size"],sha256=row["sha256"])
                need(dict(bytes=size,sha256=digest.hexdigest())==expected_identity
                     and file_digest(source)==expected_identity,"all tar bytes equal all physical source bytes")
                payload_bytes+=size
    need(file_digest(archive)==archive_identity and file_digest(manifest_path)==manifest_identity,
         "archive and complete manifest unchanged after every physical reread")
    result=dict(schema="heptatorch.originalresource7.complete-archive-readback.v1",
        status="PASS_COMPLETE_ARCHIVE_AND_PHYSICAL_INPUT_READBACK",qualification="transport-only",
        archive=archive_identity,manifest=manifest_identity,members=len(rows),
        kinds=kinds,payload_bytes=payload_bytes,all_physical_member_bytes_reread=True,
        complete_source_census_equal=True,all_tar_member_bytes_verified=True,
        native_executed=False,numeric_PASS_transferred=False,full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(result,sort_keys=True))

if __name__=="__main__":
    main()
