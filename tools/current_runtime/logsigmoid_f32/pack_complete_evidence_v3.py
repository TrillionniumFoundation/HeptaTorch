#!/usr/bin/env python3
"""Retain and verify complete actual LogSigmoid execution records."""
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import stat
import tarfile

ROOTS = ("two-cold-v1", "saved-free-probe-v1", "supervised-v1",
         "supervised-v2", "supervised-v3")
REPORT = "edf1864d4d71dd7e3745c0b98ed5ba15c0d753ac634f395ee00700fcb89eaadb"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def identity(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1,
         "each input must be an ordinary single-link file: " + str(path))
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns,
            stat.S_IMODE(s.st_mode))


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = args.record_root.resolve(strict=True)
    need(not args.output.exists(), "archive destination must be new")
    report = root / "supervised-v3/report.json"
    need(digest(report) == REPORT, "exact complete three-gate report")
    result = json.loads(report.read_text())
    need(result["status"] == "PASS_THREE_ACTUAL_SUPERVISED_AND_PHYSICAL_GATES",
         "all three actual gates passed before packaging")
    rows = []
    sources = {}
    identities = {}
    for name in ROOTS:
        directory = root / name
        need(directory.is_dir() and not directory.is_symlink(), "one actual record directory")
        for path in sorted(directory.rglob("*")):
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                continue
            before = identity(path)
            sha = digest(path)
            need(identity(path) == before, "record input changed while hashing")
            relative = path.relative_to(root).as_posix()
            rows.append(dict(path=relative, original=str(path), bytes=before[2],
                             mode=before[5], sha256=sha))
            sources[relative] = path
            identities[relative] = before
    need(len(rows) == len(sources), "unique complete member paths")
    manifest = dict(schema="heptatorch.logsigmoid.complete-execution-archive.v3",
                    roots=list(ROOTS), files=rows, total_files=len(rows),
                    total_bytes=sum(row["bytes"] for row in rows),
                    report_sha256=REPORT, failed_attempts_retained=True,
                    all_original_member_bytes_included=True,
                    external_reference_installation_included=False,
                    original_absolute_dependency_records_preserved=True,
                    archive_does_not_recreate_historical_inodes_or_processes=True)
    manifest_bytes = encoded(manifest)
    args.output.mkdir(parents=True)
    manifest_path = args.output / "complete-execution-manifest.json"
    manifest_path.write_bytes(manifest_bytes)
    archive = args.output / "complete-execution-evidence.tar.xz"
    temporary = args.output / "complete-execution-evidence.tar.xz.partial"
    with lzma.open(temporary, "xb", filters=[dict(id=lzma.FILTER_LZMA2,
                   preset=6, dict_size=1 << 28)]) as compressed:
        with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.PAX_FORMAT) as tar:
            header = tarfile.TarInfo("complete-execution-manifest.json")
            header.size = len(manifest_bytes)
            header.mode = 0o644
            tar.addfile(header, io.BytesIO(manifest_bytes))
            for row in rows:
                path = sources[row["path"]]
                need(identity(path) == identities[row["path"]], "record changed before packing")
                header = tarfile.TarInfo(row["path"])
                header.size = row["bytes"]
                header.mode = row["mode"]
                with path.open("rb") as source:
                    tar.addfile(header, source)
                need(identity(path) == identities[row["path"]], "record changed while packing")
    expected = {row["path"]: row for row in rows}
    seen = set()
    with tarfile.open(temporary, "r|xz") as tar:
        for member in tar:
            need(member.isfile() and member.name not in seen, "unique ordinary archive member")
            seen.add(member.name)
            data = tar.extractfile(member)
            if member.name == "complete-execution-manifest.json":
                need(data.read() == manifest_bytes, "complete embedded manifest")
                continue
            need(member.name in expected, "only declared complete members")
            row = expected[member.name]
            need(member.size == row["bytes"] and member.mode == row["mode"],
                 "every original length and permission mode")
            need(hashlib.file_digest(data, "sha256").hexdigest() == row["sha256"],
                 "every original member byte verified by decompression")
    need(seen == set(expected) | {"complete-execution-manifest.json"},
         "all original files survived the complete archive round trip")
    for row in rows:
        path = sources[row["path"]]
        need(identity(path) == identities[row["path"]] and digest(path) == row["sha256"],
             "original record bytes and physical identities unchanged after packing")
    os.rename(temporary, archive)
    receipt = dict(schema="heptatorch.logsigmoid.complete-execution-bundle.v3",
                   status="PASS_COMPLETE_ARCHIVE_ROUND_TRIP_ONLY",
                   archive=str(archive), bytes=archive.stat().st_size,
                   sha256=digest(archive), manifest=str(manifest_path),
                   manifest_sha256=digest(manifest_path),
                   original_files=len(rows), original_bytes=manifest["total_bytes"],
                   all_members_decompressed_and_verified=True,
                   original_files_rechecked=True, roots=list(ROOTS),
                   full_pytorch_rewrite_complete=False,
                   execution_qualification_created_by_archiving=False)
    (args.output / "complete-execution-bundle.json").write_bytes(encoded(receipt))
    print(json.dumps(receipt, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
