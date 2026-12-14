#!/usr/bin/env python3
"""Supervise fresh original24 execution and complete raw replay without changing old gates."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import support
from qualify import producer_inventory

SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=HERE.parents[1])
    args = parser.parse_args()
    support.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                 and sys.flags.dont_write_bytecode, "isolated current execution coordinator")
    repository = args.repository.resolve(strict=True)
    binary, build_report, reference = (p.resolve(strict=True) for p in
                                        (args.binary, args.build_report, args.reference))
    supervisor = repository / "tests/current_runtime_process.py"
    support.need(support.identity(supervisor)["sha256"] == SUPERVISOR_SHA,
                 "unchanged complete process-tree supervisor")
    process = support.load(supervisor, "original_complete_native24_process_supervisor")
    inventory = producer_inventory()
    inventory["run.py"] = support.identity(HERE / "run.py")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    for name in inventory:
        target = output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((HERE / name).read_bytes())
    support.need(inventory == {name: support.identity(output / "producer" / name) for name in inventory},
                 "complete fresh executed producer copies")
    records = []
    report = dict(schema="heptatorch.typed-view-vjp-common.supervised-native24.v1", status="RUNNING",
                  producer_files=inventory, supervisor=support.identity(supervisor), processes=records,
                  full_pytorch_rewrite_complete=False)

    def run(label, arguments):
        destination = output / "processes" / label
        destination.mkdir(parents=True)
        command = [sys.executable, "-I", "-S", "-B", *arguments]
        result = process.execute(command, destination, 900, cwd=repository)
        records.append(dict(stage=label, receipt=str(destination / "runner.json"),
                            receipt_identity=support.identity(destination / "runner.json")))
        support.need(result["started"] and result["exit_code"] == 0
                     and result["stdout_EOF"] and result["stderr_EOF"]
                     and not result.get("timed_out") and not result.get("execution_error")
                     and not result["forced_cleanup"] and not result["cleanup_errors"]
                     and not result["running_descendants_after_cleanup"], (label, "complete clean supervised process"))
        for channel in ("stdout", "stderr"):
            support.need(support.identity(destination / ("runner." + channel))
                         == dict(bytes=result[channel + "_bytes"], sha256=result[channel + "_sha256"]),
                         "whole supervised process stream")

    try:
        run("native24", [str(output / "producer/qualify.py"), "--repository", str(repository),
                        "--binary", str(binary), "--build-report", str(build_report),
                        "--reference", str(reference), "--output", str(output / "native")])
        run("raw-replay", [str(output / "producer/read_record.py"), "--record", str(output / "native"),
                          "--output", str(output / "replay.json")])
        native = json.loads((output / "native/report.json").read_bytes())
        replay = json.loads((output / "replay.json").read_bytes())
        support.need(native["status"] == "PASS_ORIGINAL24_COMMON1988_NATIVE_GATES"
                     and replay["status"] == "PASS_COMPLETE_ORIGINAL24_RAW_REPLAY"
                     and native["actual_counts"] == replay["actual_counts"]
                     and native["frames"] == replay["frames"] == 324
                     and replay["native_record"] == support.identity(output / "native/report.json"),
                     "actual native execution and exact complete raw replay agree")
        support.need(inventory == {name: support.identity(output / "producer" / name) for name in inventory}
                     == {name: support.identity(HERE / name) for name in inventory},
                     "all original/current source and executed producer files unchanged")
        support.need(report["supervisor"] == support.identity(supervisor), "whole process supervisor unchanged")
        report.update(status="PASS_SUPERVISED_ORIGINAL24_COMMON1988_WITH_COMPLETE_RAW_REPLAY",
                      source_sha256=support.SOURCE_SHA, native_sha256=support.NATIVE_SHA,
                      native_report=support.identity(output / "native/report.json"),
                      replay_report=support.identity(output / "replay.json"),
                      actual_counts=native["actual_counts"], frames=324, original_reference_cases=24,
                      complete_native_execution_and_raw_replay=True,
                      native_executed=True, full_build_bound_before_and_after=True,
                      complete_fresh_reference_bound_before_and_after=True,
                      original24_cases_and_predicates_unchanged=True,
                      other_runtime_acceptance_inherited=False,
                      explicit_seeded_VJP_executed=True, automatic_backward=False, native_allocator_failures_executed=False)
    except BaseException as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        support.dump(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], actual_counts=report["actual_counts"], frames=324),
                     sort_keys=True))


if __name__ == "__main__":
    main()
