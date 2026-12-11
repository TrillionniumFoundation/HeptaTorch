#!/usr/bin/env python3
"""Restore every complete source/evidence member as an independent regular single-link file."""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile

def need(value, message):
    if not value:
        raise AssertionError(message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def git_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
def read(path):
    path = Path(path)
    before = path.stat()
    need(not path.is_symlink() and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "regular single-link input")
    raw = path.read_bytes()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
         (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
         "stable complete input read")
    return raw
def member_path(name):
    need(type(name) is str and name and "\\" not in name and "\0" not in name,
         "plain POSIX relative member path")
    parts = name.split("/")
    need(not name.startswith("/") and all(p not in ("", ".", "..") for p in parts),
         "no absolute path, empty path component or traversal")
    value = PurePosixPath(name)
    need(str(value) == name and not value.is_absolute(), "canonical member path")
    return value
def main(args):
    index_path = args.index.resolve(strict=True)
    index_raw = read(index_path)
    need(sha(index_raw) == args.expected_index_sha256, "entire externally pinned archive index")
    index = json.loads(index_raw)
    need(index["schema"] == "heptatorch.gradfn-mode.complete-source-cas-index.v1",
         "one declared archive format")
    evidence = index_path.parent
    chunks = []
    for ordinal, part in enumerate(index["parts"]):
        need(part["ordinal"] == ordinal, "complete ordered archive parts")
        relative = member_path(part["path"])
        target = evidence.joinpath(*relative.parts)
        need(target.resolve(strict=True).is_relative_to(evidence), "archive part remains inside evidence")
        raw = read(target)
        need(type(part["bytes"]) is int and len(raw) == part["bytes"]
             and sha(raw) == part["sha256"] and git_sha(raw) == part["git_blob_sha1"],
             "every complete part byte count, SHA256 and Git blob SHA1")
        chunks.append(raw)
    packed = b"".join(chunks)
    need(len(packed) == index["archive_bytes"] and sha(packed) == index["archive_sha256"],
         "complete reconstructed archive identity")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    tar_bytes = decoder.decompress(packed, max_length=index["uncompressed_tar_bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and len(tar_bytes) == index["uncompressed_tar_bytes"],
         "one complete XZ stream, exact decompressed extent, no trailing data")
    need(sha(tar_bytes) == index["uncompressed_tar_sha256"], "complete uncompressed tar identity")
    manifest_raw = read(evidence / "complete-members.json")
    need(sha(manifest_raw) == index["complete_members_sha256"]
         and len(manifest_raw) == index["complete_members_bytes"], "entire external member catalog")
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.gradfn-mode.complete-source-members.v1",
         "complete source/evidence member catalog")
    rows = manifest["members"]
    names = []
    by_digest = {}
    for row in rows:
        name = str(member_path(row["member"]))
        need(type(row["bytes"]) is int and row["bytes"] >= 0
             and type(row["mode"]) is int and 0 <= row["mode"] <= 0o777
             and re.fullmatch("[0-9a-f]{64}", row["sha256"]), "exact member type, extent, mode and SHA")
        names.append(name)
        previous = by_digest.setdefault(row["sha256"], row["bytes"])
        need(previous == row["bytes"], "one exact byte count for each complete CAS object")
    need(len(names) == len(set(names)) == index["original_members"]
         and sum(row["bytes"] for row in rows) == index["original_bytes"]
         and len(by_digest) == index["cas_objects"], "complete catalog census")
    name_set = set(names)
    for name in names:
        need(not any(str(parent) in name_set for parent in PurePosixPath(name).parents if str(parent) != "."),
             "no file-directory path collision")
    cas = {}
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:") as archive:
        for entry in archive:
            need(entry.name not in seen and entry.isfile() and not entry.issym() and not entry.islnk()
                 and entry.mode == 0o400 and entry.uid == entry.gid == 0 and entry.mtime == 0,
                 "unique independent regular canonical archive member")
            seen.add(entry.name)
            stream = archive.extractfile(entry)
            need(stream is not None, "regular archive payload")
            raw = stream.read()
            need(len(raw) == entry.size, "whole tar member bytes")
            if entry.name == "complete-members.json":
                need(raw == manifest_raw, "archive and external catalog byte identity")
            else:
                match = re.fullmatch(r"cas/([0-9a-f]{64})", entry.name)
                need(match is not None and match[1] in by_digest, "only declared complete CAS objects")
                digest = match[1]
                need(len(raw) == by_digest[digest] and sha(raw) == digest, "complete CAS byte identity")
                cas[digest] = raw
    need(seen == {"complete-members.json"} | {"cas/" + d for d in by_digest}
         and set(cas) == set(by_digest), "all and only expected archive members")
    out = args.output.absolute()
    need(not out.exists() and not out.is_symlink(), "never overwrite an existing output")
    for parent in out.parents:
        if parent.exists():
            need(parent.is_dir() and not parent.is_symlink(), "no symlink in output ancestry")
    out.mkdir(parents=True, exist_ok=False)
    for row in rows:
        target = out.joinpath(*member_path(row["member"]).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        need(target.resolve().is_relative_to(out.resolve()), "restoration stays within fresh root")
        with target.open("xb") as stream:
            stream.write(cas[row["sha256"]])
        target.chmod(row["mode"])
    actual = set()
    physical_identities = set()
    for p in out.rglob("*"):
        need(not p.is_symlink(), "restored paths have no symlinks")
        if p.is_dir():
            continue
        st = p.stat()
        need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "regular single-link restored member")
        actual.add(str(p.relative_to(out)))
        physical_identities.add((st.st_dev, st.st_ino))
    need(actual == name_set and len(physical_identities) == len(rows),
         "every restored name exists as a separate physical regular file")
    for row in rows:
        target = out / row["member"]
        raw = read(target)
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"]
             and stat.S_IMODE(target.stat().st_mode) == row["mode"],
             "complete restored bytes and mode")
    result = dict(schema="heptatorch.gradfn-mode.complete-source-cas-restore.v1",
        status="PASS_ALL_MEMBERS_RESTORED_AND_BYTE_MODE_VERIFIED",
        archive_sha256=sha(packed), index_sha256=sha(index_raw),
        complete_members_sha256=sha(manifest_raw), original_members=len(rows),
        original_bytes=sum(row["bytes"] for row in rows), cas_objects=len(cas),
        every_restored_file_regular_single_link=True, independent_physical_files=len(physical_identities),
        symlinks_or_hardlinks_created=False, overwritten_existing_files=False,
        native_executed=False, Torch_executed=False, qualification_claimed=False)
    report = args.report.absolute()
    need(report != out and out not in report.parents and not report.exists(),
         "new external restore report")
    report.parent.mkdir(parents=True, exist_ok=True)
    with report.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--expected-index-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    main(parser.parse_args())
