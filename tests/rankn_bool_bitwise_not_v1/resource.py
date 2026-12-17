#!/usr/bin/env python3
"""Supervise a complete numerical or raw-replay gate with explicit full-gate reserves."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tools/ci/common2699_original_groups_v1/resource.py"
ORIGINAL_SHA256 = "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kind", choices=("native", "pure-replay"), required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--control", type=Path, required=True)
    p.add_argument("argv", nargs=argparse.REMAINDER)
    a = p.parse_args()
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("entire original exact-PID resource supervisor")
    spec = importlib.util.spec_from_file_location("bool_not_full_gate_original_supervisor", ORIGINAL)
    original = importlib.util.module_from_spec(spec); spec.loader.exec_module(original)
    argv = a.argv[1:] if a.argv[:1] == ["--"] else a.argv
    original.need(argv and not a.output.exists() and not a.control.exists(), "fresh complete gate and process capture")
    profile = dict(schema="heptatorch.bool-bitwise-not2778.full-gate-budget.v1", kind=a.kind,
        startup_disk_bytes=900000000, disk_reserve_bytes=512 << 20,
        startup_memory_bytes=2 << 30, memory_reserve_bytes=1 << 30,
        group_output_cap_bytes=256 << 20, stop_before_group_bytes=240 << 20,
        sample_interval_seconds=0.25, timeout_seconds=900,
        original_cold_or_existing_native_gate_profiles_changed=False)
    a.control.mkdir(parents=True, exist_ok=False)
    first = original.observation(a.output.parent, a.output)
    request = dict(argv=argv, output=str(a.output), profile=profile, initial=first,
        original_supervisor_sha256=ORIGINAL_SHA256, wrapper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (a.control / "request.json").write_text(json.dumps(request, sort_keys=True, indent=2) + "\n")
    original.need(original.violation(first, profile, startup=True) is None, "complete full-gate startup reserves")
    receipt = original.execute(argv, a.control / "process", profile["timeout_seconds"], a.output.parent, a.output, profile)
    (a.control / "process.json").write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    original.need(receipt["started"] is receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
        and receipt["exit_code"] == 0 and receipt["stderr_bytes"] == 0
        and not receipt.get("resource_violation") and not receipt.get("timed_out")
        and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
        and receipt["running_descendants_after_cleanup"] == [], "complete actual gate process, streams and cleanup")
    print(json.dumps(dict(status="PASS_BOUNDED_COMPLETE_BOOL_NOT_GATE", kind=a.kind, process=receipt), sort_keys=True))


if __name__ == "__main__":
    main()
