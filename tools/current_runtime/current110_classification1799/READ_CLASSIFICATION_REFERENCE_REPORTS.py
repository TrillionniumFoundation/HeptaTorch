#!/usr/bin/env python3
"""Preserve complete selected CI reports and emit lossless hashed log envelopes."""
import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat

FILES = [
    "START.json",
    "REPORT.json",
    "launcher-source-bank/EXECUTION_ARGS.json",
    "launcher-source-bank/PROCESS.json",
    "launcher-source-bank/stdout",
    "launcher-source-bank/stderr",
    "launcher-namespace/EXECUTION_ARGS.json",
    "launcher-namespace/PROCESS.json",
    "launcher-namespace/stdout",
    "launcher-namespace/stderr",
    "launcher-official-python/EXECUTION_ARGS.json",
    "launcher-official-python/PROCESS.json",
    "launcher-official-python/stdout",
    "launcher-official-python/stderr",
    "launcher-environment-binding/EXECUTION_ARGS.json",
    "launcher-environment-binding/PROCESS.json",
    "launcher-environment-binding/stdout",
    "launcher-environment-binding/stderr",
    "launcher-environment/EXECUTION_ARGS.json",
    "launcher-environment/PROCESS.json",
    "launcher-environment/stdout",
    "launcher-environment/stderr",
    "source-bank/START.json",
    "source-bank/REPORT.json",
    "source-bank/SOURCE_BANK_HANDOFF.json",
    "namespace/START.json",
    "namespace/REPORT.json",
    "namespace/FIXED_PLAN.json",
    "namespace/COMPLETE_NAMESPACE_RELATIONS.json",
    "namespace/COMPLETE_CONTROL_REPLAY.json",
    "official-python/START.json",
    "official-python/REPORT.json",
    "official-python/COMPLETE_OFFICIAL_SOURCE_MEMBERS.json.zlib",
    "official-python/observation/START.json",
    "official-python/observation/REPORT.json",
    "official-python/observation/OBSERVED_PYTHON_INPUTS.json",
    "official-python/observation/COMPLETE_PREFIX_BEFORE.json.zlib",
    "official-python/observation/COMPLETE_PREFIX_AFTER.json.zlib",
    "environment-binding/START.json",
    "environment-binding/REPORT.json",
    "environment-binding/ENVIRONMENT_CONTROLLER.py",
    "environment-binding/STDLIB_ONLY_SMOKE.py",
    "environment-binding/FIXED.json",
    "environment-binding/REQUEST.json",
    "environment-binding/EXECUTION_ARGS.json",
    "environment-binding/COMPLETE_CONTROLLER_INVERSE.json",
    "environment-binding/COMPLETE_SMOKE_INVERSE.json",
    "environment-binding/PREPARATION_RELATION.json",
    "environment-stage/START.json",
    "environment-stage/OBSERVED_LIMITS.json",
    "environment-stage/COMPLETE_PREPARATION_REPLAY.json",
    "environment-stage/CHILD.json",
    "environment-stage/child.stdout",
    "environment-stage/child.stderr",
    "environment-stage/REPORT.json",
    "environment/CONTROLLER.py",
    "environment/REQUEST.raw.json",
    "environment/STDLIB_ONLY_SMOKE.py",
    "environment/REPORT.json",
    "environment/FAILURE.json",
    "environment/fresh-pip-install.json",
    "environment/COMPLETE_ENVIRONMENT_PROOF.json.zlib",
    "environment/pip_install.PROCESS.json",
    "environment/pip_install.stdout",
    "environment/pip_install.stderr",
    "environment/stdlib_smoke.PROCESS.json",
    "environment/stdlib_smoke.stdout",
    "environment/stdlib_smoke.stderr",
    "environment/stdlib-smoke/REPORT.json",
    "environment/stdlib-smoke/LOADED_MODULE_FILES.json",
    "environment/stdlib-smoke/MAPPED_FILES.json",
    "environment/stdlib-smoke/process.maps",
    "official-python/processes/configure/PROCESS.json",
    "official-python/processes/configure/stdout",
    "official-python/processes/configure/stderr",
    "official-python/processes/build/PROCESS.json",
    "official-python/processes/build/stdout",
    "official-python/processes/build/stderr",
    "official-python/processes/install/PROCESS.json",
    "official-python/processes/install/stdout",
    "official-python/processes/install/stderr",
    "official-python/processes/observe/PROCESS.json",
    "official-python/processes/observe/stdout",
    "official-python/processes/observe/stderr"
]
MAX_FILE = 67108864
MAX_TOTAL = 268435456
SOURCE_ARCHIVE = ("official-python/Python-3.12.16.tar.xz", 20839652,
                  "b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def version(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def clean(path):
    value = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (value, *value.parents)), "ordinary physical report path")
    return value


def read(path):
    path = clean(path)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, "rb") as stream:
        a = os.fstat(stream.fileno())
        need(stat.S_ISREG(a.st_mode) and 0 <= a.st_size <= MAX_FILE, "bounded ordinary complete report")
        raw = stream.read(MAX_FILE + 1)
        b = os.fstat(stream.fileno())
    need(version(a) == version(b) == version(path.lstat()) and len(raw) == a.st_size,
         "whole report bytes and physical version remained unchanged")
    return raw, list(version(b))


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "whole evidence copy readback")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--streams", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--references", type=Path)
    args = parser.parse_args()
    root, streams, evidence = map(clean, (args.root, args.streams, args.evidence))
    need(not evidence.exists() and evidence.parent.is_dir()
         and root != evidence and root not in evidence.parents and evidence not in root.parents,
         "fresh separate evidence directory")
    evidence.mkdir(mode=0o700)
    paths = [(name, root / name, True) for name in FILES]
    for folder in ("environment/fixed-inputs",):
        directory = clean(root / folder)
        if directory.is_dir():
            for path in sorted(directory.rglob("*")):
                clean(path)
                if path.is_dir():
                    continue
                paths.append((path.relative_to(root).as_posix(), path, True))
    stream_names = ("stdout", "stderr", "build-dependencies.stdout", "build-dependencies.stderr",
                    "build-dependencies/update.stdout", "build-dependencies/update.stderr",
                    "build-dependencies/install.stdout", "build-dependencies/install.stderr",
                    "build-dependencies/actual-packages.tsv", "prefix-regression.stdout",
                    "prefix-regression.stderr", "prefix-regression-report.json",
                    "reference-regression.stdout", "reference-regression.stderr",
                    "reference-regression-report.json", "references.stdout", "references.stderr",
                    "classification1799-regression.stdout", "classification1799-regression.stderr",
                    "classification1799-regression-report.json", "classification1799-readback-report.json",
                    "classification1799.stdout", "classification1799.stderr")
    paths.extend(("pipeline-streams/" + name, streams / name, True) for name in stream_names)
    paths.append((SOURCE_ARCHIVE[0], root / SOURCE_ARCHIVE[0], False))
    need(len(paths) <= 2048, "original environment evidence inventory bound")
    reference_count = 0
    if args.references is not None:
        references = clean(args.references)
        need(all(references != other and references not in other.parents and other not in references.parents
                 for other in (root, streams, evidence)), "separate original reference output tree")
        if references.exists():
            need(references.is_dir(), "ordinary complete reference directory")
            for path in sorted(references.rglob("*")):
                clean(path)
                if path.is_dir():
                    continue
                paths.append(("references/" + path.relative_to(references).as_posix(), path, True))
                reference_count += 1
                need(reference_count <= 8192, "bounded complete reference evidence inventory")
        else:
            paths.extend(("references/" + name, references / name, True) for name in ("START.json", "REPORT.json"))
    need(len(paths) <= 10240 and len({name for name, _, _ in paths}) == len(paths),
         "bounded unique complete evidence inventory")
    complete, missing, total = [], [], 0
    for name, path, emit in paths:
        relative = PurePosixPath(name)
        need(str(relative) == name and not relative.is_absolute() and ".." not in relative.parts,
             "canonical evidence member name")
        result = read(path)
        if result is None:
            missing.append(name)
            continue
        raw, observed_version = result
        total += len(raw)
        need(total <= MAX_TOTAL, "complete evidence total exceeds bound")
        if name == SOURCE_ARCHIVE[0]:
            need((len(raw), pin(raw)["sha256"]) == SOURCE_ARCHIVE[1:], "original official source archive")
        save(evidence / name, raw)
        row = {"schema": "heptatorch.reference.complete-ci-log-file.v1",
               "name": name, "file": pin(raw), "original_version": observed_version,
               "copied_complete_bytes": True, "log_envelope_emitted": emit}
        if emit:
            packed = gzip.compress(raw, compresslevel=9, mtime=0)
            need(gzip.decompress(packed) == raw, "entire report compression inverse")
            row["gzip"] = pin(packed)
            print("CURRENT110_REFERENCE_FILE " + json.dumps(
                {**row, "base64": base64.b64encode(packed).decode("ascii")}, sort_keys=True), flush=True)
        complete.append(row)
    report = {"schema": "heptatorch.reference.complete-ci-readback.v1",
              "complete_files": complete, "missing_files": missing,
              "missing_reports_are_not_passes": True, "complete_bytes_copied": total,
              "complete_reference_root_requested": args.references is not None,
              "complete_reference_files_copied": reference_count,
              "original_environment_inventory_bound": 2048,
              "additional_reference_inventory_bound": 8192,
              "installed_Python_and_Torch_trees_transferred": False,
              "original_wheel_archives_transferred": False,
              "installation_identity_basis": "actual complete controller reads and preserved proofs",
              "native_qualification": None, "reference_qualification": None,
              "full_pytorch_rewrite_complete": False}
    save(evidence / "READBACK.json", (json.dumps(report, sort_keys=True, indent=2) + "\n").encode())
    print("CURRENT110_REFERENCE_READBACK " + json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
