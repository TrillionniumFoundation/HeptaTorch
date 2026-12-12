#!/usr/bin/env python3
"""Restore only the exact declared regular files, checking every complete byte."""
import argparse
import hashlib
import json
import io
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
    here = Path(__file__).resolve().parent
    manifest = json.loads((here / "manifest.json").read_bytes())
    need(manifest["archive"] == "actual-records.tar.xz", "unexpected archive name")
    chunks = []
    for index, part in enumerate(manifest["parts"]):
        need(part["path"] == "actual-records.tar.xz.part" + str(index).zfill(2), "unexpected part path/order")
        chunk = (here / part["path"]).read_bytes()
        need(len(chunk) == part["bytes"] and sha(chunk) == part["sha256"], "archive part changed")
        chunks.append(chunk)
    raw = b"".join(chunks)
    need(len(raw) == manifest["bytes"] and sha(raw) == manifest["sha256"], "archive changed")
    entries = {}
    for row in manifest["files"]:
        name = row["path"]
        path = PurePosixPath(name)
        need(not path.is_absolute() and str(path) == name and ".." not in path.parts
             and name not in entries and 0 <= row["bytes"] <= 100000000,
             "invalid or duplicate declared path")
        entries[name] = row
    output = args.output.resolve()
    need(not output.exists(), "fresh output directory required")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
        members = archive.getmembers()
        need(len(members) == len(entries) and {m.name for m in members} == entries.keys(),
             "complete archive membership differs")
        output.mkdir(parents=True)
        total = 0
        for member in members:
            row = entries[member.name]
            need(member.isfile() and member.size == row["bytes"] and member.mode == row["mode"],
                 "non-regular or changed member")
            stream = archive.extractfile(member)
            need(stream is not None, "missing regular member bytes")
            content = stream.read()
            need(len(content) == row["bytes"] and sha(content) == row["sha256"], "member bytes differ")
            destination = output / member.name
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as target:
                target.write(content)
            destination.chmod(row["mode"])
            need(destination.read_bytes() == content, "restored bytes differ")
            total += len(content)
    print(json.dumps(dict(status="PASS_ALL_DECLARED_ORIGINALS_RESTORED", files=len(entries), bytes=total)))


if __name__ == "__main__":
    main()
