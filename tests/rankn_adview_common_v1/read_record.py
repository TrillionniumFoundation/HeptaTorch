#!/usr/bin/env python3
"""Replay every original gate against actual saved frames and complete Owner objects."""
import argparse
import collections
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import support
from qualify import producer_inventory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    support.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                 and sys.flags.dont_write_bytecode, "isolated complete raw replay")
    root = args.record.resolve(strict=True)
    support.need(not args.output.resolve().is_relative_to(root), "replay output outside immutable native evidence")
    producer = producer_inventory()
    report_identity = support.identity(root / "report.json")
    report = json.loads((root / "report.json").read_bytes())
    support.need(report["schema"] == "heptatorch.rankn-adview-common.native4.v1"
                 and report["status"] == "PASS_ORIGINAL4_COMMON1972_NATIVE_GATES"
                 and report["native_sha256"] == support.NATIVE_SHA
                 and report["source_sha256"] == support.SOURCE_SHA
                 and report["opcodes"] == {str(key): value for key, value in support.OPCODES.items()}
                 and report["producers"] == producer, "complete recorded common-runtime scope and producer identities")
    support.need(report["build"]["functions"] == 1972
                 and report["build"]["native_sha256"] == support.NATIVE_SHA
                 and report["build"]["source_sha256"] == support.SOURCE_SHA
                 and report["build"]["complete_build_custody_rechecked"]
                 and report["build"]["all_external_build_inputs_rechecked"]
                 and report["reference"]["original_cases"] == 48
                 and report["reference"]["wheel_members"] == 12567
                 and report["reference"]["complete_fresh_reference_custody"],
                 "explicit complete current build and original48 reference scope")
    framework = support.framework()
    original = support.load(HERE / "original/replay.py", "common_adview_unchanged_pure_replay")
    support.need(original.E.file_census(root) == set(report["files"]) | {"report.json"},
                 "complete native evidence census including every CAS object")
    support.need(report["original_plan"] == framework.cases.plan()
                 and [row["geometry_index"] for row in report["children"]] == [36, 37, 38, 39],
                 "unchanged original plan and every selected case exactly once")
    reconstructed = []
    counts = collections.Counter()
    for row, child in zip(framework.cases.source(), report["children"]):
        session = original.ReplaySession(root, child, report["files"], support.NATIVE_SHA)
        run = framework.native.CapturedRun(framework.wire, framework.observe, None,
                                           root / child["path"], session=session, persist=False)
        final = framework.gate.execute_case(run, row)
        run.finish()
        reconstructed.append(session.check_reconstruction(run, final, row["index"]))
        counts.update(final["actual_counts"])
    support.need(reconstructed == report["children"] and dict(counts) == report["actual_counts"]
                 and sum(row["frames"] for row in reconstructed) == report["frames"] == 72,
                 "every complete frame, Owner observation, structure and original gate result reconstructed")
    support.need(len(original.E.FILES) == len(report["files"])
                 and {str(Path(name).relative_to(root)) for name in original.E.FILES} == set(report["files"]),
                 "all and only complete recorded raw files consumed")
    for name, row in report["files"].items():
        original.E.compare_file_record(original.E.FILES[str(root / name)], row)
    support.need(producer_inventory() == producer and support.identity(root / "report.json") == report_identity,
                 "complete original replay producers and recorded report unchanged")
    result = dict(schema="heptatorch.rankn-adview-common.raw-replay.v1",
                  status="PASS_COMPLETE_ORIGINAL4_RAW_REPLAY", native_record=report_identity,
                  source_sha256=support.SOURCE_SHA, native_sha256=support.NATIVE_SHA,
                  actual_counts=dict(counts), frames=72, children=4,
                  files_consumed=len(report["files"]),
                  original_reference_cases=48,
                  original_gate_and_replay_readers_unmodified=True,
                  every_original_frame_and_Owner_object_consumed=True,
                  actual_new_opcodes_retained=True,
                  all_original_ownership_release_and_rollback_predicates_reexecuted=True,
                  replay_executable_or_torch_launched=False,
                  this_reader_is_not_an_independent_numerical_oracle=True,
                  full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    support.dump(args.output, result)
    print(json.dumps(dict(status=result["status"], actual_counts=result["actual_counts"], frames=72,
                          files_consumed=result["files_consumed"]), sort_keys=True))


if __name__ == "__main__":
    main()
