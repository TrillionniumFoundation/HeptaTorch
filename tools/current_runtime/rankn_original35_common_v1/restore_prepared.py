#!/usr/bin/env python3
"""Restore a fixed historical prepared archive into a new independent directory.

Every archive payload is copied and read back with its archive mode. Original
preparation-input bytes and modes are compared separately. No old source gate,
native program, compiler or Torch expression is executed.
"""
import argparse
from compression import zstd
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import time

ARCHIVE_SHA = "4de84e549aed1e247e5c08964ce597a4a577ce96aebb63f2dc9d1aa987541a24"
HEADER_SHA = "b5618fe2bb2de5f80e6757696a42dff7d086243328b7cad92ba32670cfa57e7f"
PREP_SHA = "49aa39492e107f571cf4b2577bd806c0cb50ee065703bb8da63b17328aabb93e"
OLD_ROOT = "/home/qq/heptatorch-work/20261212-d6378243294f/kernels-original35-v10/original35-prepared/"
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def need(ok, why):
    if not ok:
        raise ValueError("original35 prepared source recovery: " + why)


def fingerprint(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def hash_file(path):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode), "ordinary canonical file")
    digest = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        while raw := stream.read(1024 * 1024):
            count += len(raw)
            digest.update(raw)
    need(fingerprint(path.lstat()) == fingerprint(before) and count == before.st_size, "stable complete file")
    return dict(bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(before.st_mode))


def safe(name):
    p = PurePosixPath(name)
    need(p.parts and not p.is_absolute() and ".." not in p.parts and "." not in p.parts
         and "\\" not in name and str(p) == name and p.parts[0] == "original35-prepared",
         "bounded unique original archive name")
    return p


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def restore(args):
    archive = args.archive.absolute()
    header = args.header_inventory.absolute()
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "new ordinary isolated output")
    archive_identity = hash_file(archive)
    header_identity = hash_file(header)
    need(archive_identity["bytes"] == 1424676960 and archive_identity["sha256"] == ARCHIVE_SHA,
         "complete fixed compressed carrier")
    need(header_identity["bytes"] == 4558547 and header_identity["sha256"] == HEADER_SHA,
         "complete prior bounded header scan")
    before = fingerprint(archive.stat())
    expected = [json.loads(line) for line in header.read_bytes().splitlines()]
    need(len(expected) == 27146 and sum(row["size"] for row in expected) == 2453935520,
         "complete original header population")
    output.mkdir(parents=True, exist_ok=False)
    tree = output / "tree"
    tree.mkdir()
    started = time.monotonic()
    report = dict(schema="heptatorch.original35-current1888.prepared-payload-recovery.v1",
        status="RUNNING", archive=str(archive), archive_identity=archive_identity,
        header_identity=header_identity, output=str(output), historical_preparation_root=OLD_ROOT,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        historical_numerical_qualification_transferred=False, current1888_admitted=False,
        current1888_qualified=False, original_directories_modified=False)
    def save():
        temporary = output / "report.json.tmp"
        temporary.write_bytes(encoded(report))
        temporary.replace(output / "report.json")
    save()
    seen, directories, file_count, payload_bytes = set(), [], 0, 0
    inventory = output / "payload-inventory.jsonl"
    try:
        with inventory.open("xb") as log, zstd.ZstdFile(archive, "rb") as stream:
            with tarfile.open(fileobj=stream, mode="r|") as container:
                for index, member in enumerate(container):
                    path = safe(member.name)
                    need(member.name not in seen and index < len(expected), "one archive member per header slot")
                    seen.add(member.name)
                    actual = dict(name=member.name, size=member.size, mode=member.mode,
                                  type=member.type.decode("ascii"), linkname=member.linkname)
                    need(actual == expected[index], "entire header metadata and order unchanged")
                    need(member.mode & ~0o777 == 0 and not member.linkname, "ordinary bounded archive mode")
                    target = tree.joinpath(*path.parts)
                    if member.isdir():
                        target.mkdir(parents=True, exist_ok=True)
                        directories.append((target, member.mode))
                    else:
                        need(member.isfile(), "only regular files and directories")
                        target.parent.mkdir(parents=True, exist_ok=True)
                        digest, count = hashlib.sha256(), 0
                        with container.extractfile(member) as source, target.open("xb") as destination:
                            while raw := source.read(1024 * 1024):
                                destination.write(raw)
                                digest.update(raw)
                                count += len(raw)
                        need(count == member.size, "complete archived file payload")
                        target.chmod(member.mode)
                        row = dict(name=member.name, bytes=count, mode=member.mode, sha256=digest.hexdigest())
                        log.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())
                        file_count += 1
                        payload_bytes += count
            trailing = 0
            while raw := stream.read(1024 * 1024):
                need(not any(raw), "only standard zero tar padding after terminal blocks")
                trailing += len(raw)
        need(len(seen) == 27146 and file_count == 24606 and len(directories) == 2540
             and payload_bytes == 2453935520, "all original file/directory/payload counts")
        for path, mode in reversed(directories):
            path.chmod(mode)
        observed = set()
        readback_bytes = 0
        with inventory.open("rb") as lines:
            for line in lines:
                row = json.loads(line)
                target = tree.joinpath(*safe(row["name"]).parts)
                actual = hash_file(target)
                need(actual == {k: row[k] for k in ("bytes", "sha256", "mode")}, "full file byte/mode readback")
                observed.add(row["name"])
                readback_bytes += actual["bytes"]
        tree_files = {p.relative_to(tree).as_posix() for p in tree.rglob("*") if p.is_file()}
        need(tree_files == observed and readback_bytes == payload_bytes, "exact final file census")
        for path, mode in directories:
            need(path.is_dir() and not path.is_symlink() and stat.S_IMODE(path.stat().st_mode) == mode,
                 "all directory modes read back")
        prepared = tree / "original35-prepared/rankn-preparation.json"
        prepared_raw = prepared.read_bytes()
        need(len(prepared_raw) == 979197 and sha(prepared_raw) == PREP_SHA, "exact original V10 preparation")
        declaration = json.loads(prepared_raw)
        bindings = {}
        mismatches = []
        for original, pin in declaration["inputs"].items():
            if not original.startswith(OLD_ROOT):
                continue
            relative = original[len(OLD_ROOT):]
            p = tree / "original35-prepared" / relative
            actual = hash_file(p)
            need(actual["sha256"] == pin["sha256"] and actual["bytes"] == pin["bytes"],
                 "every historical prepared input byte: " + relative)
            bindings[original] = dict(path=str(p), original=pin, current=actual,
                original_bytes_match=True, original_mode_match=actual["mode"] == pin["mode"])
            if actual["mode"] != pin["mode"]:
                mismatches.append(dict(path=relative, original_mode=pin["mode"], archive_mode=actual["mode"]))
        need(len(bindings) == 574, "complete historical prepared-root input population")
        binding_file = output / "prepared-input-custody.json"
        binding_file.write_bytes(encoded(dict(schema="heptatorch.original35-current1888.prepared-input-location.v1",
            original_input_count=574, bindings=bindings, mode_mismatches=mismatches,
            all_original_bytes_match=True, all_original_modes_match=not mismatches,
            complete2996_input_custody_replayed=False, current1888_qualified=False)))
        need(fingerprint(archive.stat()) == before and hash_file(header) == header_identity,
             "complete source carriers unchanged throughout recovery")
        report.update(status="PASS_ARCHIVE_PAYLOAD_AND_ARCHIVE_MODE_READBACK_ONLY",
            files=file_count, directories=len(directories), members=len(seen),
            payload_bytes=payload_bytes, readback_bytes=readback_bytes, trailing_zero_tar_bytes=trailing,
            payload_inventory=hash_file(inventory), prepared_input_custody=hash_file(binding_file),
            historical_prepared_input_bytes_matched=574, original_mode_mismatches=mismatches,
            historical_prepared_input_modes_matched=574-len(mismatches),
            complete2996_input_custody_replayed=False, all12570_reference_custody_replayed=False,
            recovered_preparation_sha256=PREP_SHA, elapsed_seconds=time.monotonic()-started)
        save()
    except BaseException as exc:
        report.update(status="FAIL_ARCHIVE_PAYLOAD_RECOVERY", error=repr(exc), files_written=file_count,
                      payload_bytes_written=payload_bytes, elapsed_seconds=time.monotonic()-started)
        save()
        raise
    print(json.dumps({k: report[k] for k in ("status", "files", "directories", "payload_bytes",
        "historical_prepared_input_bytes_matched", "historical_prepared_input_modes_matched",
        "elapsed_seconds", "current1888_qualified")}, sort_keys=True))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--header-inventory", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    restore(p.parse_args())


if __name__ == "__main__":
    main()
