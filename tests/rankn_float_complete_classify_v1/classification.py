#!/usr/bin/env python3
"""Execute or replay every frozen classification on one complete successor."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("complete_classification_adapter", HERE / "adapters.py")
a = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a)


def counts(result):
    a.need(result["cases"] == 564 and result["calls"] == 3384
           and result["frames"] == 5676 and result["owner_observations"] == 5640,
           "all frozen classification inputs, calls, frames and Owners")


def run(profile, binary, build_report, reference, output):
    before = a.begin(reference)
    native = a.selected("native.py", profile)
    previous = sys.argv
    sys.argv = [str(a.ORIGINAL / "native.py"), "--binary", str(binary),
                "--build-report", str(build_report), "--reference", str(reference),
                "--output", str(output)]
    try:
        native.main()
    finally:
        sys.argv = previous
    result = json.loads((output / "report.json").read_text())
    counts(result)
    a.need(result["status"] == "PASS_NATIVE_FLOAT_CLASSIFICATIONS"
           and result["complete_fixed_population"] is True and len(result["sessions"]) == 36,
           "original complete population without a smoke limit")
    a.retain(output, profile, "classification", before, reference)
    return result


def replay(profile, execution, build_report, reference):
    receipt = a.verify(execution, profile, "classification", reference)
    original = a.selected("replay.py", profile)
    result = original.verify(execution, build_report, reference)
    counts(result)
    a.need(result["status"] == "PASS_FLOAT_CLASSIFICATIONS_PHYSICAL_REPLAY"
           and result["native_children"] == 36 and result["all_original_frames_and_owners_consumed"],
           "complete original physical replay")
    a.need(a.verify(execution, profile, "classification", reference) == receipt,
           "unchanged complete evidence throughout replay")
    return a.replay_receipt(result, receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--binary", type=Path)
    mode.add_argument("--replay", type=Path)
    for name in ("build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    build, reference, output = (getattr(args, name).resolve() for name in ("build_report", "reference", "output"))
    if args.binary:
        result = run(args.profile, args.binary.resolve(), build, reference, output)
    else:
        result = replay(args.profile, args.replay.resolve(), build, reference)
        a.save(output, result)
    print(json.dumps({key: result[key] for key in ("status", "cases", "calls", "frames", "owner_observations")},
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
