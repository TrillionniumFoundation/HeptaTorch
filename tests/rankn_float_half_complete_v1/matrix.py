#!/usr/bin/env python3
"""Run or physically replay one unchanged family on the complete floating/half image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("complete_half_family_adapter", HERE / "adapters.py")
a = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a)


def counts(name, result, replay=False):
    expected = a.family(name)["matrix"]
    for key in ("cases", "calls", "frames", "owner_observations"):
        a.need(result[key] == expected[key], "complete fixed family census: " + key)
    if replay:
        a.need(result["status"] == expected["replay_status"]
               and result["native_children"] == expected["native_children"]
               and result["all_original_frames_and_owners_consumed"] is True,
               "all original frames and entire Owners replayed")
    else:
        a.need(result["status"] == expected["native_status"]
               and result["complete_fixed_population"] is True
               and len(result["sessions"]) == expected["native_children"],
               "original full matrix without smoke limit")


def run(name, profile, binary, build_report, reference, output):
    before = a.begin(name, reference)
    original = a.selected(name, "native.py", profile)
    previous = sys.argv
    sys.argv = [str(a.ROOT / a.family(name)["directory"] / "native.py"),
                "--binary", str(binary), "--build-report", str(build_report),
                "--reference", str(reference), "--output", str(output)]
    try:
        original.main()
    finally:
        sys.argv = previous
    result = json.loads((output / "report.json").read_text())
    counts(name, result)
    a.retain(name, output, profile, "matrix", before, reference)
    return result


def replay(name, profile, execution, build_report, reference):
    receipt = a.verify(name, execution, profile, "matrix", reference)
    original = a.selected(name, "replay.py", profile)
    result = original.verify(execution, build_report, reference)
    counts(name, result, replay=True)
    a.need(a.verify(name, execution, profile, "matrix", reference) == receipt,
           "complete frozen matrix provenance unchanged throughout replay")
    return a.replay_receipt(result, receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=("copysign", "half_compare", "half_classify"), required=True)
    parser.add_argument("--profile", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--binary", type=Path)
    mode.add_argument("--replay", type=Path)
    for name in ("build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    build, reference, output = args.build_report.resolve(), args.reference.resolve(), args.output.resolve()
    if args.binary:
        result = run(args.family, args.profile, args.binary.resolve(), build, reference, output)
    else:
        result = replay(args.family, args.profile, args.replay.resolve(), build, reference)
        a.save(output, result)
    print(json.dumps(dict(family=args.family, registered_profile=args.profile,
        **{key: result[key] for key in ("status", "cases", "calls", "frames", "owner_observations")}),
        sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
