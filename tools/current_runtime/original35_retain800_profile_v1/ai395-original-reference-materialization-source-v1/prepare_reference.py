#!/usr/bin/env python3
"""Materialize unchanged strict reference inputs through the frozen custodian."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import sys
import types

CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-repository", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--oracle-lock", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
            and "torch" not in sys.modules):
        raise ValueError("isolated unoptimized bytecode-free preparation without Torch")
    source = args.source_repository.resolve(strict=True)
    candidate = args.candidate.resolve(strict=True)
    if source == candidate:
        raise ValueError("separate actual observer candidate")
    path = source / "tests/pinned_reference_custody.py"
    raw = path.read_bytes()
    if sha(raw) != CUSTODY or (candidate / "tests/pinned_reference_custody.py").read_bytes() != raw:
        raise ValueError("complete unchanged original reference custodian in both source trees")
    custody = types.ModuleType("successor_original_reference_materialization")
    custody.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), custody.__dict__)
    with args.oracle_lock.open("a+b") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        reports = {}
        for name in ("pytorch-install.json", "pytorch-reference-support-install.json"):
            before, record = custody.stable_bytes(source / "build" / name)
            destination = candidate / "build" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                current, _ = custody.stable_bytes(destination)
                if current != before:
                    raise ValueError("existing original pip report differs")
            else:
                with destination.open("xb") as stream:
                    stream.write(before)
            after, _ = custody.stable_bytes(source / "build" / name)
            if before != after:
                raise ValueError("original pip report changed during materialization")
            reports[name] = dict(bytes=len(before), sha256=sha(before), original_path=record["path"])
        proof = custody.prepare_installed(
            candidate, wheel=source / custody.WHEEL_ARCHIVE_PATH,
            snapshot_pool=source / custody.INSTALLED_PATH)
        if (proof["installed_members"], proof["installed_bytes"]) != (12567, 751277549):
            raise ValueError("every original immutable installed member is mandatory")
        if proof["Torch_executed"] is not False or proof["native_executed"] is not False:
            raise ValueError("reference materialization grants no execution result")
        if any(name == "torch" or name.startswith("torch.") for name in sys.modules):
            raise ValueError("preparation imported Torch")
        if path.read_bytes() != raw or (candidate / "tests/pinned_reference_custody.py").read_bytes() != raw:
            raise ValueError("original custodian source changed")
    report = dict(schema="heptatorch.successor.original-reference-materialization.v1",
        status="PREPARED_ALL_FIXED_REFERENCE_INPUTS_ONLY", source_repository=str(source),
        candidate=str(candidate), custody_sha256=CUSTODY, original_pip_reports=reports,
        original_prepare_installed=proof, shared_snapshot_pool=str(source / custody.INSTALLED_PATH),
        numerical_qualification_transferred=False, Torch_executed=False, native_executed=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps(dict(status=report["status"], installed_members=12567,
                         installed_bytes=751277549), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
