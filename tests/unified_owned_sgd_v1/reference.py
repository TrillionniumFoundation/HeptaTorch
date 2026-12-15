#!/usr/bin/env python3
"""Observe unchanged original24 and long5 optimizer recipes in actual fixed Torch."""
import argparse
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_support import HERE, ORIGINAL, WHEEL, TORCH_VERSION, TORCH_GIT, Inputs, actual_torch, dump, frozen, identity, module, need


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    inputs = Inputs()
    manifest, specification = frozen(inputs)
    for name in ("reference.py", "gate_support.py"):
        inputs.read(HERE / name)
    torch, helper, anchor, before = actual_torch(inputs, args.wheel.absolute())
    dump(output / "installed-before.json", before)
    observer = module(ORIGINAL / "reference-original.py", "sgd_original24_observer", inputs)
    schedule = module(ORIGINAL / "reference_schedule5.py", "sgd_original5_observer", inputs)
    fields = module(ORIGINAL / "reference-fields.py", "sgd_original_fields", inputs)
    derivation = inputs.json(ORIGINAL / "reference-fields-derivation.json")
    need(derivation["whole_body_AST_equality"] and derivation["unchanged_complete_helpers"] == 10,
         "retained original reference helper derivation")
    rows = observer.execute(torch)
    need(len(rows) == 24 and tuple(row["case"] for row in rows) == observer.CASE_NAMES
         and all(row["status"] == "OBSERVED" for row in rows), "all original24 actual observations")
    dump(output / "original24.json", dict(status="OBSERVED", rows=rows, actual_torch_executed=True))
    schedules = schedule.execute(torch, specification["independent_groups"]["original_schedule5"], fields.reference_fields(torch))
    need(len(schedules) == 5 and [len(row["steps"]) for row in schedules] == [64, 64, 64, 64, 32]
         and all(row["status"] == "OBSERVED" and all(step["status"] == "OBSERVED" for step in row["steps"]) for row in schedules),
         "all five complete original trajectories and 288 actual updates")
    dump(output / "schedule5.json", dict(status="OBSERVED", rows=schedules, actual_torch_executed=True))
    after = helper.installed_members(torch, anchor)
    dump(output / "installed-after.json", after)
    need(before == after, "all installed immutable official Torch bytes unchanged")
    inputs.recheck()
    report = dict(schema="heptatorch.unified-owned-sgd.actual-reference.v1",
        status="PASS_ACTUAL_TORCH_ORIGINAL24_AND_LONG5_REFERENCE", original_cases=24, long_schedules=5,
        long_steps=288, torch_version=TORCH_VERSION, torch_git=TORCH_GIT, cpu_capability="AVX2",
        wheel=WHEEL, immutable_installed_members=12567, immutable_members_before_after_equal=True,
        observations={name: identity((output / name).read_bytes()) for name in ("original24.json", "schedule5.json")},
        frozen_sources=manifest["files"], source_manifest=identity((HERE / "source-manifest.json").read_bytes()),
        producer=identity((HERE / "reference.py").read_bytes()), support=identity((HERE / "gate_support.py").read_bytes()),
        actual_torch_executed=True, native_executed=False, complete_private_reference_custody=False,
        original_private_collector_executed=False, original_qualification_replayed=False,
        scope="Unchanged finite observer libraries, exact official Torch wheel and immutable installed members; shared-support venv is permitted.",
        process=dict(argv=sys.orig_argv, executable=sys.executable, prefix=sys.prefix),
        elapsed_seconds=time.monotonic()-start)
    dump(output / "report.json", report)
    print(report["status"], "original24=24 long5=5 steps=288")


if __name__ == "__main__":
    main()
