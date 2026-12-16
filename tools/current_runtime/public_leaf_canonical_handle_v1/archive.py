#!/usr/bin/env python3
"""Preserve complete build output and reread every archived member."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tarfile


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(path):
    before = path.stat()
    digest, length = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
            length += len(block)
    after = path.stat()
    need(all(getattr(before, key) == getattr(after, key)
             for key in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "file changed during whole read")
    return dict(bytes=length, sha256=digest.hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, destination = args.root.resolve(strict=True), args.output.absolute()
    need(root.is_dir() and destination == destination.resolve() and not destination.exists(),
         "existing root and fresh canonical archive destination")
    need(destination != root and root not in destination.parents,
         "archive output is outside the original build tree")
    destination.mkdir(parents=True)
    entries = {}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        before = path.lstat()
        if stat.S_ISDIR(before.st_mode):
            entries[name] = dict(kind="directory", mode=stat.S_IMODE(before.st_mode))
        elif stat.S_ISLNK(before.st_mode):
            entries[name] = dict(kind="symlink", mode=stat.S_IMODE(before.st_mode),
                                 target=os.readlink(path))
        else:
            need(stat.S_ISREG(before.st_mode), "ordinary file: " + name)
            entries[name] = dict(kind="file", mode=stat.S_IMODE(before.st_mode), **identity(path))
    archive = destination / "complete-build.tar"
    with tarfile.open(archive, "w", format=tarfile.PAX_FORMAT, dereference=False) as bundle:
        for name in entries:
            bundle.inodes.clear()
            bundle.add(root / name, arcname=name, recursive=False)
    seen = set()
    with tarfile.open(archive, "r:") as bundle:
        for member in bundle:
            name = member.name.rstrip("/") if member.isdir() else member.name
            need(name in entries and name not in seen, "complete unique member: " + name)
            seen.add(name)
            expected = entries[name]
            need(member.mode == expected["mode"], "exact original mode: " + name)
            if expected["kind"] == "directory":
                need(member.isdir(), "directory type")
            elif expected["kind"] == "symlink":
                need(member.issym() and member.linkname == expected["target"], "symlink type and target")
            else:
                need(member.isfile() and member.size == expected["bytes"], "regular full file")
                digest, length = hashlib.sha256(), 0
                with bundle.extractfile(member) as stream:
                    for block in iter(lambda: stream.read(1 << 20), b""):
                        digest.update(block)
                        length += len(block)
                need(dict(bytes=length, sha256=digest.hexdigest()) ==
                     {key: expected[key] for key in ("bytes", "sha256")}, "all archived file bytes: " + name)
    need(seen == set(entries), "all original members retained exactly once")
    for name, expected in entries.items():
        path = root / name
        need(stat.S_IMODE(path.lstat().st_mode) == expected["mode"], "original mode unchanged")
        if expected["kind"] == "file":
            need(not path.is_symlink() and identity(path) ==
                 {key: expected[key] for key in ("bytes", "sha256")}, "all original file bytes unchanged")
        elif expected["kind"] == "symlink":
            need(path.is_symlink() and os.readlink(path) == expected["target"], "original symlink unchanged")
        else:
            need(path.is_dir() and not path.is_symlink(), "original directory unchanged")
    need({path.relative_to(root).as_posix() for path in root.rglob("*")} == set(entries),
         "whole original inventory unchanged")
    report = dict(schema="heptatorch.public-leaf-canonical-handle.complete-paired-archive.v1",
        status="PASS_COMPLETE_BUILD_ARCHIVE_MEMBER_BYTES", members=entries,
        original_root=str(root), archive=identity(archive),
        original_files_unchanged=True, archive_writer_native_executed=False,
        archived_native_reports_not_reclassified=True, numerical_qualification=False,
        public_qualification="HOLD")
    (destination / "manifest.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], complete_members=len(entries),
                          archive=report["archive"]), sort_keys=True))


if __name__ == "__main__":
    main()
