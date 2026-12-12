#!/usr/bin/env python3
"""Recover missing fixed predecessor files from their retained native archive.

Only bytes matching the original complete1786-input receipt are accepted.
The archive and every recovered file receive independent physical copies.
No historical input, expected digest, mode or numerical predicate is modified.
"""
import argparse
import hashlib
import json
from pathlib import Path
import os
import stat
import subprocess
import tarfile

PHYSICAL = "78786afa517318bcdee3379518eeeaef13a84e3ab3d13be84973262d03019388"
ADMISSION = "e47e8c5679d4ad7d18ddc86fece0eb71b6602de41affe5bb1def57a3456bdad3"


def need(ok, message):
    if not ok:
        raise ValueError("fixed predecessor archive recovery: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def signature(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mode, info.st_mtime_ns, info.st_ctime_ns)


def inspect(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and path.is_absolute() and path.resolve(strict=True) == path,
         "canonical regular source")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    need(signature(path.lstat()) == signature(before), "complete source remained unchanged")
    return dict(bytes=before.st_size, sha256=digest.hexdigest(), mode=before.st_mode & 0o777)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("snapshot", "archive", "old-prefix", "zstd"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    root, archive, zstd = (path.resolve(strict=True) for path in (args.snapshot, args.archive, args.zstd))
    old_prefix = args.old_prefix.absolute()
    snapshot_raw = (root / "snapshot.json").read_bytes()
    snapshot = json.loads(snapshot_raw)
    need(snapshot["status"] == "INCOMPLETE_EXACT_COPIES" and snapshot["required"] == 1786,
         "explicit incomplete predecessor snapshot")
    physical_path = root / "receipts/two-cold-admission.json"
    admission_path = root / "receipts/original35-source-admission.json"
    physical_raw, admission_raw = physical_path.read_bytes(), admission_path.read_bytes()
    need(sha(physical_raw) == PHYSICAL and sha(admission_raw) == ADMISSION, "entire immutable original receipts")
    original = json.loads(physical_raw)["inputs"]
    need(len(original) == 1786 and set(snapshot["rows"]) | {row["path"] for row in snapshot["missing"]} == set(original),
         "complete unchanged original input population")
    missing = {row["path"]: row["expected"] for row in snapshot["missing"]}
    need(len(missing) == 51 and all(Path(path).is_relative_to(old_prefix) for path in missing),
         "exactly the documented51 archived original76 inputs")
    need(all(row == original[path] for path, row in missing.items()), "all original missing-file expectations unchanged")
    archive_before = archive.lstat()
    need(stat.S_ISREG(archive_before.st_mode), "regular retained native archive")
    frozen_dir = root / "archives"
    frozen_dir.mkdir()
    frozen = frozen_dir / "native-chain.tar.zst"
    digest, total = hashlib.sha256(), 0
    with archive.open("rb") as source, frozen.open("xb") as target:
        for chunk in iter(lambda: source.read(1 << 20), b""):
            digest.update(chunk)
            target.write(chunk)
            total += len(chunk)
    frozen.chmod(archive_before.st_mode & 0o777)
    need(signature(archive.lstat()) == signature(archive_before) and total == archive_before.st_size,
         "complete original archive unchanged while copied")
    observed = inspect(frozen)
    need(observed["bytes"] == total and observed["sha256"] == digest.hexdigest()
         and frozen.stat().st_nlink == 1
         and (frozen.stat().st_dev, frozen.stat().st_ino) != (archive_before.st_dev, archive_before.st_ino),
         "independent complete archive readback")
    names = {}
    for old in missing:
        tail = str(Path(old).relative_to(old_prefix))
        for name in (tail, old_prefix.name + "/" + tail, "./" + tail, "./" + old_prefix.name + "/" + tail):
            need(name not in names, "unambiguous archive-member mapping")
            names[name] = old
    recovered, headers = {}, 0
    with (root / "archive-reader.stderr").open("xb") as stderr:
        process = subprocess.Popen([str(zstd), "--decompress", "--stdout", str(frozen)], stdout=subprocess.PIPE, stderr=stderr)
        need(process.stdout is not None, "actual decompressor stdout")
        try:
            with tarfile.open(fileobj=process.stdout, mode="r|") as tar:
                for member in tar:
                    headers += 1
                    if member.name not in names:
                        continue
                    old = names[member.name]
                    need(old not in recovered, "one original input has one archive member")
                    want = missing[old]
                    need(member.isfile() and member.size == want["bytes"] and member.mode & 0o777 == want["mode"],
                         "original complete regular archive member and mode")
                    handle = tar.extractfile(member)
                    need(handle is not None, "complete archive payload")
                    raw = handle.read()
                    need(len(raw) == want["bytes"] and sha(raw) == want["sha256"], "every recovered byte equals original identity")
                    destination = root / "files" / sha(old.encode())
                    with destination.open("xb") as target:
                        target.write(raw)
                    destination.chmod(want["mode"])
                    need(inspect(destination) == want and destination.stat().st_nlink == 1,
                         "independent complete recovered-file readback")
                    recovered[old] = dict(destination_path=str(destination), source_path=str(frozen),
                        archive_member=member.name, bytes=len(raw), sha256=sha(raw), mode=want["mode"],
                        original_location_used=False, independent_file_identity=True)
            for _ in iter(lambda: process.stdout.read(1 << 20), b""):
                pass
            need(process.wait(timeout=60) == 0, "actual archive decompressor clean exit")
        finally:
            process.stdout.close()
            if process.poll() is None:
                process.kill()
                process.wait()
    need((root / "archive-reader.stderr").read_bytes() == b"", "clean complete archive reader stderr")
    need(set(recovered) == set(missing), "all51 original files physically recovered")
    rows = dict(snapshot["rows"], **recovered)
    need(set(rows) == set(original), "all1786 original physical obligations retained")
    physical_ids = set()
    for old, row in rows.items():
        path = Path(row["destination_path"])
        need(inspect(path) == original[old] and path.stat().st_nlink == 1, "every copied original byte and mode rechecked")
        key = path.stat().st_dev, path.stat().st_ino
        need(key not in physical_ids, "all1786 destinations are independently owned files")
        physical_ids.add(key)
    need(inspect(frozen) == observed, "complete protected archive remained stable")
    report = dict(snapshot, status="PASS_ALL_EXACT_COPIES", copied=1786, rows=rows, missing=[],
        physical_report_path=str(physical_path), admission_report_path=str(admission_path),
        physical_report_sha256=PHYSICAL, admission_report_sha256=ADMISSION,
        input_bytes=sum(row["bytes"] for row in rows.values()), all_original_bytes_and_modes_rechecked=True,
        every_destination_unique=True, original_paths_modified=False,
        archive_recovery=dict(original_path=str(archive), independent_copy=str(frozen), **observed,
            recovered_files=51, archive_headers_examined=headers, initial_snapshot_sha256=sha(snapshot_raw),
            recovery_script_sha256=sha(Path(__file__).read_bytes()), decompressor=inspect(zstd)),
        native_executed=False, numerical_qualification_transferred=False)
    output = root / "complete-snapshot.json"
    with output.open("x") as handle:
        handle.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], files=1786, recovered=51, input_bytes=report["input_bytes"],
                         report=str(output), report_sha256=sha(output.read_bytes())), sort_keys=True))


if __name__ == "__main__":
    main()
