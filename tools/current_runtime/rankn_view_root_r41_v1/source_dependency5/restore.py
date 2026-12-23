#!/usr/bin/env python3
"""Restore only the fixed original wheel dependency for five original profiles."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
import sys
import traceback

INPUTS_SHA256 = "57b53d9c5326f238e0c6a27381fd33dd2e7066e590ce41fe30a8db7bccc1c9ea"
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW


def require(condition, message):
    if not condition:
        raise ValueError(message)


def physical9(value):
    return [value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
            value.st_uid, value.st_gid, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns]


def absolute(path):
    value = Path(path)
    require(value.is_absolute() and ".." not in value.parts,
            "absolute path without parent traversal required")
    return value


def directory(path, create=False):
    """Walk each parent with O_NOFOLLOW; keep the chosen directory descriptor."""
    path = absolute(path)
    current = os.open("/", DIR_FLAGS)
    try:
        for part in path.parts[1:]:
            try:
                next_fd = os.open(part, DIR_FLAGS, dir_fd=current)
            except FileNotFoundError:
                if not create:
                    raise
                os.mkdir(part, 0o755, dir_fd=current)
                next_fd = os.open(part, DIR_FLAGS, dir_fd=current)
            os.close(current)
            current = next_fd
        return current
    except BaseException:
        os.close(current)
        raise


def record(path, expected=None, capture=False):
    path = absolute(path)
    parent = directory(path.parent)
    fd = None
    try:
        fd = os.open(path.name, FILE_FLAGS, dir_fd=parent)
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
                "one regular file with one link required: " + str(path))
        named = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        require(physical9(named) == physical9(before), "file identity at open")
        digest = hashlib.sha256()
        chunks = [] if capture else None
        size = 0
        while True:
            chunk = os.read(fd, 1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)
            if capture:
                chunks.append(chunk)
        after = os.fstat(fd)
        named_after = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        require(physical9(before) == physical9(after) == physical9(named_after),
                "input changed during read: " + str(path))
        value = dict(path=str(path), bytes=size, sha256=digest.hexdigest(),
                     physical9=physical9(after))
        require(size == after.st_size, "complete file read")
        if expected is not None:
            require(value["bytes"] == expected["bytes"]
                    and value["sha256"] == expected["sha256"],
                    "fixed original bytes required: " + str(path))
        return value, b"".join(chunks) if capture else None
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def write_new(path, data):
    path = absolute(path)
    parent = directory(path.parent)
    fd = None
    try:
        fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o644, dir_fd=parent)
        with os.fdopen(fd, "wb", closefd=True) as stream:
            fd = None
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.fsync(parent)
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def copy_exclusive(source, destination, source_before, expected):
    source_parent = directory(source.parent)
    destination_parent = directory(destination.parent, create=True)
    source_fd = stage_fd = None
    stage_name = ".original-wheel-" + secrets.token_hex(12) + ".pending"
    stage_created = False
    try:
        source_fd = os.open(source.name, FILE_FLAGS, dir_fd=source_parent)
        require(physical9(os.fstat(source_fd)) == source_before["physical9"],
                "same wheel identity before copy")
        stage_fd = os.open(stage_name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                           0o600, dir_fd=destination_parent)
        stage_created = True
        digest = hashlib.sha256()
        size = 0
        with os.fdopen(stage_fd, "wb", closefd=True) as stream:
            stage_fd = None
            while True:
                chunk = os.read(source_fd, 1024 * 1024)
                if not chunk:
                    break
                digest.update(chunk)
                size += len(chunk)
                stream.write(chunk)
            stream.flush()
            os.fsync(stream.fileno())
        require(size == expected["bytes"] and digest.hexdigest() == expected["sha256"],
                "complete original wheel copied")
        require(physical9(os.fstat(source_fd)) == source_before["physical9"]
                == physical9(os.stat(source.name, dir_fd=source_parent,
                                     follow_symlinks=False)),
                "source wheel unchanged while copying")
        stage_record, _ = record(destination.parent / stage_name, expected)
        require(stage_record["physical9"][3] == 1, "independent staging file")
        # link() provides an atomic no-overwrite publication. The private staging
        # name is immediately removed; the final file has one link and does not
        # share the source inode.
        os.link(stage_name, destination.name,
                src_dir_fd=destination_parent, dst_dir_fd=destination_parent,
                follow_symlinks=False)
        os.unlink(stage_name, dir_fd=destination_parent)
        stage_created = False
        os.fsync(destination_parent)
        installed, _ = record(destination, expected)
        require(installed["physical9"][3] == 1
                and installed["physical9"][:2] != source_before["physical9"][:2],
                "independent final wheel file")
        return installed
    finally:
        if source_fd is not None:
            os.close(source_fd)
        if stage_fd is not None:
            os.close(stage_fd)
        if stage_created:
            os.unlink(stage_name, dir_fd=destination_parent)
        os.close(source_parent)
        os.close(destination_parent)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True,
                        help="original source33 consumer, not a replacement observer tree")
    parser.add_argument("--wheel", required=True, help="the fixed original official wheel")
    parser.add_argument("--output", required=True, help="new evidence directory")
    args = parser.parse_args()
    repository = absolute(args.repository)
    source = absolute(args.wheel)
    output = absolute(args.output)
    parent = directory(output.parent, create=True)
    try:
        os.mkdir(output.name, 0o755, dir_fd=parent)
    finally:
        os.close(parent)
    report = dict(schema="heptatorch.original-source33.dependency5.restore.v1",
                  repository=str(repository), source=str(source), output=str(output),
                  argv=list(sys.orig_argv), profiles_qualified=False,
                  source_admission_qualified=False, default_promotion_qualified=False,
                  installation_performed=False, observers_or_expectations_changed=False)
    try:
        here = Path(__file__).absolute()
        script_before, _ = record(here)
        inputs_path = here.with_name("INPUTS.json")
        inputs_before, inputs_raw = record(inputs_path, capture=True)
        require(inputs_before["sha256"] == INPUTS_SHA256, "fixed restoration input manifest")
        inputs = json.loads(inputs_raw)
        require(inputs["schema"] == "heptatorch.original-source33.dependency5.inputs.v1",
                "restoration manifest schema")
        originals_before = {relative: record(repository / relative, pin)[0]
                            for relative, pin in inputs["files"].items()}
        anchor_raw = record(repository / "compatibility/pytorch-official-wheel-members.json",
                            inputs["files"]["compatibility/pytorch-official-wheel-members.json"],
                            capture=True)[1]
        anchor = json.loads(anchor_raw)
        wheel = inputs["wheel"]
        require(anchor["schema"] == "heptatorch.pinned-pytorch-wheel-members.v1"
                and anchor["wheel"]["bytes"] == wheel["bytes"]
                and anchor["wheel"]["sha256"] == wheel["sha256"]
                and anchor["member_count"] == len(anchor["members"]) == 13337
                and anchor["file_count"] == 12568 and anchor["directory_count"] == 769
                and len(anchor["shared_libraries"]) == 12, "unchanged complete wheel anchor")
        source_before, _ = record(source, wheel)
        destination = repository / wheel["path"]
        try:
            destination_before, _ = record(destination, wheel)
        except FileNotFoundError:
            # Includes the original defect: repository/build does not exist.
            destination_before = None
        if destination_before is None:
            destination_after = copy_exclusive(source, destination, source_before, wheel)
            mode = "restored_missing_dependency"
        else:
            destination_after, _ = record(destination, wheel)
            require(destination_after == destination_before,
                    "existing wheel preserved byte-for-byte and physically")
            mode = "verified_existing_dependency"
        source_after, _ = record(source, wheel)
        originals_after = {relative: record(repository / relative, pin)[0]
                           for relative, pin in inputs["files"].items()}
        script_after, _ = record(here)
        inputs_after, _ = record(inputs_path)
        require(source_after == source_before and originals_after == originals_before
                and script_after == script_before and inputs_after == inputs_before,
                "all original inputs and restoration implementation unchanged")
        report.update(status="PASS_ORIGINAL_DEPENDENCIES_ONLY", mode=mode,
                      destination=str(destination), wheel=wheel,
                      source_before=source_before, source_after=source_after,
                      destination_before=destination_before, destination_after=destination_after,
                      original_inputs_before=originals_before,
                      original_inputs_after=originals_after, implementation=script_after,
                      input_manifest=inputs_after, all_inputs_unchanged=True,
                      original_profiles=inputs["profiles"],
                      required_next_step="Run every unchanged source33 gate; keep all remaining failures.")
        code = 0
    except Exception:
        report.update(status="FAIL_ORIGINAL_DEPENDENCY_RESTORATION",
                      error=traceback.format_exc())
        code = 2
    write_new(output / "report.json", json_bytes(report))
    print(json.dumps({key: report[key] for key in
                      ("status", "profiles_qualified", "source_admission_qualified",
                       "default_promotion_qualified")}), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
