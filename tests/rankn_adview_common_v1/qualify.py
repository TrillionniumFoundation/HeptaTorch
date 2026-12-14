#!/usr/bin/env python3
"""Run the unchanged original four AD-view gates on fully bound common1972."""
import argparse
import collections
import json
import os
from pathlib import Path
import signal
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import support
import reference_binding

PRODUCERS = ("support.py", "reference.py", "collect.py", "reference_binding.py",
             "qualify.py", "read_record.py", "original-manifest.json")


def producer_inventory():
    result = {name: support.identity(HERE / name) for name in PRODUCERS}
    for name, row in support.original_inventory()["files"].items():
        result["original/" + name] = {key: row[key] for key in ("bytes", "sha256")}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=HERE.parents[1])
    args = parser.parse_args()
    support.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                 and sys.flags.dont_write_bytecode, "isolated original gate with all assertions")
    binary = args.binary.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    producer = producer_inventory()
    framework = support.framework()
    rows = framework.cases.source()
    plan = framework.cases.plan()
    raw_reader = support.load(HERE / "original/replay.py", "common_adview_original_raw_replay")
    report = dict(schema="heptatorch.rankn-adview-common.native4.v1", status="RUNNING",
                  source_sha256=support.SOURCE_SHA, native_sha256=support.NATIVE_SHA,
                  opcodes={str(key): value for key, value in support.OPCODES.items()},
                  original_plan=plan, producers=producer, children=[], files={},
                  native_executed=False, full_pytorch_rewrite_complete=False)
    current = None
    try:
        build = support.bind(args.repository, args.build_report, binary)
        reference = reference_binding.bind(args.reference)
        report.update(build=build, reference=reference)
        counts = collections.Counter()
        for row in rows:
            name = "case-" + str(row["index"])
            current = framework.native.CapturedRun(framework.wire, framework.observe, binary, output / name)
            report["native_executed"] = True
            final = framework.gate.execute_case(current, row)
            current.finish()
            census = {str(path.relative_to(output)): support.file_record(path)
                      for path in sorted((output / name).rglob("*")) if path.is_file()}
            report["files"].update(census)
            child = dict(name=name, path=name, geometry_index=row["index"],
                         frames=len(current.frames), owner_observations=len(current.owners),
                         owner_objects=len(current.owner_objects), exit_code=current.session.poll(),
                         native_sha256=current.session.binary_sha256,
                         rollback_bytes=current.rollback_bytes, readonly_bytes=current.readonly_bytes,
                         files={name_: census[name + "/" + name_] for name_ in sorted(raw_reader.PRINCIPAL)},
                         final=final)
            report["children"].append(child)
            counts.update(final["actual_counts"])
            current = None
        wanted = dict(snapshots=88, AD_view_snapshots=18, noAD_snapshots=70,
                      tensors_created=20, tensors_released=20, successful_fill_calls=2,
                      AD_view_grad_refusals=2, late_create_rollbacks=4, committed_views=4,
                      base_first_orders=2, view_first_orders=2, lazy_refreshes=2)
        support.need(dict(counts) == wanted and len(report["children"]) == 4
                     and sum(row["frames"] for row in report["children"]) == 72,
                     "complete original four-case denominators and every finite control")
        support.need(support.bind(args.repository, args.build_report, binary) == build,
                     "entire build and source ancestry unchanged after real execution")
        support.need(reference_binding.bind(args.reference) == reference,
                     "entire fresh original48 reference evidence unchanged")
        support.need(producer_inventory() == producer, "all executed original and current producer sources unchanged")
        report.update(status="PASS_ORIGINAL4_COMMON1972_NATIVE_GATES",
                      actual_counts=dict(counts), original_reference_cases=48,
                      original_snapshot_fields=88 * 17, frames=72,
                      complete_original_gate_and_observers_unmodified=True,
                      actual_new_opcodes_retained_in_raw_frames=True,
                      complete_build_binding_before_and_after=True,
                      all_original_Tensor_Storage_Version_geometry_and_reclamation_checks=True,
                      all_full_Owner_rollback_checks=True,
                      numerical_backward_executed=False,
                      native_allocator_failures_executed=False,
                      raw_replay_required_separately=True,
                      other_1952_runtime_acceptance_inherited=False)
    except BaseException as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error),
                      traceback=traceback.format_exc())
        if current is not None:
            try:
                exit_code = current.failure()
                if exit_code is None:
                    os.kill(current.session.pid, signal.SIGKILL)
                    until = time.monotonic() + 5
                    while current.session.poll() is None and time.monotonic() < until:
                        time.sleep(.01)
                report["failed_child_exit_code"] = current.session.poll()
            except BaseException:
                report["cleanup_error"] = traceback.format_exc()
        raise
    finally:
        support.dump(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], actual_counts=report["actual_counts"], frames=72),
                     sort_keys=True))


if __name__ == "__main__":
    main()
