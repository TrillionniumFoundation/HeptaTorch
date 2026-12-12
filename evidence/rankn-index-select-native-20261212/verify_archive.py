#!/usr/bin/env python3
"""Verify every original record; optionally restore into a new directory.

No archived program is executed. The checked-in manifest binds each complete
regular file, its byte count and mode, and the entire compressed archive.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=HERE / "manifest.json")
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--restore", type=Path,
                        help="Optional new directory. An existing destination is refused.")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_bytes())
    need(manifest["schema"] == "heptatorch.rankn-index-select.execution-archive.v1", "known archive schema")
    archive = args.archive or args.manifest.parent / manifest["archive"]["file"]
    need(archive.stat().st_size == manifest["archive"]["bytes"]
         and digest(archive) == manifest["archive"]["sha256"], "complete original archive identity")
    records = manifest["records"]
    expected = {row["path"]: row for row in records}
    need(len(expected) == len(records), "unique manifest records")
    for name in expected:
        path = PurePosixPath(name)
        need(not path.is_absolute() and path.parts and ".." not in path.parts
             and str(path) == name, "safe complete member path")
    target = args.restore.resolve() if args.restore is not None else None
    if target is not None:
        need(not target.exists(), "restore destination must be new")
        target.mkdir(parents=True)
    seen, total = set(), 0
    with tarfile.open(archive, "r|gz") as source:
        for member in source:
            need(member.isfile() and member.name in expected and member.name not in seen,
                 "one declared regular original record: " + member.name)
            row = expected[member.name]
            need(member.size == row["bytes"] and member.mode == row["mode"],
                 "exact original byte count and mode: " + member.name)
            stream = source.extractfile(member)
            need(stream is not None, "complete member stream")
            content_hash, length, output = hashlib.sha256(), 0, None
            if target is not None:
                path = target.joinpath(*PurePosixPath(member.name).parts)
                path.parent.mkdir(parents=True, exist_ok=True)
                descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                output = os.fdopen(descriptor, "wb")
            try:
                for block in iter(lambda: stream.read(1 << 20), b""):
                    content_hash.update(block)
                    length += len(block)
                    if output is not None:
                        output.write(block)
            finally:
                if output is not None:
                    output.close()
            need(length == row["bytes"] and content_hash.hexdigest() == row["sha256"],
                 "complete original content: " + member.name)
            if target is not None:
                path.chmod(row["mode"])
                need(stat.S_IMODE(path.stat().st_mode) == row["mode"]
                     and digest(path) == row["sha256"], "independent restored file readback")
            seen.add(member.name)
            total += length
    need(seen == set(expected) and len(seen) == manifest["files"]
         and total == manifest["original_bytes"], "every original record present exactly once")
    print(json.dumps(dict(schema="heptatorch.rankn-index-select.archive-verification.v1",
        status="PASS_COMPLETE_ARCHIVE_RESTORE" if target else "PASS_COMPLETE_ARCHIVE_READ",
        files=len(seen), original_bytes=total, archive_sha256=manifest["archive"]["sha256"],
        restored_to=str(target) if target else None, native_executed=False,
        full_pytorch_rewrite_complete=False), sort_keys=True))


if __name__ == "__main__":
    main()
