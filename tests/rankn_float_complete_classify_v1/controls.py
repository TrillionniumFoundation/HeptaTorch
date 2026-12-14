#!/usr/bin/env python3
"""Execute or replay every frozen classification control on a successor."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("complete_classification_controls_adapter", HERE / "adapters.py")
a = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a)


def counts(result):
    a.need(set(result["results"]) == {"f32", "f64"}, "both original dtype controls")
    for value in result["results"].values():
        a.need(value["refusal_transactions"] == 53 and value["retained_view_calls"] == 30
               and value["resources"] == dict(real_allocation_failures=6, same_process_small_recoveries=6),
               "every original refusal, retained-view and real resource predicate")


def run(profile, binary, build_report, output):
    before = a.begin()
    original = a.selected("controls.py", profile)
    result = original.run(binary, build_report, output)
    counts(result)
    a.need(result["status"] == "PASS_NATIVE_FLOAT_CLASSIFICATION_CONTROLS"
           and len(result["sessions"]) == 4
           and sum(row["frames"] for row in result["sessions"]) == 288
           and sum(row["owner_observations"] for row in result["sessions"]) == 346,
           "all four original native control processes")
    a.retain(output, profile, "classification-controls", before)
    return result


def replay(profile, execution, build_report):
    receipt = a.verify(execution, profile, "classification-controls")
    original = a.selected("controls.py", profile)
    result = original.replay(execution, build_report)
    counts(result)
    a.need(result["status"] == "PASS_FLOAT_CLASSIFICATION_CONTROLS_PHYSICAL_REPLAY"
           and result["frames"] == 288 and result["owner_observations"] == 346
           and result["all_original_frames_and_owners_consumed"],
           "all original control frames and complete Owners replayed")
    a.need(a.verify(execution, profile, "classification-controls") == receipt,
           "unchanged complete control evidence throughout replay")
    return a.replay_receipt(result, receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--binary", type=Path)
    mode.add_argument("--replay", type=Path)
    for name in ("build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    build, output = args.build_report.resolve(), args.output.resolve()
    if args.binary:
        result = run(args.profile, args.binary.resolve(), build, output)
    else:
        result = replay(args.profile, args.replay.resolve(), build)
        a.save(output, result)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("build", "sessions", "owner_cas", "adapter_sources")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
