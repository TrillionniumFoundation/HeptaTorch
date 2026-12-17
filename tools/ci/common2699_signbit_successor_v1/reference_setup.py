#!/usr/bin/env python3
"""Prepare the original strict reference paths without changing any oracle predicate."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(value, label):
    if not value:
        raise ValueError(label)


def identity(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete reference input")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_mode, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
         (after.st_dev, after.st_ino, after.st_mode, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
         "complete reference input stable while hashing")
    return dict(bytes=after.st_size, sha256=digest, mode=stat.S_IMODE(after.st_mode))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--phase", choices=("initialize", "installed"), required=True)
    parser.add_argument("--official-wheel", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    need(__debug__ and sys.flags.dont_write_bytecode, "original assertions and no bytecode")
    lock_path = ROOT / "compatibility/pytorch-oracle-lock.json"
    lock = json.loads(lock_path.read_bytes())["oracle"]
    wheel = a.official_wheel.resolve(strict=True)
    wheel_before = identity(wheel)
    need(wheel_before["sha256"] == lock["wheel"]["sha256"], "whole exact original official wheel")
    target = ROOT / "build/pytorch-reference-wheel.whl"
    install = ROOT / "build/pytorch-install.json"
    installed = ROOT / "build/pytorch-reference-installed"
    support = ROOT / "build/pytorch-reference-support-install.json"
    requirements = ROOT / "compatibility/pytorch-reference-requirements.txt"
    need(identity(requirements)["sha256"] == "cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89",
         "entire original fixed NumPy URL and hash requirement")
    report = dict(schema="heptatorch.common2699.signbit97.original-reference-preparation.v1",
                  phase=a.phase, native_executed=False, Torch_executed=False,
                  original_oracle_predicates_modified=False, wheel=wheel_before)
    if a.phase == "initialize":
        need(not any(p.exists() or p.is_symlink() for p in (target, install, support, installed)),
             "fresh original reference destinations, never overwrite an existing reference")
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(wheel, target)
        except OSError:
            shutil.copy2(wheel, target)
        need(identity(target) == wheel_before and identity(wheel) == wheel_before, "same complete official bytes and mode")
        report["status"] = "PASS_FRESH_ORIGINAL_REFERENCE_LOCATIONS"
    else:
        need(identity(target) == wheel_before and install.is_file() and support.is_file() and not installed.exists(),
             "fresh URL installation precedes the whole immutable snapshot")
        original = ROOT / "tests/pinned_reference_custody.py"
        native_lock = json.loads((ROOT / "tests/common2699_signbit_successor_v1/original-inputs.json").read_bytes())
        need(identity(original)["sha256"] == native_lock["files"]["tests/pinned_reference_custody.py"]["sha256"],
             "the exact original eleven-check custody implementation")
        spec = importlib.util.spec_from_file_location("signbit97_original_strict_snapshot_preparation", original)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        report["complete_original_preparation"] = module.prepare_installed(ROOT, wheel=wheel)
        report["complete_original_pip_report"] = identity(install)
        report["complete_original_numpy_pip_report"] = identity(support)
        report["complete_original_numpy_requirements"] = identity(requirements)
        report["actual_reference_python"] = dict(path=str(Path(sys.executable).resolve()), **identity(Path(sys.executable).resolve()))
        report["status"] = "PASS_COMPLETE_ORIGINAL_INSTALLED_SNAPSHOT"
    need(identity(wheel) == wheel_before and identity(target) == wheel_before, "original official archive unchanged")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "phase", "native_executed", "Torch_executed")}))


if __name__ == "__main__":
    main()
