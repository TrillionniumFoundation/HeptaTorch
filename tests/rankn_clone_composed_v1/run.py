#!/usr/bin/env python3
"""Run every unchanged clone numerical, lifetime and OOM predicate on image2506."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent


def load():
    spec = importlib.util.spec_from_file_location("clone_composed_admission", HERE / "admission.py")
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "parent-source", "original-parent", "logical-parent",
                 "layout-original-parent", "reference", "mutation-reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-source-sha256", required=True)
    parser.add_argument("--expected-parent-sha256", default="3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6")
    args = parser.parse_args()
    if not __debug__:
        parser.error("all original assertions must remain enabled")
    admission = load()
    native = admission.runner(args.original_parent, args.logical_parent, args.layout_original_parent)
    before = admission.inventory()
    args.output.mkdir(parents=True, exist_ok=False)
    original_argv = sys.argv
    forwarded = {name:getattr(args, name.replace("-", "_")) for name in
                 ("binary", "build-report", "parent-source", "reference", "mutation-reference",
                  "expected-source-sha256", "expected-parent-sha256")}
    forwarded["output"] = args.output / "native"
    sys.argv = [native.__file__, *[part for name, value in forwarded.items() for part in ("--" + name, str(value))]]
    report = dict(schema="heptatorch.rankn-clone-composed.native.v1", status="RUNNING",
        original_gate_derivation=native.COMPOSED_GATE_DERIVATION, source_files=before,
        numerical_predicate_edits=False, owner_predicate_edits=False, resource_predicate_edits=False,
        original_files_modified=False, full_pytorch_rewrite_complete=False)
    try:
        native.main()
        raw = (args.output / "native/report.json").read_bytes()
        result = json.loads(raw)
        native.s.need(result["status"] == "PASS_NATIVE_ACTUAL_TORCH_CLONE_AUTOGRAD"
            and result["cases"] == 260 and result["backward_calls"] == 1040
            and len(result["mutations"]) == 12 and len(result["lifetimes"]) == 4
            and result["protocol_controls"]["protocol_refusals"] == 32
            and result["actual_oom_refusals"] == result["identical_request_recoveries"] == 2,
            "whole unchanged original native clone gate passed")
        native.s.need(admission.inventory() == before, "all original and new admission inputs unchanged")
        report.update(status="PASS_UNCHANGED_CLONE_GATE_ON_COMPOSED2506", native_report=dict(
            path=str((args.output / "native/report.json").resolve()), bytes=len(raw), sha256=native.s.sha(raw)),
            source_sha256=result["build"]["source_sha256"], native_sha256=result["build"]["native_sha256"],
            cases=result["cases"], backward_calls=result["backward_calls"], frames=result["frames"],
            owner_observations=result["owner_observations"], raw_states_replayed=result["raw_states_replayed"],
            native_executed=True, actual_torch_reference=True, ancestor_qualification_transferred=False)
    except BaseException:
        report.update(status="FAIL_COMPOSED_CLONE_GATE", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = original_argv
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({name:report[name] for name in ("status", "cases", "backward_calls", "frames", "owner_observations")}))


if __name__ == "__main__":
    main()
