#!/usr/bin/env python3
"""Create physically separate fixed reference inputs before a fresh execution."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import stat
import sys
import types

CUSTODY_SHA = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
PROFILE_SHA = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
SOURCE = "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
IMAGE = "5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added"


def need(value, message):
    if not value:
        raise ValueError("physical reference preparation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(st):
    return tuple(getattr(st, key) for key in
        ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns"))


def identity(path, unique=False):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and (not unique or before.st_nlink == 1),
         "ordinary " + ("unique " if unique else "") + str(path))
    digest = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            count += len(block)
            digest.update(block)
    after = path.lstat()
    need(fingerprint(before) == fingerprint(after) and count == after.st_size,
         "complete stable file: " + str(path))
    return dict(bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(after.st_mode))


def copy_exact(source, destination, expected=None):
    before = identity(source)
    need(expected is None or before == expected, "fixed original source identity: " + str(source))
    destination.parent.mkdir(parents=True, exist_ok=True)
    need(not destination.exists(), "fresh physical destination: " + str(destination))
    with source.open("rb") as incoming, destination.open("xb") as outgoing:
        shutil.copyfileobj(incoming, outgoing, 1024 * 1024)
    destination.chmod(before["mode"])
    actual = identity(destination, True)
    need(actual == before and identity(source) == before, "full physical copy and original recheck")
    need((source.stat().st_dev, source.stat().st_ino) !=
         (destination.stat().st_dev, destination.stat().st_ino),
         "new independent inode, no hardlink")
    return dict(source_path=str(source), destination_path=str(destination), **actual,
                source_link_count=source.lstat().st_nlink, destination_link_count=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-repository", type=Path, required=True)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--expected-preparation-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and "torch" not in sys.modules, "isolated unoptimized CPython3.12 without Torch")
    source = args.source_repository.resolve(strict=True)
    prepared = args.prepared.resolve(strict=True)
    candidate = prepared / "candidate"
    need(source != candidate and not args.output.exists(), "separate fresh candidate and receipt")
    raw = (prepared / "preparation.json").read_bytes()
    need(sha(raw) == args.expected_preparation_sha256, "complete original source preparation")
    prep = json.loads(raw)
    need(prep["status"] == "PREPARED_ALL206_SOURCE_INVERSES_ONLY"
         and prep["source_sha256"] == SOURCE and prep["native_sha256"] == IMAGE
         and prep["original_files"] == prep["whole_file_inverse_files"] == 206,
         "fresh actual1009 and all206 original observer inverses")
    custody_path = source / "tests/pinned_reference_custody.py"
    raw = custody_path.read_bytes()
    need(sha(raw) == CUSTODY_SHA and
         (candidate / "tests/pinned_reference_custody.py").read_bytes() == raw,
         "unchanged original custodian in both source trees")
    custody = types.ModuleType("dtype_original_physical_custodian")
    custody.__file__ = str(custody_path)
    exec(compile(raw, str(custody_path), "exec", dont_inherit=True, optimize=0), custody.__dict__)
    records = []
    records.append(copy_exact(source / custody.WHEEL_ARCHIVE_PATH,
                              candidate / custody.WHEEL_ARCHIVE_PATH))
    anchor = custody.wheel_anchor(candidate)
    members = custody.immutable_members(anchor)
    need(len(members) == 12567 and sum(row["bytes"] for row in members.values()) == 751277549,
         "complete immutable official wheel denominator")
    for name, row in sorted(members.items()):
        expected = dict(bytes=row["bytes"], sha256=row["sha256"],
                        mode=custody.installed_mode(row))
        records.append(copy_exact(source / custody.INSTALLED_PATH / name,
                                  candidate / custody.INSTALLED_PATH / name, expected))
    for name in ("pytorch-install.json", "pytorch-reference-support-install.json"):
        records.append(copy_exact(source / "build" / name, candidate / "build" / name))
    # The original custodian rereads the actual installed distribution and
    # official wheel. Existing destination files prevent its optional hardlink
    # transport route. No original wheel, pip report or installed byte is edited.
    proof = custody.prepare_installed(candidate,
        wheel=candidate / custody.WHEEL_ARCHIVE_PATH,
        snapshot_pool=candidate / custody.INSTALLED_PATH)
    need(proof["installed_members"] == 12567 and proof["installed_bytes"] == 751277549
         and proof["Torch_executed"] is False and proof["native_executed"] is False,
         "all original independent installed-member predicates")
    for row in records:
        expected = {key:row[key] for key in ("bytes", "sha256", "mode")}
        need(identity(Path(row["destination_path"]), True) == expected
             and identity(Path(row["source_path"])) == expected,
             "every source and unique destination remains byte-for-byte exact")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "preparation must not import Torch")
    need(custody_path.read_bytes() == raw and
         (candidate / "tests/pinned_reference_custody.py").read_bytes() == raw,
         "unchanged complete original custodian")
    result = dict(schema="heptatorch.successor.unique-reference-preparation.v1",
        status="PREPARED_COMPLETE_UNIQUE_FIXED_REFERENCE_INPUTS_ONLY",
        source_repository=str(source), candidate=str(candidate),
        predecessor_preparation_sha256=args.expected_preparation_sha256,
        actual_source_sha256=SOURCE, actual_native_sha256=IMAGE,
        preparation_script_sha256=sha(Path(__file__).read_bytes()),
        original_custody_sha256=CUSTODY_SHA, original_prepare_installed=proof,
        files=len(records), bytes=sum(row["bytes"] for row in records), physical_copies=records,
        all_destination_link_counts_one=True, all_source_bytes_and_modes_unchanged=True,
        all_destination_bytes_and_modes_equal_original=True, historical_reference_rewritten=False,
        original_unique_evidence_assertions_changed=False, native_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key:result[key] for key in ("status", "files", "bytes")}), flush=True)


if __name__ == "__main__":
    main()
