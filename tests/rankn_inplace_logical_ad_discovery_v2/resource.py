#!/usr/bin/env python3
"""Bound actual in-place unary discovery with the unchanged exact-PID supervisor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch")
ORIGINAL = ROOT / "tools/ci/common2699_original_groups_v1/resource.py"
ORIGINAL_SHA256 = "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("reference-discovery",), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--control", type=Path, required=True)
    parser.add_argument("argv", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("whole original exact-PID and resource supervisor")
    spec = importlib.util.spec_from_file_location("inplace_not_discovery_original_supervisor", ORIGINAL)
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    original.derived_process()  # Validate the full pinned process dependency before creating controls.
    argv = args.argv[1:] if args.argv[:1] == ["--"] else args.argv
    original.need(argv and not args.output.exists() and not args.control.exists(), "fresh complete discovery")
    limits = dict(schema="heptatorch.inplace-logical-ad.fresh-v2.small-discovery-budget.v1", kind=args.kind,
        startup_disk_bytes=640 << 20, disk_reserve_bytes=512 << 20,
        startup_memory_bytes=1 << 30, memory_reserve_bytes=512 << 20,
        group_output_cap_bytes=64 << 20, stop_before_group_bytes=56 << 20,
        sample_interval_seconds=0.25, timeout_seconds=300,
        scope="Fresh 48 AD graphs: four floating dtypes, four modes, three geometries, 96 mutations and 384 backwards; previous ephemeral raw lost",
        existing_full_qualification_profiles_modified=False,
        existing_native_or_Torch_predicates_modified=False,
        complete_contract_qualification_granted=False)
    args.control.mkdir(parents=True, exist_ok=False)
    first = original.observation(args.output.parent, args.output)
    request = dict(argv=argv, output=str(args.output), profile=limits, initial=first,
        source_sha256=hashlib.sha256(raw).hexdigest(),
        wrapper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (args.control / "request.json").write_text(json.dumps(request, sort_keys=True, indent=2) + "\n")
    original.need(original.violation(first, limits, startup=True) is None, "explicit independent small-discovery startup budget")
    receipt = original.execute(argv, args.control / "process", limits["timeout_seconds"], args.output.parent, args.output, limits)
    (args.control / "process.json").write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    original.need(receipt["started"] is receipt["stdout_EOF"] is receipt["stderr_EOF"] is True and
        receipt["exit_code"] == 0 and receipt["stderr_bytes"] == 0 and
        not receipt.get("resource_violation") and not receipt.get("timed_out") and
        not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors") and
        receipt["running_descendants_after_cleanup"] == [], "complete actual discovery process and both streams")
    print(json.dumps(dict(status="PASS_BOUNDED_DISCOVERY_PROCESS", kind=args.kind, process=receipt), sort_keys=True))


if __name__ == "__main__":
    main()

