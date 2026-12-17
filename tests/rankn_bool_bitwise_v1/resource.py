#!/usr/bin/env python3
"""Explicit execution budgets around the unchanged complete original supervisor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tools/ci/common2699_original_groups_v1/resource.py"
ORIGINAL_SHA256 = "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kind", choices=("reference", "native", "pure"), required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--control", type=Path, required=True)
    p.add_argument("--timeout", type=int, default=1800)
    p.add_argument("argv", nargs=argparse.REMAINDER)
    a = p.parse_args()
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("complete original resource supervisor pin")
    spec = importlib.util.spec_from_file_location("bool_bitwise_original_resource", ORIGINAL)
    original = importlib.util.module_from_spec(spec); spec.loader.exec_module(original)
    argv = a.argv[1:] if a.argv[:1] == ["--"] else a.argv
    original.need(argv and a.timeout > 0 and not a.output.exists() and not a.control.exists(), "fresh complete execution")
    cap = (64 if a.kind == "reference" else 256) << 20
    limits = dict(schema="heptatorch.bool-bitwise.bounded-execution.v1", kind=a.kind,
        startup_disk_bytes=900000000, disk_reserve_bytes=512 << 20,
        startup_memory_bytes=2 << 30, memory_reserve_bytes=1 << 30,
        group_output_cap_bytes=cap, stop_before_group_bytes=cap - (8 << 20),
        sample_interval_seconds=0.5, timeout_seconds=a.timeout,
        whole_original_process_cleanup_and_stream_predicates_unchanged=True,
        native_numeric_Owner_or_rollback_predicates_modified=False)
    a.control.mkdir(parents=True, exist_ok=False)
    initial = original.observation(a.output.parent, a.output)
    request = dict(argv=argv, output=str(a.output), profile=limits, initial=initial,
                   resource_source_sha256=hashlib.sha256(raw).hexdigest(),
                   wrapper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (a.control / "request.json").write_text(json.dumps(request, sort_keys=True, indent=2) + "\n")
    original.need(original.violation(initial, limits, startup=True) is None, "unchanged explicit startup resource limits")
    receipt = original.execute(argv, a.control / "process", a.timeout, a.output.parent, a.output, limits)
    (a.control / "process.json").write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    original.need(receipt["started"] is receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
        and receipt["exit_code"] == 0 and receipt["stderr_bytes"] == 0
        and not receipt.get("resource_violation") and not receipt.get("timed_out")
        and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
        and receipt["running_descendants_after_cleanup"] == [], "complete process success and resource boundary")
    print(json.dumps(dict(status="PASS_COMPLETE_BOUNDED_PROCESS", kind=a.kind, process=receipt), sort_keys=True))


if __name__ == "__main__":
    main()
