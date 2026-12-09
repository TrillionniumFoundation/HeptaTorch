#!/usr/bin/env python3
"""Seal a completed capture without asserting numerical or reference qualification."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(s):
    return dict(device=s.st_dev, inode=s.st_ino, bytes=s.st_size, mode=stat.S_IMODE(s.st_mode),
                links=s.st_nlink, mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns)


def physical(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "physical path without any symlink: " + str(path))
    return path


def read(path, expected=None):
    path = physical(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular physical file: " + str(path))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(fd)
        need(identity(opened) == identity(before), "opened original file identity")
        chunks = []
        while True:
            raw = os.read(fd, 1 << 20)
            if not raw:
                break
            chunks.append(raw)
        raw = b"".join(chunks)
        need(identity(os.fstat(fd)) == identity(before) == identity(path.lstat()), "stable complete file")
    finally:
        os.close(fd)
    need(expected is None or sha(raw) == expected, "complete expected file digest: " + str(path))
    return raw, dict(identity(before), sha256=sha(raw))


def census(directory):
    directory = physical(directory)
    result = set()
    for current, directories, files in os.walk(directory, followlinks=False):
        for name in directories:
            p = Path(current) / name
            s = p.lstat()
            need(stat.S_ISDIR(s.st_mode) and not p.is_symlink(), "physical capture directory")
        for name in files:
            p = Path(current) / name
            result.add(str(p.relative_to(directory)))
            need(stat.S_ISREG(p.lstat().st_mode) and not p.is_symlink(), "only regular captured evidence")
    return result


def create(directory, expected_report):
    directory = physical(directory)
    names = census(directory)
    files = {}
    for name in sorted(names):
        _, files[name] = read(directory / name)
    need(files["report.json"]["sha256"] == expected_report, "actual requested completed producer report")
    need(census(directory) == names, "no additions or removals while sealing")
    for name, row in files.items():
        need(read(directory / name)[1] == row, "complete captured file tail check")
    return dict(schema="heptatorch.successor.composition-capture-seal.v1",
                status="PHYSICAL_CAPTURE_SEAL_ONLY", directory=str(directory), files=files,
                report_sha256=expected_report, native_executed=False, Torch_executed=False,
                numerical_qualification_granted=False, full_reference_custody_replayed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.absolute().is_relative_to(args.directory.absolute()),
         "seal outside the unchanged capture")
    result = create(args.directory, args.expected_report_sha256)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], files=len(result["files"]),
                         sha256=sha(args.output.read_bytes()))), flush=True)


if __name__ == "__main__":
    main()
