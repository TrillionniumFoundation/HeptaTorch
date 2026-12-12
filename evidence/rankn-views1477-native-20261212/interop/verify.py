#!/usr/bin/env python3
"""Verify every retained file, optionally restore into a new directory."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read_archive(here, manifest):
    """Reconstruct a v2 split archive, or read an existing v1 archive."""
    parts = manifest.get("archive_parts")
    if parts is None:
        name = manifest["archive"]
        need(isinstance(name, str) and name not in ("", ".", "..")
             and PurePosixPath(name).name == name and "\\" not in name,
             "one local archive filename")
        return (here / name).read_bytes()
    need(isinstance(parts, list) and len(parts) > 0, "nonempty archive parts")
    chunks, names, offset = [], set(), 0
    for part in parts:
        name = part["name"]
        need(isinstance(name, str) and name not in ("", ".", "..")
             and PurePosixPath(name).name == name and "\\" not in name
             and name not in names, "unique local part filename")
        need(type(part["offset"]) is int and part["offset"] == offset
             and type(part["bytes"]) is int
             and 0 < part["bytes"] <= 8 * 1024 * 1024,
             "consecutive bounded part: " + name)
        data = (here / name).read_bytes()
        need(len(data) == part["bytes"]
             and hashlib.sha256(data).hexdigest() == part["sha256"],
             "exact archive part identity: " + name)
        chunks.append(data)
        names.add(name)
        offset += len(data)
    need(offset == manifest["archive_bytes"], "complete archive part length")
    return b"".join(chunks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--restore", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    manifest = json.loads((here / "manifest.json").read_text())
    raw = read_archive(here, manifest)
    need(len(raw) == manifest["archive_bytes"]
         and hashlib.sha256(raw).hexdigest() == manifest["archive_sha256"],
         "complete archive identity")
    expected = {row["path"]: row for row in manifest["files"]}
    need(len(expected) == len(manifest["files"]) == manifest["files_count"],
         "unique complete manifest")
    if args.restore:
        args.restore.mkdir(parents=True, exist_ok=False)
    seen, total = set(), 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as bundle:
        for member in bundle:
            path = PurePosixPath(member.name)
            need(member.isfile() and not path.is_absolute() and ".." not in path.parts
                 and member.name in expected and member.name not in seen,
                 "one declared regular member")
            data = bundle.extractfile(member).read()
            wanted = expected[member.name]
            need(len(data) == member.size == wanted["bytes"]
                 and member.mode == wanted["mode"]
                 and hashlib.sha256(data).hexdigest() == wanted["sha256"],
                 "exact retained bytes/mode: " + member.name)
            if args.restore:
                target = args.restore / member.name
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as stream:
                    stream.write(data)
                target.chmod(member.mode)
            seen.add(member.name)
            total += len(data)
    need(seen == set(expected) and total == manifest["total_file_bytes"],
         "all complete original members")
    print(json.dumps(dict(
        status="PASS_COMPLETE_RECORDS_RESTORED" if args.restore else "PASS_COMPLETE_RECORDS_VERIFIED",
        files=len(seen), bytes=total, archive_sha256=manifest["archive_sha256"],
        runtime_executed=False, full_pytorch_rewrite_complete=False), sort_keys=True))


if __name__ == "__main__":
    main()
