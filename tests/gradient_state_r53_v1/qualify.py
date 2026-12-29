#!/usr/bin/env python3
"""Recheck unchanged 160-case before/after native traces for both Python clients."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


RUNNER = {"bytes": 13442, "sha256": "838e4527aa913eb7ea45e63a9e2333f1879b2ba604f4435107653affbc34f813"}
PLAN = {"bytes": 18475, "sha256": "65f0a0c9ef0c4666e0951755bea6d5e9f3f07567d03310def5680cb16bcb5345"}
CHECKER = {"bytes": 15035, "sha256": "ce6602739995aa0b6bacfc411d6eb0a71523b8e1c5fba1ddfb1991ed98cbbcae"}
R51 = {"bytes": 16723968, "sha256": "05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310"}
ORIGINAL_FAILURES = {
    "131-backward-float32-r5", "132-backward-float32-r64", "133-backward-float64-r0",
    "135-backward-float64-r5", "136-backward-float64-r64", "139-backward-float16-r5",
    "140-backward-float16-r64", "143-backward-bfloat16-r5", "144-backward-bfloat16-r64",
    "145-backward-complex64-r0", "146-backward-complex64-r2",
    "147-backward-complex128-r0", "148-backward-complex128-r2",
}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def need(value, message):
    if not value:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("before-matching", "before-canonical", "after-matching", "after-canonical", "cold", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh qualification receipt required")
    tests = Path(__file__).resolve().parents[1]
    runner_path = tests / "python_requires_grad_attribute_r53_v2/run.py"
    checker_path = tests / "python_sgd_lifecycle_r52_v1/run.py"
    need(pin(runner_path.read_bytes()) == RUNNER and pin(checker_path.read_bytes()) == CHECKER,
         "unchanged full frozen runner and raw-protocol trace checker")
    module_spec = importlib.util.spec_from_file_location("_r53_trace_checker", checker_path)
    checker = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(checker)
    cold_raw = (args.cold / "COLD_PROCESS.json").read_bytes()
    cold = json.loads(cold_raw)
    need(cold["status"] == "PASS_GRADIENT_STATE_COLD_ONLY" and cold["all110_unchanged"]
         and cold["all65_processes_complete"], "complete independent cold build required")
    native = pin((args.cold / "native/heptatorch").read_bytes())
    need(native == cold["native"] and native != R51, "actual distinct candidate image")
    records, observations, failures = {}, {}, {}
    plan_raw = None
    for label, directory, expected_native, before in [
        ("matching-before", args.before_matching, R51, True),
        ("canonical-before", args.before_canonical, R51, True),
        ("matching-after", args.after_matching, native, False),
        ("canonical-after", args.after_canonical, native, False),
    ]:
        directory = directory.resolve()
        report_raw = (directory / "report.json").read_bytes()
        report = json.loads(report_raw)
        this_plan = (directory / "plan.json").read_bytes()
        need(pin(this_plan) == PLAN and (plan_raw is None or this_plan == plan_raw), "identical complete 160-case population")
        plan_raw = this_plan
        need(report["runner"] == RUNNER and report["trace_checker"] == CHECKER and report["plan"] == PLAN,
             "same complete test controller and trace contract")
        need(report["native"] == expected_native and report["all_inputs_unchanged"], "fixed actual image and complete stable client")
        need(report["total"] == 160 and len(report["cases"]) == 160 and len(report["sources"]) == 14,
             "complete test and Python module populations")
        if not before:
            group = "client14" if label == "matching-after" else "canonical-client14"
            expected_sources = {name: cold["candidate_after"][group + "/heptatorch/" + name]
                                for name in report["sources"]}
            need(report["sources"] == expected_sources, "native tests use the exact cold-qualified complete client")
        planned = json.loads(this_plan)
        need([row["case"] for row in report["cases"]] == planned, "every original case remains unchanged and ordered")
        frames, failed, observed = 0, set(), {}
        for row in report["cases"]:
            name = row["case"]["name"]
            case_raw = (directory / (name + ".json")).read_bytes()
            need(json.loads(case_raw) == row, "complete per-case receipt agrees")
            actual_frames = checker.check_trace(directory / name, expected_native)
            need(actual_frames == row["frames"], "raw requests/responses independently match case receipt")
            frames += actual_frames
            if row["status"] != "PASS":
                failed.add(name)
            else:
                need(not row.get("cleanup_errors") and not row.get("process_or_trace_error"), "passed case has clean native release and termination")
            observed[name] = row["observation"]
        need(frames == report["frames"], "all observed protocol frames accounted for")
        need(failed == (ORIGINAL_FAILURES if before else set()), "preserved original failures and complete candidate closure")
        need(report["passed"] == 160 - len(failed), "complete actual pass count")
        records[label] = {"report": pin(report_raw), "plan": PLAN, "native": expected_native,
                          "frames": frames, "passed": report["passed"], "total": 160,
                          "client_sources": report["sources"]}
        failures[label] = sorted(failed)
        observations[label] = observed
    need(observations["matching-after"] == observations["canonical-after"], "matching and canonical public behavior agrees for every case")
    result = {"schema": "heptatorch.gradient-state.native-qualification.r53.v1",
              "status": "PASS_GRADIENT_STATE_FROZEN160_BOTH_CLIENTS", "reports": records,
              "original_failures": failures, "runner": RUNNER, "trace_checker": CHECKER,
              "plan": PLAN, "cold": pin(cold_raw), "native": native,
              "all_640_case_traces_rechecked": True, "unchanged_160_case_population": True,
              "native_gradient_arithmetic": True, "python_numerical_fallback": False,
              "full_pytorch_rewrite_complete": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "native": native, "receipt": pin(args.output.read_bytes())}))


if __name__ == "__main__":
    main()
