#!/usr/bin/env python3
"""Run or replay unchanged refusal, view-lifetime and real OOM controls on one successor."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("complete_half_controls_adapter", HERE / "adapters.py")
a = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a)


def counts(name, result, replay=False):
    expected = a.family(name)["controls"]
    a.need(set(result["results"]) == set(expected["results"]), "both original dtype control populations")
    for dtype, values in expected["results"].items():
        for key, value in values.items():
            a.need(result["results"][dtype][key] == value,
                   "every original refusal, view and resource predicate: " + dtype + "/" + key)
    if replay:
        a.need(result["status"] == expected["replay_status"]
               and result["frames"] == expected["frames"]
               and result["owner_observations"] == expected["owner_observations"]
               and result["all_original_frames_and_owners_consumed"] is True,
               "complete original control physical replay")
    else:
        a.need(result["status"] == expected["native_status"]
               and len(result["sessions"]) == expected["native_children"]
               and sum(row["frames"] for row in result["sessions"]) == expected["frames"]
               and sum(row["owner_observations"] for row in result["sessions"]) == expected["owner_observations"],
               "all original native control processes")


def run(name, profile, binary, build_report, output):
    before = a.begin(name)
    original = a.selected(name, "controls.py", profile)
    result = original.run(binary, build_report, output)
    counts(name, result)
    a.retain(name, output, profile, "controls", before)
    return result


def replay(name, profile, execution, build_report):
    receipt = a.verify(name, execution, profile, "controls")
    original = a.selected(name, "controls.py", profile)
    result = original.replay(execution, build_report)
    counts(name, result, replay=True)
    a.need(a.verify(name, execution, profile, "controls") == receipt,
           "complete original control provenance unchanged throughout replay")
    return a.replay_receipt(result, receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=("copysign", "half_compare", "half_classify"), required=True)
    parser.add_argument("--profile", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--binary", type=Path)
    mode.add_argument("--replay", type=Path)
    for name in ("build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    build, output = args.build_report.resolve(), args.output.resolve()
    if args.binary:
        result = run(args.family, args.profile, args.binary.resolve(), build, output)
    else:
        result = replay(args.family, args.profile, args.replay.resolve(), build)
        a.save(output, result)
    print(json.dumps(dict(family=args.family, registered_profile=args.profile,
        status=result["status"], results=result["results"]), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
