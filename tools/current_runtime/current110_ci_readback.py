#!/usr/bin/env python3
"""Emit complete, reversible report bytes from one independent current110 CI job."""
import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat

FILES = (
    "source/START.json", "source/OBSERVED_LIMITS.json", "source/CHILD.json",
    "source/REPORT.json", "source/child.stdout", "source/child.stderr",
    "toolchain/START.json", "toolchain/OBSERVED_LIMITS.json", "toolchain/CHILD.json",
    "toolchain/REPORT.json", "toolchain/child.stdout", "toolchain/child.stderr",
    "toolchain/build/build.json", "toolchain/build/custody.json",
    "toolchain/build/image16-source-admission.json", "toolchain/build/page-stack-source-admission.json",
    "native/START.json", "native/OBSERVED_LIMITS.json", "native/CHILD.json",
    "native/REPORT.json", "native/child.stdout", "native/child.stderr",
    "native/result/REPORT.json", "native/result/cold/build.json",
    "native/result/cold/manifest.json", "native/result/HANDOFF.json",
    "native/result/ORIGINAL65_PRODUCT_READBACK.json",
    "native/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",
    "native/result/COMPLETE_INPUT_READBACK.json",
    "restored/SOURCE_TRANSPLANT_REPORT.json",
    "restored/source82/tools/current_runtime/source/runtime.hepta",
    "source-blobs/SOURCE_CHECK.json", "source-blobs/SOURCE_BLOBS.json",
    "entry-tests.log", "supervisor-preflight.json",
    "native/result/COMPLETE110_INPUT_BINDING.json",
    "native/result/COMPLETE_EXECUTED_BUILDER_RELATION.json",
    "machine/START.json",
    "machine/OBSERVED_LIMITS.json",
    "machine/CHILD.json",
    "machine/REPORT.json",
    "machine/child.stdout",
    "machine/child.stderr",
    "machine/result/REQUEST.json",
    "machine/result/CANONICAL_SOURCE_INDEX.json",
    "machine/result/COMPLETE_CI65_ACTUAL_BINDING.json",
    "machine/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",
    "machine/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib",
    "machine/result/REPORT.json",
    "machine/result/HANDOFF.json",
    "machine-preflight.json",
    "transplant-tests.log",
)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def version(row):
    return (row.st_dev, row.st_ino, row.st_mode, row.st_nlink, row.st_size, row.st_mtime_ns, row.st_ctime_ns)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    root = Path(os.path.abspath(args.root))
    if any(path.is_symlink() for path in (root, *root.parents)):
        raise ValueError("symlink output root refused")
    observed, missing = [], []
    for name in FILES:
        path = root / name
        if any(item.is_symlink() for item in (path, *path.parents)):
            raise ValueError("symlink report refused: " + name)
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
        except FileNotFoundError:
            missing.append(name)
            continue
        with os.fdopen(fd, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode):
                raise ValueError("ordinary report file required")
            raw = stream.read()
            after = os.fstat(stream.fileno())
        if version(before) != version(after) or version(after) != version(path.lstat()) or len(raw) != before.st_size:
            raise ValueError("complete stable report read required")
        compressed = gzip.compress(raw, compresslevel=9, mtime=0)
        if gzip.decompress(compressed) != raw:
            raise ValueError("whole gzip inverse differs")
        row = {"schema": "heptatorch.current110.complete-ci-log-file.v1", "name": name,
               "file": pin(raw), "gzip": pin(compressed), "base64": base64.b64encode(compressed).decode(),
               "original_version": list(version(after)), "native_tools_executed_during_readback": False}
        print("CURRENT110_CI_FILE " + json.dumps(row, sort_keys=True), flush=True)
        observed.append({"name": name, "file": pin(raw), "gzip": pin(compressed)})
    print("CURRENT110_CI_READBACK " + json.dumps({"complete_files": observed, "missing_files": missing,
          "missing_files_are_not_passes": True, "runtime_qualified": False,
          "full_pytorch_rewrite_complete": False}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
