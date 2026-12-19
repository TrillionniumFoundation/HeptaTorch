#!/usr/bin/env python3
"""Preserve every staged/application byte and full private inputs in an ordinary TAR."""
import argparse
import hashlib
import json
import os
import sys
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



def private_snapshot(private, root):
    """Retain every private regular byte and the exact limited venv symlink metadata."""
    destination = root / "complete-private-environment"
    destination.mkdir(exist_ok=False)
    (destination / "files").mkdir()
    def full(path):
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink >= 1,
             "complete original regular private file")
        raw = path.read_bytes()
        physical = {key: getattr(before, key) for key in FIELDS}
        need(physical == {key: getattr(path.lstat(), key) for key in FIELDS} and len(raw) == before.st_size,
             "stable entire private file")
        saved = destination / "files" / (identity(raw)["sha256"] + ".bin")
        if not saved.exists():
            with saved.open("xb") as stream:
                stream.write(raw)
            saved.chmod(0o400)
        copied, copied_physical = read(saved)
        need(copied == raw and stat.S_IMODE(copied_physical["st_mode"]) == 0o400,
             "complete readonly private file copy")
        return dict(identity=identity(raw), physical=physical, snapshot="files/" + saved.name)
    def census():
        rows = {}
        if not private.exists():
            need(not private.is_symlink(), "no hidden dangling private root")
            return rows
        need(private.is_dir() and not private.is_symlink(), "ordinary original private environment root")
        for directory, names, files in os.walk(private, followlinks=False):
            for name in sorted(names + files):
                path = Path(directory) / name
                relative = path.relative_to(private).as_posix()
                attached = path.lstat()
                physical = {key: getattr(attached, key) for key in FIELDS}
                if stat.S_ISLNK(attached.st_mode):
                    target = os.readlink(path)
                    if relative == "lib64":
                        need(target == "lib" and path.resolve(strict=True) == private / "lib",
                             "only the original venv lib64 directory alias")
                        resolved = dict(kind="directory", path=str(private / "lib"))
                    else:
                        need(relative in ("bin/python", "bin/python3", "bin/python3.12")
                             and path.resolve(strict=True) == Path(sys.executable).resolve(strict=True),
                             "only exact original venv links to the actual supervising CPython")
                        resolved = dict(kind="file", path=str(path.resolve(strict=True)), **full(path.resolve(strict=True)))
                    need(physical == {key: getattr(path.lstat(), key) for key in FIELDS}
                         and os.readlink(path) == target, "complete stable original venv link")
                    rows[relative] = dict(kind="symlink", target=target, physical=physical, resolved=resolved)
                elif stat.S_ISDIR(attached.st_mode):
                    continue
                else:
                    rows[relative] = dict(kind="file", **full(path))
        return dict(sorted(rows.items()))
    before = census()
    after = census()
    need(before == after, "whole actual private inventory and bytes unchanged across archival snapshot")
    return dump(destination / "inventory.json",
                dict(schema="heptatorch.current-f32-small-reduce.whole-private-archive.v1",
                     source_root=str(private), source_root_exists=private.exists(),
                     files=before, every_regular_file_whole_copied=True,
                     exact_venv_symlinks_recorded_without_TAR_link_entries=True,
                     native_or_Torch_success_inferred=False))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--private-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    output = args.output.resolve()
    need(root.is_dir() and not output.is_relative_to(root), "fresh separate archive destination")
    output.mkdir(parents=True, exist_ok=False)
    private_snapshot(args.private_root.resolve(), root)
    original_paths = paths(root)
    need(original_paths, "nonempty complete source evidence")
    rows = {}
    for path in original_paths:
        raw, physical = read(path)
        relative = path.relative_to(root).as_posix()
        rows[relative] = dict(identity=identity(raw), physical=physical,
                              mode=stat.S_IMODE(physical["st_mode"]))
    manifest = dict(schema="heptatorch.current-f32-small-reduce.whole-native-evidence.v1",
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
    result = dict(schema="heptatorch.current-f32-small-reduce.whole-native-archive-readback.v1",
                  status="PASS_COMPLETE_NATIVE_EVIDENCE_TAR_READBACK",
                  native_build_success_inferred=False, native_qualification_inferred=False,
                  Torch_qualification_inferred=False, transport_only=True,
                  file_count=len(rows), file_bytes=manifest["file_bytes"],
                  archive=archive_fact, manifest=manifest_fact, checksums=checksum_fact,
                  every_member_whole_SHA256_verified=True,
                  complete_original_inventory_reread=True)
    dump(output / "readback.json", result)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
