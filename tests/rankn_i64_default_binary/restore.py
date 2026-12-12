#!/usr/bin/env python3
"""Restore the exact declared original I64 default-layout binary records to a new directory."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    evidence = Path(__file__).resolve().parent / "evidence"
    manifest = json.loads((evidence / "manifest.json").read_bytes())
    archive_path = evidence / "actual-records.tar.xz"
    raw = archive_path.read_bytes()
    need((len(raw), sha(raw)) == (manifest["bytes"], manifest["sha256"]), "archive identity")
    entries = {}
    for row in manifest["files"]:
        path = PurePosixPath(row["path"])
        need(not path.is_absolute() and str(path) == row["path"] and ".." not in path.parts
             and row["path"] not in entries, "unique normalized relative file")
        entries[row["path"]] = row
    output = args.output.resolve()
    need(not output.exists(), "fresh output directory")
    with tarfile.open(archive_path, "r:xz") as archive:
        members = archive.getmembers()
        need(len(members) == len(entries) and {m.name for m in members} == entries.keys(), "exact membership")
        output.mkdir(parents=True)
        for member in members:
            row = entries[member.name]
            need(member.isfile() and member.size == row["bytes"] and member.mode == row["mode"], "regular original member")
            content = archive.extractfile(member).read()
            need(len(content) == row["bytes"] and sha(content) == row["sha256"], "complete member identity")
            target = output / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(content)
            target.chmod(row["mode"])
            need(target.read_bytes() == content, "complete restored bytes")
    print(json.dumps(dict(status="PASS_I64_DEFAULT_BINARY_ORIGINALS_RESTORED", files=len(entries),
                          bytes=sum(row["bytes"] for row in entries.values()))))


if __name__ == "__main__":
    main()
