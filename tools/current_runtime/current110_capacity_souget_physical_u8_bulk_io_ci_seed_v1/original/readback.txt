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
    "original3043-tests.log",
    "original3043-matching/START.json",
    "original3043-matching/OBSERVED_LIMITS.json",
    "original3043-matching/CHILD.json",
    "original3043-matching/REPORT.json",
    "original3043-matching/child.stdout",
    "original3043-matching/child.stderr",
    "original3043-matching/result/REQUEST.json",
    "original3043-matching/result/REPORT.json",
    "original3043-matching/result/HANDOFF.json",
    "original3043-matching/result/WORKER_REQUEST.json",
    "original3043-matching/result/WORKER_PROCESS.json",
    "original3043-matching/result/WORKER_DESCENDANT_CUSTODY.json",
    "original3043-matching/result/worker.stdout",
    "original3043-matching/result/worker.stderr",
    "original3043-matching/result/COMPLETE_CI_ADMISSION.json",
    "original3043-matching/result/SOURCE_LOCK.json",
    "original3043-matching/result/ACTUAL_LOCK.json",
    "original3043-matching/result/ORIGINAL_REFERENCE_MAPPING.json",
    "original3043-matching/result/WHOLE_WORKER_FORWARD_INVERSE.json",
    "original3043-matching/result/COMPLETE_COMPARISON.json",
    "original3043-matching/result/COMPLETE_OUTPUT_INVENTORY.json",
    "original3043-matching/result/FAILURE_OUTPUT_INVENTORY.json",
    "original3043-matching/result/actual/REQUEST.raw.json",
    "original3043-matching/result/actual/CI_EXECUTION_BINDING.json",
    "original3043-matching/result/actual/ORIGINAL_FUNCTION_CUSTODY.json",
    "original3043-matching/result/actual/REPORT.json",
    "original3043-matching/result/actual/OBSERVATIONS.json",
    "original3043-matching/result/actual/DIFFERENCES.json",
    "original3043-matching/result/actual/EVIDENCE.json",
    "original3043-matching/result/actual/AUTOGRAD_OWNER_CHECKPOINTS.json",
    "original3043-canonical/START.json",
    "original3043-canonical/OBSERVED_LIMITS.json",
    "original3043-canonical/CHILD.json",
    "original3043-canonical/REPORT.json",
    "original3043-canonical/child.stdout",
    "original3043-canonical/child.stderr",
    "original3043-canonical/result/REQUEST.json",
    "original3043-canonical/result/REPORT.json",
    "original3043-canonical/result/HANDOFF.json",
    "original3043-canonical/result/WORKER_REQUEST.json",
    "original3043-canonical/result/WORKER_PROCESS.json",
    "original3043-canonical/result/WORKER_DESCENDANT_CUSTODY.json",
    "original3043-canonical/result/worker.stdout",
    "original3043-canonical/result/worker.stderr",
    "original3043-canonical/result/COMPLETE_CI_ADMISSION.json",
    "original3043-canonical/result/SOURCE_LOCK.json",
    "original3043-canonical/result/ACTUAL_LOCK.json",
    "original3043-canonical/result/ORIGINAL_REFERENCE_MAPPING.json",
    "original3043-canonical/result/WHOLE_WORKER_FORWARD_INVERSE.json",
    "original3043-canonical/result/COMPLETE_COMPARISON.json",
    "original3043-canonical/result/COMPLETE_OUTPUT_INVENTORY.json",
    "original3043-canonical/result/FAILURE_OUTPUT_INVENTORY.json",
    "original3043-canonical/result/actual/REQUEST.raw.json",
    "original3043-canonical/result/actual/CI_EXECUTION_BINDING.json",
    "original3043-canonical/result/actual/ORIGINAL_FUNCTION_CUSTODY.json",
    "original3043-canonical/result/actual/REPORT.json",
    "original3043-canonical/result/actual/OBSERVATIONS.json",
    "original3043-canonical/result/actual/DIFFERENCES.json",
    "original3043-canonical/result/actual/EVIDENCE.json",
    "original3043-canonical/result/actual/AUTOGRAD_OWNER_CHECKPOINTS.json",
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
    "api112/START.json",
    "api112/OBSERVED_LIMITS.json",
    "api112/CHILD.json",
    "api112/REPORT.json",
    "api112/child.stdout",
    "api112/child.stderr",
    "api112/result/REPORT.json",
    "api112/result/CONTROLLER.py",
    "api112/result/WORKER_PROCESS.json",
    "api112/result/worker.stdout",
    "api112/result/worker.stderr",
    "api112/result/REFUSAL_CHECKS.json",
    "api112/result/RUN_PUBLIC_API.ready.py",
    "api112/result/REQUEST.ready.json",
    "api112/result/EXECUTION.ready.json",
    "api112/result/CONTROLLER_WHOLE_INVERSE.json",
    "api112/result/REQUEST_WHOLE_INVERSE.json",
    "api112/result/EXECUTION_WHOLE_INVERSE.json",
    "api112/result/SOURCE_LOCK.json",
    "api112/result/ORIGINAL112_WORKER.py.fragment",
    "api112/result/ADMISSION_PROOF.json",
    "api112/result/PREPARATION.json",
    "api112/result/probe/REPORT.json",
    "api112/result/probe/HANDOFF.json",
    "api112/result/probe/REQUEST.json",
    "api112/result/probe/CONTROLLER.py",
    "api112/result/probe/CLIENT_PATCH.json",
    "api112-tests.log",
    "copy-fixed-tests.log",
    "copy112/START.json",
    "copy112/OBSERVED_LIMITS.json",
    "copy112/CHILD.json",
    "copy112/REPORT.json",
    "copy112/child.stdout",
    "copy112/child.stderr",
    "copy112/result/REQUEST.json",
    "copy112/result/CONTROLLER.py",
    "copy112/result/FROZEN_INPUTS.json",
    "copy112/result/SOURCE_LOCK.json",
    "copy112/result/ACTUAL_LOCK.json",
    "copy112/result/COMPLETE_ADMISSION.json",
    "copy112/result/COMPLETE_HISTORICAL_REFERENCE_BINDING.json",
    "copy112/result/EXECUTED_PLAN.json",
    "copy112/result/COMPLETE_PLAN_WHOLE_INVERSE.json",
    "copy112/result/WORKER.json",
    "copy112/result/WORKER.stdout.bin",
    "copy112/result/WORKER.stderr.bin",
    "copy112/result/actual/REPORT.json",
    "copy112/result/COMPARISON_PROCESS.json",
    "copy112/result/COMPARISON_PROCESS.stdout.bin",
    "copy112/result/COMPARISON_PROCESS.stderr.bin",
    "copy112/result/COMPARISON.json",
    "copy112/result/COMPLETE_OUTPUT_INVENTORY.json",
    "copy112/result/COMPLETE_INPUT_READBACK.json",
    "copy112/result/REPORT.json",
    "copy112/result/HANDOFF.json",
    "copy112/result/FAILURE.json",
    "fixed208/START.json",
    "fixed208/OBSERVED_LIMITS.json",
    "fixed208/CHILD.json",
    "fixed208/REPORT.json",
    "fixed208/child.stdout",
    "fixed208/child.stderr",
    "fixed208/result/REQUEST.json",
    "fixed208/result/CONTROLLER.py",
    "fixed208/result/FROZEN_INPUTS.json",
    "fixed208/result/SOURCE_LOCK.json",
    "fixed208/result/ACTUAL_LOCK.json",
    "fixed208/result/COMPLETE_ADMISSION.json",
    "fixed208/result/COMPLETE_HISTORICAL_REFERENCE_BINDING.json",
    "fixed208/result/EXECUTED_PLAN.json",
    "fixed208/result/COMPLETE_PLAN_WHOLE_INVERSE.json",
    "fixed208/result/WORKER.json",
    "fixed208/result/WORKER.stdout.bin",
    "fixed208/result/WORKER.stderr.bin",
    "fixed208/result/actual/REPORT.json",
    "fixed208/result/COMPARISON_PROCESS.json",
    "fixed208/result/COMPARISON_PROCESS.stdout.bin",
    "fixed208/result/COMPARISON_PROCESS.stderr.bin",
    "fixed208/result/COMPARISON.json",
    "fixed208/result/COMPLETE_OUTPUT_INVENTORY.json",
    "fixed208/result/COMPLETE_INPUT_READBACK.json",
    "fixed208/result/REPORT.json",
    "fixed208/result/HANDOFF.json",
    "fixed208/result/FAILURE.json",
    "sgd-lifecycle/START.json",
    "sgd-lifecycle/OBSERVED_LIMITS.json",
    "sgd-lifecycle/CHILD.json",
    "sgd-lifecycle/REPORT.json",
    "sgd-lifecycle/child.stdout",
    "sgd-lifecycle/child.stderr",
    "sgd-lifecycle/result/CONTROLLER.py",
    "sgd-lifecycle/result/REPORT.json",
    "sgd-lifecycle/result/ENDPOINT_REQUEST.json",
    "sgd-lifecycle/result/CUSTODY.json",
    "sgd-lifecycle/result/CI65_MACHINE64_ADMISSION.json",
    "sgd-lifecycle/result/COMPLETE_OUTPUT_INVENTORY.json",
    "sgd-lifecycle/result/ORIGINAL_SGD_RUN.py",
    "sgd-lifecycle/result/SGD_RUN_WHOLE_INVERSE.json",
    "sgd-lifecycle/result/named-client14.stdout",
    "sgd-lifecycle/result/named-client14.stderr",
    "sgd-lifecycle/result/named-client14.process.json",
    "sgd-lifecycle/result/named-client14/REPORT.json",
    "sgd-lifecycle/result/named-client14/CUSTODY.json",
    "sgd-lifecycle/result/named-client14/PLAN.json",
    "sgd-lifecycle/result/named-canonical-client14.stdout",
    "sgd-lifecycle/result/named-canonical-client14.stderr",
    "sgd-lifecycle/result/named-canonical-client14.process.json",
    "sgd-lifecycle/result/named-canonical-client14/REPORT.json",
    "sgd-lifecycle/result/named-canonical-client14/CUSTODY.json",
    "sgd-lifecycle/result/named-canonical-client14/PLAN.json",
    "sgd-lifecycle/result/lifecycle-client14.stdout",
    "sgd-lifecycle/result/lifecycle-client14.stderr",
    "sgd-lifecycle/result/lifecycle-client14.process.json",
    "sgd-lifecycle/result/lifecycle-client14/report.json",
    "sgd-lifecycle/result/lifecycle-client14/plan.json",
    "sgd-lifecycle/result/lifecycle-canonical-client14.stdout",
    "sgd-lifecycle/result/lifecycle-canonical-client14.stderr",
    "sgd-lifecycle/result/lifecycle-canonical-client14.process.json",
    "sgd-lifecycle/result/lifecycle-canonical-client14/report.json",
    "sgd-lifecycle/result/lifecycle-canonical-client14/plan.json",
    "sgd-lifecycle-tests.log",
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
