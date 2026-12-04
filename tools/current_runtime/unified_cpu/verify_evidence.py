#!/usr/bin/env python3
"""Strictly reassemble and verify archived native evidence without extracting it."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def safe_name(value):
    path = PurePosixPath(value)
    need(value and not path.is_absolute() and ".." not in path.parts
         and str(path) == value, "unsafe archive path")
    return value


def verify(directory, output=None):
    directory = directory.resolve(strict=True)
    manifest = json.loads((directory / "archive.json").read_bytes())
    member_raw = (directory / "members.json").read_bytes()
    need(digest(member_raw) == manifest["members_manifest_sha256"],
         "member manifest changed")
    pieces = []
    seen = set()
    for part in manifest["parts"]:
        name = safe_name(part["path"])
        need("/" not in name and name not in seen, "invalid or duplicate archive part")
        seen.add(name)
        path = directory / name
        need(path.is_file() and not path.is_symlink(), "regular archive part required")
        data = path.read_bytes()
        need(len(data) == part["bytes"] and digest(data) == part["sha256"],
             "archive part identity mismatch: " + name)
        pieces.append(data)
    archive = b"".join(pieces)
    need(len(archive) == manifest["archive"]["bytes"]
         and digest(archive) == manifest["archive"]["sha256"],
         "complete archive identity mismatch")
    promised = json.loads(member_raw)
    expected = {safe_name(row["path"]): row for row in promised["members"]}
    need(len(expected) == len(promised["members"]) == manifest["members"],
         "duplicate or missing member declarations")
    total = 0
    found = set()
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:xz") as stream:
        for member in stream:
            name = safe_name(member.name)
            need(name not in found and member.isfile(), "duplicate or nonregular member")
            found.add(name)
            data = stream.extractfile(member).read()
            if name == "members.json":
                need(data == member_raw, "embedded manifest differs")
                continue
            need(name in expected, "undeclared archive member")
            row = expected[name]
            need(len(data) == row["bytes"] and digest(data) == row["sha256"],
                 "archive member identity mismatch: " + name)
            total += len(data)
    need(found == set(expected) | {"members.json"}, "archive member set differs")
    need(total == manifest["uncompressed_bytes"], "member byte census differs")
    if output is not None:
        with output.open("xb") as target:
            target.write(archive)
    return {"status": "PASS_EXACT_EVIDENCE_REASSEMBLY",
            "archive_sha256": digest(archive), "archive_bytes": len(archive),
            "members": len(expected), "uncompressed_bytes": total,
            "runtime_qualification_performed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.directory, args.output), indent=2, sort_keys=True))
