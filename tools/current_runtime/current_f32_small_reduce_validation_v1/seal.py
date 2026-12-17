#!/usr/bin/env python3
"""Preserve every source-validation output and reread the entire ordinary TAR."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import tarfile

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "ordinary complete source evidence")
    raw = path.read_bytes()
    after = path.lstat()
    physical = {key: getattr(before, key) for key in FIELDS}
    need(len(raw) == before.st_size and physical == {key: getattr(after, key) for key in FIELDS},
         "stable complete evidence bytes")
    return raw, physical


def dump(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path)[0] == raw, "complete evidence JSON readback")
    return identity(raw)


def paths(root):
    result = []
    for path in root.rglob("*"):
        mode = path.lstat().st_mode
        need(not path.is_symlink(), "no evidence symlink")
        if stat.S_ISDIR(mode):
            continue
        need(stat.S_ISREG(mode), "source gate evidence contains only ordinary files")
        result.append(path)
    return sorted(result, key=lambda path: path.relative_to(root).as_posix())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    output = args.output.resolve()
    need(root.is_dir() and not output.is_relative_to(root), "fresh separate archive destination")
    output.mkdir(parents=True, exist_ok=False)
    original_paths = paths(root)
    need(original_paths, "nonempty complete source evidence")
    rows = {}
    for path in original_paths:
        raw, physical = read(path)
        relative = path.relative_to(root).as_posix()
        rows[relative] = dict(identity=identity(raw), physical=physical,
                              mode=stat.S_IMODE(physical["st_mode"]))
    manifest = dict(schema="heptatorch.current-f32-small-reduce.whole-source-evidence.v1",
                    root=str(root), files=rows, file_count=len(rows),
                    file_bytes=sum(row["identity"]["bytes"] for row in rows.values()))
    manifest_fact = dump(output / "manifest.json", manifest)
    archive = output / "evidence.tar.xz"
    with tarfile.open(archive, "x:xz", format=tarfile.PAX_FORMAT) as writer:
        for path in original_paths:
            relative = path.relative_to(root).as_posix()
            raw, physical = read(path)
            need(identity(raw) == rows[relative]["identity"] and physical == rows[relative]["physical"],
                 "complete prearchive original identity")
            writer.add(path, arcname=relative, recursive=False)
            after_raw, after_physical = read(path)
            need(after_raw == raw and after_physical == physical, "complete archived original unchanged")
    checked = {}
    with tarfile.open(archive, "r:xz") as reader:
        for member in reader:
            relative = member.name
            need(member.isfile() and relative in rows and relative not in checked,
                 "unique complete ordinary TAR inventory")
            row = rows[relative]
            need(member.size == row["identity"]["bytes"] and member.mode == row["mode"],
                 "exact complete TAR size and mode")
            stream = reader.extractfile(member)
            need(stream is not None, "whole TAR member stream")
            with stream:
                raw = stream.read()
            need(identity(raw) == row["identity"], "every complete TAR member byte")
            checked[relative] = identity(raw)
    need(set(checked) == set(rows) and paths(root) == original_paths,
         "entire source output inventory preserved")
    for path in original_paths:
        raw, physical = read(path)
        row = rows[path.relative_to(root).as_posix()]
        need(identity(raw) == row["identity"] and physical == row["physical"],
             "complete postarchive original reread")
    archive_fact = identity(read(archive)[0])
    checksums = dict(archive=archive_fact, manifest=manifest_fact)
    checksum_fact = dump(output / "checksums.json", checksums)
    result = dict(schema="heptatorch.current-f32-small-reduce.whole-source-archive-readback.v1",
                  status="PASS_COMPLETE_SOURCE_EVIDENCE_TAR_READBACK",
                  source_gate_success_inferred=False, native_qualification_inferred=False,
                  Torch_qualification_inferred=False, transport_only=True,
                  file_count=len(rows), file_bytes=manifest["file_bytes"],
                  archive=archive_fact, manifest=manifest_fact, checksums=checksum_fact,
                  every_member_whole_SHA256_verified=True,
                  complete_original_inventory_reread=True)
    dump(output / "readback.json", result)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
