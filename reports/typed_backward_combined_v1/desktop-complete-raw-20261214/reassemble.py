#!/usr/bin/env python3
"""Reconstruct the exact retained combined2043 desktop evidence archive."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat

ARCHIVE_BYTES = 16402412
ARCHIVE_SHA256 = "da35b1d5e6ae05f692924be149757add60d0a986cf88cf0d946d6541160142d6"
ARCHIVE_GIT_BLOB = "e5e2717dae974f9447084a4512d247cd0a066ecb"
STEM = "complete2043-desktop-builds-and-raw.tar.xz"

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete fragment")
    raw = path.read_bytes()
    key = lambda s: (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(key(before) == key(path.lstat()) and len(raw) == before.st_size, "stable complete fragment")
    return raw

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    directory = args.directory.resolve(strict=True)
    manifest_path = directory/"archive-fragments.json"
    manifest_raw = read(manifest_path)
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.exact-archive-binary-fragments.v1"
         and manifest["archive_name"] == STEM and manifest["bytes"] == ARCHIVE_BYTES
         and manifest["sha256"] == ARCHIVE_SHA256 and manifest["git_blob_sha1"] == ARCHIVE_GIT_BLOB,
         "fixed complete archive identity")
    need(len(manifest["parts"]) == 3, "all three exact binary fragments")
    chunks,offset = [],0
    for index,part in enumerate(manifest["parts"]):
        name = STEM + ".part-%03d" % index
        need(part["index"] == index and part["name"] == name and part["offset"] == offset,
             "exact fragment order and contiguous offsets")
        raw = read(directory/name)
        need(len(raw) == part["bytes"] and hashlib.sha256(raw).hexdigest() == part["sha256"],
             "whole fragment SHA-256")
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == part["git_blob_sha1"],
             "exact committed binary fragment")
        chunks.append(raw)
        offset += len(raw)
    whole = b"".join(chunks)
    need(offset == ARCHIVE_BYTES and hashlib.sha256(whole).hexdigest() == ARCHIVE_SHA256,
         "complete original compressed bytes")
    need(hashlib.sha1(b"blob "+str(len(whole)).encode()+b"\0"+whole).hexdigest() == ARCHIVE_GIT_BLOB,
         "complete original Git-object identity")
    need(read(manifest_path) == manifest_raw, "manifest unchanged")
    for part,raw in zip(manifest["parts"],chunks):
        need(read(directory/part["name"]) == raw, "every complete input fragment unchanged")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(whole)
        stream.flush()
        os.fsync(stream.fileno())
    need(read(args.output) == whole, "entire written archive readback")
    print(json.dumps(dict(status="PASS_EXACT_ORIGINAL_ARCHIVE_REASSEMBLY",
        output=str(args.output.resolve()),bytes=ARCHIVE_BYTES,sha256=ARCHIVE_SHA256,
        git_blob_sha1=ARCHIVE_GIT_BLOB,parts=3,runtime_reexecuted=False),sort_keys=True))

if __name__ == "__main__":
    main()
