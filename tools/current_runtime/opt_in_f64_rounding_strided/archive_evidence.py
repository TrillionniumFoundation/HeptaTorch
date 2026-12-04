#!/usr/bin/env python3
"""Retain and reread complete native build and execution directories."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def archive(directory, destination):
    paths = sorted(directory.rglob("*"))
    if any(path.is_symlink() for path in paths):
        raise ValueError("evidence directories must contain regular files")
    paths = [path for path in paths if path.is_file()]
    inventory = [{"path": str(path.relative_to(directory)), "bytes": path.stat().st_size,
                  "sha256": sha(path.read_bytes())} for path in paths]
    with tarfile.open(destination, "x:xz", preset=3) as target:
        for path in paths:
            target.add(path, arcname=str(path.relative_to(directory)), recursive=False)
    with tarfile.open(destination, "r:xz") as retained:
        members = retained.getmembers()
        if [m.name for m in members] != [row["path"] for row in inventory]:
            raise ValueError("archive member inventory changed")
        for member, expected in zip(members, inventory, strict=True):
            if not member.isfile():
                raise ValueError("non-regular archive member")
            raw = retained.extractfile(member).read()
            if len(raw) != expected["bytes"] or sha(raw) != expected["sha256"]:
                raise ValueError("archive member failed physical readback: " + member.name)
    return {"path": destination.name, "bytes": destination.stat().st_size,
            "sha256": sha(destination.read_bytes()), "members": inventory,
            "complete_member_readback_verified": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if len({p.name for p in args.directory}) != len(args.directory):
        raise ValueError("evidence directory names must be distinct")
    args.output.mkdir(parents=True, exist_ok=False)
    archives = [archive(path, args.output / (path.name + ".tar.xz")) for path in args.directory]
    result = {"schema": "heptatorch.f64-unary-strided-archive.v1", "status": "PASS_COMPLETE_READBACK",
              "archives": archives, "archiver_sha256": sha(Path(__file__).read_bytes()),
              "native_execution_status_unchanged": True}
    (args.output / "archive.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "archives": len(archives),
                      "members": sum(len(a["members"]) for a in archives),
                      "archive_bytes": sum(a["bytes"] for a in archives)}, sort_keys=True))


if __name__ == "__main__":
    main()
