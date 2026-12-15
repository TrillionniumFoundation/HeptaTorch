#!/usr/bin/env python3
"""Read every archived evidence member without extracting it."""
import argparse
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import stat
import tarfile

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def identity(path):
    s=path.stat()
    return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    a=p.parse_args()
    assert __debug__
    root=a.directory.resolve()
    paths=[root/"manifest.json",root/"native-evidence.tar",root/"SHA256SUMS"]
    before={str(x):identity(x) for x in paths}
    manifest=json.loads(paths[0].read_bytes())
    assert manifest["schema"]=="heptatorch-evidence-archive-v1"
    archive=manifest["archive"]
    assert archive["path"]==paths[1].name and archive["size"]==paths[1].stat().st_size
    assert archive["sha256"]==digest(paths[1])
    checksums=paths[2].read_text().splitlines()
    assert checksums==[archive["sha256"]+"  "+paths[1].name,digest(paths[0])+"  "+paths[0].name]
    expected=manifest["members"]
    assert len({x["path"] for x in expected})==len(expected)
    files=bytes_read=0
    with tarfile.open(paths[1],"r:") as tar:
        actual=tar.getmembers()
        assert len(actual)==len(expected)
        for member,row in zip(actual,expected):
            assert member.name==row["path"]
            assert format(stat.S_IMODE(member.mode),"04o")==row["mode"]
            assert member.uid==row["uid"] and member.gid==row["gid"]
            assert int(Decimal(member.pax_headers["mtime"])*Decimal(10**9))==row["mtime_ns"]
            if row["kind"]=="directory":
                assert member.isdir()
            elif row["kind"]=="symlink":
                assert member.issym() and member.linkname==row["target"]
                assert hashlib.sha256(os.fsencode(member.linkname)).hexdigest()==row["target_sha256"]
            else:
                assert row["kind"]=="file"
                if "hardlink_to" in row:
                    assert member.islnk() and member.linkname==row["hardlink_to"]
                else:
                    assert member.isfile() and member.size==row["size"]
                stream=tar.extractfile(member)
                assert stream is not None
                count=0;hash_value=hashlib.sha256()
                with stream:
                    while block:=stream.read(1<<20):
                        count+=len(block);hash_value.update(block)
                assert count==row["size"] and hash_value.hexdigest()==row["sha256"]
                files+=1;bytes_read+=count
    assert before=={str(x):identity(x) for x in paths}
    report=dict(schema="heptatorch.original-base-ci.archive-readback.v1",
                status="PASS_COMPLETE_ARCHIVE_MEMBER_READBACK",qualification="transport-only",
                archive=archive,members=len(expected),files=files,file_bytes_read=bytes_read,
                missing_inputs=manifest["missing_inputs"],complete_archive_sha256_verified=True,
                every_member_name_mode_and_content_checked=True,archive_inputs_unchanged=True,
                native_qualification_inferred=False)
    with (root/"archive-readback.json").open("x") as stream:
        stream.write(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
