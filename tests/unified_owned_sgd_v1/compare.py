#!/usr/bin/env python3
"""Apply the unchanged original Torch isclose traversal to all five native schedules."""
import argparse
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_support import HERE, ORIGINAL, Inputs, actual_torch, dump, frozen, identity, module, need, original_comparison
from reference_input import read as read_reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("wheel", "reference", "native-capture", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-capture-sha", required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    inputs = Inputs()
    manifest, specification = frozen(inputs)
    for name in ("compare.py", "gate_support.py", "reference_input.py"):
        inputs.read(HERE / name)
    _, reference, reference_binding = read_reference(inputs, args.reference.resolve(strict=True), manifest, specification)
    root = args.native_capture.resolve(strict=True)
    capture = inputs.json(root / "native-capture.json", args.expected_capture_sha)
    need(capture["status"] == "PASS_CURRENT_NATIVE21_AND_COMPLETE_PURE_REPLAY"
         and capture["reference"] == reference_binding
         and capture["counts"]["original16"] == 16 and capture["counts"]["schedule5"] == 5
         and capture["counts"]["steps"] == 288 and capture["pure_replay_complete"] is True,
         "complete selected native capture and pure replay against the same actual reference")
    original = capture["groups"]["original16"]
    schedules = capture["groups"]["schedule5"]
    need(len(original) == 16 and len(schedules) == 5, "complete selected native population")
    for group in (original, schedules):
        for entry in group:
            row = inputs.json(root / entry["path"] / "case-report.json", entry["report"])
            replay = inputs.json(root / entry["path"].replace("native/", "pure/") / "report.json", entry["pure_report"])
            need(replay["complete_case_report_equal"] and replay["complete_original_transport_and_event_bytes_consumed"]
                 and replay["frames"] == row["frames"] and replay["full_Owner_captures"] == row["full_owner_captures"],
                 "entire case exactly reproduced from complete native frames and Owner records")
    torch, helper, anchor, before = actual_torch(inputs, args.wheel.absolute())
    dump(output / "installed-before.json", before)
    comparison = module(ORIGINAL / "torch_compare.py", "sgd_original_torch_predicate", inputs)
    pair_reader = module(ORIGINAL / "schedule_tensor.py", "sgd_original_numeric_pair_reader", inputs)
    execute, derivation = original_comparison(inputs)
    native_rows = [inputs.json(root / entry["path"] / "case-report.json", entry["report"]) for entry in schedules]
    rows = execute(torch, reference, native_rows,
        specification["independent_groups"]["original_schedule5"]["schedules"], comparison, pair_reader)
    need(len(rows) == 5 and sum(row["steps"] for row in rows) == 288
         and all(row["status"] == "PASS_ALL_ORIGINAL_TORCH_ISCLOSE"
                 and row["compared_values_passed"] == row["numeric_elements_requested"] for row in rows),
         "all 288 actual native updates satisfy every unchanged original Torch comparison")
    dump(output / "comparisons.json", rows)
    after = helper.installed_members(torch, anchor)
    dump(output / "installed-after.json", after)
    need(before == after, "complete official Torch bytes unchanged through actual numerical comparison")
    inputs.recheck()
    report = dict(schema="heptatorch.unified-owned-sgd.actual-comparison.v1",
        status="PASS_ACTUAL_TORCH_OWNED_SGD_LONG5_NUMERIC", schedules=5, steps=288,
        numeric_queries=sum(row["numeric_queries_attempted"] for row in rows),
        compared_values=sum(row["compared_values_passed"] for row in rows),
        max_absolute_error=max(row["max_absolute_error"] for row in rows),
        failed_numeric_queries=sum(len(row["errors"]) for row in rows),
        torch_version=str(torch.__version__), torch_git=torch.version.git_version,
        actual_torch_executed=True, native_executed=False, optimizer_algorithm_executed=False,
        immutable_installed_members=12567, immutable_members_before_after_equal=True,
        complete_private_reference_custody=False, original_qualification_replayed=False,
        exact_original16_native_and_pure=True, Version_exceptions_allowed=0,
        comparison_derivation=derivation, native_capture=identity(inputs.read(root / "native-capture.json")),
        reference=reference_binding, observations=identity((output / "comparisons.json").read_bytes()),
        producer=identity((HERE / "compare.py").read_bytes()),
        process=dict(argv=sys.orig_argv, executable=sys.executable, prefix=sys.prefix),
        elapsed_seconds=time.monotonic()-start)
    dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "schedules", "steps", "numeric_queries", "compared_values", "max_absolute_error")}, sort_keys=True))


if __name__ == "__main__":
    main()
