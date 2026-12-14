#!/usr/bin/env python3
"""Make a fresh, unique physical copy of the complete fixed1247 preparation.

This optional staging step never launches a numerical controller. It rejects
symlinks and special files, checks available disk space before creating output,
and leaves incomplete output available for inspection on failure.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat

PARENT = "241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("original35 unique staging: " + message)


def identity(value):
    return (value.st_dev, value.st_ino, value.st_size, value.st_mode, value.st_mtime_ns, value.st_ctime_ns)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predecessor", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = args.predecessor.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical output directory")
    need(not output.is_relative_to(source) and not source.is_relative_to(output), "disjoint source and destination")
    profile = json.loads((source / "candidate/tools/current_runtime/successor_admission/actual-profile.json").read_bytes())
    need((profile["source_sha256"], profile["functions"], profile["units"]) == (PARENT, 1247, 25),
         "the fixed complete predecessor preparation")
    reference = json.loads((source / "unique-reference-preparation.json").read_bytes())
    need(len(reference["physical_copies"]) == 12570, "all12570 unique fixed reference files")
    references = {}
    for row in reference["physical_copies"]:
        path = Path(row["destination_path"])
        need(path.is_absolute() and path.resolve(strict=True) == path and path.is_relative_to(source),
             "each original reference destination is inside the exact predecessor")
        relative = str(path.relative_to(source))
        need(relative not in references, "unique reference destination")
        references[relative] = row
    files, directories, total_bytes = [], [], 0
    for directory, dirs, names in os.walk(source, followlinks=False):
        directory = Path(directory)
        for name in sorted(dirs):
            path = directory / name
            info = path.lstat()
            need(stat.S_ISDIR(info.st_mode) and not path.is_symlink(), "ordinary source directories only")
            directories.append((path.relative_to(source), info.st_mode & 0o777))
        for name in sorted(names):
            path = directory / name
            info = path.lstat()
            need(stat.S_ISREG(info.st_mode) and not path.is_symlink(), "ordinary complete source files only")
            files.append((path.relative_to(source), info))
            total_bytes += info.st_size
    need(set(references) <= {str(relative) for relative, _ in files}, "every reference file belongs to the full copy")
    disk_parent = output.parent
    while not disk_parent.exists():
        disk_parent = disk_parent.parent
    needed = total_bytes + (64 << 20) + len(files) * 4096
    need(shutil.disk_usage(disk_parent).free >= needed,
         "insufficient free space for the complete unique copy; need at least " + str(needed) + " bytes")
    output.mkdir(parents=True)
    # Keep directories writable until every complete file has been installed.
    for relative, _ in sorted(directories, key=lambda row: len(row[0].parts)):
        (output / relative).mkdir()
    copied = []
    for relative, before in sorted(files, key=lambda row: str(row[0])):
        origin, destination = source / relative, output / relative
        need(identity(origin.lstat()) == identity(before), "source unchanged before copying")
        digest = hashlib.sha256()
        size = 0
        with origin.open("rb") as left, destination.open("xb") as right:
            while True:
                chunk = left.read(1 << 20)
                if not chunk:
                    break
                digest.update(chunk)
                right.write(chunk)
                size += len(chunk)
        need(identity(origin.lstat()) == identity(before) and size == before.st_size,
             "complete source unchanged during copying")
        os.chmod(destination, before.st_mode & 0o777)
        current = destination.lstat()
        need(current.st_nlink == 1 and (current.st_dev, current.st_ino) != (before.st_dev, before.st_ino),
             "separate unique physical destination")
        check = hashlib.sha256()
        with destination.open("rb") as handle:
            while True:
                chunk = handle.read(1 << 20)
                if not chunk:
                    break
                check.update(chunk)
        need(check.hexdigest() == digest.hexdigest() and current.st_size == size,
             "every copied byte read back independently")
        row = dict(relative=str(relative), bytes=size, sha256=digest.hexdigest(), mode=current.st_mode & 0o777,
                   independent_file_identity=True)
        if str(relative) in references:
            expected = references[str(relative)]
            need((row["bytes"], row["sha256"], row["mode"]) == (expected["bytes"], expected["sha256"], expected["mode"]),
                 "complete fixed reference bytes and mode preserved")
        copied.append(row)
    for relative, mode in sorted(directories, key=lambda row: -len(row[0].parts)):
        os.chmod(output / relative, mode)
    report = dict(schema="heptatorch.rankn1466-original35.unique-predecessor-copy.v1",
        status="PASS_UNIQUE_PREDECESSOR_COPY_ONLY", predecessor=str(source), output=str(output),
        files=len(copied), bytes=total_bytes, fixed_reference_files=12570, copies=copied,
        current1466_preparation_performed=False, native_executed=False, numerical_qualification_transferred=False)
    (output / "unique-predecessor-copy.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "files", "bytes", "fixed_reference_files")}, sort_keys=True))


if __name__ == "__main__":
    main()
