#!/usr/bin/env python3
"""Restore every primary qualification leaf, checking bytes, modes and paths."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tarfile

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=HERE / "evidence/actual-records.tar.xz")
    parser.add_argument("--manifest", type=Path, default=HERE / "evidence/manifest.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    raw = args.archive.read_bytes()
    need(manifest["schema"] == "heptatorch.rankn151.complete-evidence.v1"
         and len(raw) == manifest["archive"]["bytes"]
         and sha(raw) == manifest["archive"]["sha256"], "exact complete evidence archive")
    records = {row["path"]: row for row in manifest["files"]}
    need(len(records) == len(manifest["files"]), "unique manifest leaf paths")
    with tarfile.open(args.archive, mode="r:xz") as archive:
        members = archive.getmembers()
        need(len(members) == len(records) and {member.name for member in members} == set(records), "complete archive member set")
        for member in members:
            path = PurePosixPath(member.name)
            need(member.isfile() and not path.is_absolute() and ".." not in path.parts
                 and member.name == str(path) and member.size == records[member.name]["bytes"]
                 and member.mode & 0o777 == records[member.name]["mode"], "regular bounded manifest member")
        args.output.mkdir(parents=True, exist_ok=False)
        total = 0
        for member in members:
            with archive.extractfile(member) as stream:
                data = stream.read()
            row = records[member.name]
            need(len(data) == row["bytes"] and sha(data) == row["sha256"], (member.name, "exact primary bytes"))
            target = args.output.joinpath(*PurePosixPath(member.name).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            os.chmod(target, row["mode"])
            total += len(data)
    need(total == manifest["uncompressed_bytes"], "complete restored original byte count")
    report = dict(status="PASS_COMPLETE_RANKN151_EVIDENCE_RESTORATION", files=len(records), bytes=total,
                  archive_sha256=sha(raw), manifest_sha256=sha(args.manifest.read_bytes()),
                  restore_source_sha256=sha(Path(__file__).read_bytes()), all_modes_verified=True)
    (args.output / "restoration.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
