#!/usr/bin/env python3
"""Verify every byte and member of the complete1009 source/two-cold archive without execution."""
import argparse
from decimal import Decimal
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile

ARCHIVE_BYTES=4062664
ARCHIVE_SHA="7a735d1161f9b603f5d7d0024c638e9579139314b951315cc778b06816b6c24c"
TAR_BYTES=97372160
TAR_SHA="a5a93e2b871272002ce5c87a4c317ba3f03b282ae89c51950b586d551b752162"
MANIFEST_XZ_BYTES=26520
MANIFEST_XZ_SHA="b8cea78f75f646daa253f2ca65de21f48d76ac3c77ed9fd7dcbb06e3621095da"
MANIFEST_BYTES=233391
MANIFEST_SHA="12bc4b3c9c5566bb78bb1f0850e5d6c2bcef5828d298138f7940217669fbd2cf"
SOURCE="5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
IMAGE="5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added"


def need(value,message):
    if not value:raise ValueError(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def identity(info):
    return (info.st_dev,info.st_ino,info.st_mode,info.st_nlink,info.st_uid,info.st_gid,
            info.st_size,info.st_mtime_ns,info.st_ctime_ns)


def read(path,size,digest):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),"regular exact artifact")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as stream:
        need(identity(os.fstat(stream.fileno()))==identity(before),"same opened artifact identity")
        raw=stream.read()
        need(identity(os.fstat(stream.fileno()))==identity(before),"artifact unchanged while reading")
    need(identity(path.lstat())==identity(before) and len(raw)==size and sha(raw)==digest,
         "complete unchanged artifact bytes and SHA256")
    return raw


def decode(raw,size,digest):
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256*1024*1024)
    decoded=decoder.decompress(raw,max_length=size+1)
    need(len(decoded)==size and sha(decoded)==digest and decoder.eof
         and not decoder.unused_data and decoder.check==lzma.CHECK_SHA256,
         "one complete CHECK_SHA256 XZ stream and exact decoded bytes")
    return decoded


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--expected-reader-sha256",required=True)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    need(sha(Path(__file__).read_bytes())==a.expected_reader_sha256,"entire frozen physical archive reader")
    archive=read(a.archive,ARCHIVE_BYTES,ARCHIVE_SHA)
    encoded_manifest=read(a.manifest,MANIFEST_XZ_BYTES,MANIFEST_XZ_SHA)
    raw=decode(archive,TAR_BYTES,TAR_SHA)
    manifest_raw=decode(encoded_manifest,MANIFEST_BYTES,MANIFEST_SHA)
    manifest=json.loads(manifest_raw)
    need(manifest["schema"]=="heptatorch-evidence-archive-v1"
         and manifest["qualification"]=="transport-only"
         and manifest["missing_inputs"]==[]
         and manifest["archive"]==dict(path="native-evidence.tar",size=TAR_BYTES,sha256=TAR_SHA),
         "exact original complete evidence manifest")
    rows=manifest["members"]
    need(len(rows)==675 and len({row["path"] for row in rows})==675,"all unique declared members")
    hashes={}
    file_count=0
    directory_count=0
    decoded_file_bytes=0
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as container:
        actual=container.getmembers()
        need(len(actual)==len(rows),"complete archive census")
        for member,row in zip(actual,rows):
            relative=PurePosixPath(member.name)
            need(member.name==row["path"] and not relative.is_absolute()
                 and all(part not in ("",".","..") for part in relative.parts)
                 and member.mode==int(row["mode"],8) and member.uid==row["uid"] and member.gid==row["gid"]
                 and int(Decimal(member.pax_headers["mtime"])*Decimal(1000000000))==row["mtime_ns"],
                 "exact ordered member path, mode, ownership and nanosecond mtime")
            if row["kind"]=="directory":
                need(member.isdir() and member.size==0,"exact directory member")
                directory_count+=1
                continue
            need(row["kind"]=="file" and (member.isfile() or member.islnk()),
                 "only declared complete regular-file bytes")
            if member.islnk():
                need(member.linkname==row["hardlink_to"] and member.linkname in hashes,
                     "exact earlier captured hardlink target")
            else:
                need("hardlink_to" not in row and member.size==row["size"],"exact complete regular file size")
            reader=container.extractfile(member)
            need(reader is not None,"every declared file is fully readable")
            digest=hashlib.sha256()
            total=0
            with reader:
                for chunk in iter(lambda:reader.read(1024*1024),b""):
                    digest.update(chunk);total+=len(chunk)
            need(total==row["size"] and digest.hexdigest()==row["sha256"],
                 "all complete member bytes agree with original manifest")
            hashes[member.name]=digest.hexdigest()
            file_count+=1;decoded_file_bytes+=total
    need(file_count==659 and directory_count==16,"all659 files and16 directories")
    prefix="task/canonical1009-two-cold-v1/"
    need(hashes[prefix+"candidate/aggregate.hepta"]==SOURCE
         and all(hashes[prefix+label+"/runtime.hepta"]==SOURCE
                 and hashes[prefix+label+"/heptatorch"]==IMAGE for label in ("native-1","native-2")),
         "exact canonical1009 source and both original ELF images")
    need(read(a.archive,ARCHIVE_BYTES,ARCHIVE_SHA)==archive
         and read(a.manifest,MANIFEST_XZ_BYTES,MANIFEST_XZ_SHA)==encoded_manifest,
         "both complete compressed inputs reread unchanged")
    report=dict(schema="heptatorch.complete1009.archive-physical-readback.v1",
        status="PASS_COMPLETE_SOURCE_AND_TWO_COLD_ARCHIVE_BYTES_ONLY",
        archive_bytes=ARCHIVE_BYTES,archive_sha256=ARCHIVE_SHA,
        complete_tar_bytes=TAR_BYTES,complete_tar_sha256=TAR_SHA,manifest_sha256=MANIFEST_SHA,
        members=675,files=file_count,directories=directory_count,complete_file_bytes=decoded_file_bytes,
        every_member_byte_and_metadata_checked=True,single_xz_streams_checked=True,
        both_full_ELFs_checked=True,source_sha256=SOURCE,native_sha256=IMAGE,
        original_requested_inputs=manifest["requested_inputs"],
        original_source_roots=manifest["source_roots"],
        reader_sha256=a.expected_reader_sha256,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    if a.output is not None:
        with a.output.open("x") as stream:json.dump(report,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__=="__main__":main()
