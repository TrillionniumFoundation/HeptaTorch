#!/usr/bin/env python3
"""Supervise the explicitly bound archive-selected worker; preserve all process evidence."""
import argparse
import hashlib
import os
from pathlib import Path
import stat
import sys
import types

PREFIX = "continuation/main64_recovery_archive_provider_v1/"
PROVIDER = {"path":"continuation/main64_recovery_archive_provider_v1/archive_recovery_provider.py","blob_sha":"28e63dd582251317370a57b08fb44d9f83fe71c1","bytes":30296,"sha256":"376e52f49adc34e6265f0b25de5e294f65b495c6202950d4212fb2513f13f6b6"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def first_fixed(path, pin):
    path = Path(path)
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "absolute fixed source without symlinks")
    st = path.lstat()
    before = {key: str(getattr(st, key)) for key in FIELDS}
    need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1
         and 0 <= st.st_size == pin["bytes"] <= 64 << 20,
         "one complete bounded fixed source")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        need(before == {key: str(getattr(os.fstat(stream.fileno()), key)) for key in FIELDS},
             "fixed source unchanged at open")
        raw = stream.read((64 << 20) + 1)
        after = {key: str(getattr(os.fstat(stream.fileno()), key)) for key in FIELDS}
    need(before == after == {key: str(getattr(path.lstat(), key)) for key in FIELDS}
         and identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
         "whole initial fixed bytes, three identities and nine physical fields")
    return raw


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    repository = Path(args.repository).resolve(strict=True)
    need(Path(__file__).resolve(strict=True) == repository / PREFIX / "run_recovery.py",
         "actual explicit archive-selected driver path")
    P = module(first_fixed(repository / PROVIDER["path"], PROVIDER),
               repository / PROVIDER["path"], "fixed_archive_recovery_provider")
    provider = P.bind_provider(repository, args.retained_root,
                               args.input, args.input_sha256)
    need(provider.input["program"] == PROVIDER
         and provider.input["driver"]["path"] == PREFIX + "run_recovery.py",
         "complete actual driver and provider input identities")
    provider.run_driver(args.scope)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
