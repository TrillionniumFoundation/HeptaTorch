#!/usr/bin/env python3
"""Execute the unchanged original2440 four-leaf refusal matrix and its complete physical replay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_COMMON = HERE / "common.py"
_RAW = _COMMON.read_bytes()
if hashlib.sha256(_RAW).hexdigest() != "7f9521834e09caa0aab65a00f7160ceb4e7dddee8205c3c9d6c3cdd730107b18":
    raise ValueError("whole original2440 refusal orchestration")
_SPEC = importlib.util.spec_from_file_location(__name__ + "_common", _COMMON)
common = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = common
exec(compile(_RAW, str(_COMMON), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _COMMON.read_bytes() != _RAW:
    raise ValueError("complete original2440 orchestration changed during load")
need, identity, canonical = common.need, common.identity, common.canonical
import traceback


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "candidate", "preflight", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated host -I -S -B")
    binary, candidate, preflight = [getattr(args, name).resolve(strict=True)
                                   for name in ("binary", "candidate", "preflight")]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = common.reference.Inputs()
    guard = common.own_module("check")
    report = dict(schema="heptatorch.original2440-refusal.supervised-native.v1", status="RUNNING",
        qualification_scope="original2440_four_noncontiguous_refusal_lifetimes_only",
        stages=[], planned_stages=2, original_negative_source_changed=False,
        all_original_3104_numerical_cases_executed_here=False,
        old_native_qualification_transferred=False, original_failure_reclassified=False,
        current2487_qualification_transferred=False, public_qualification="HOLD",
        full_pytorch_rewrite_complete=False)
    try:
        before = guard.check()
        need(inputs.json(preflight) == before, "entire independent preflight is reproduced")
        actual = common.census(sys.modules[__name__])
        common_code = common.census(common)
        build = common.bind(binary, candidate)
        plan, selected = common.original_plan(binary, candidate, output)
        report.update(complete_source_preflight=before, build=build,
            complete_original_six_stage_registry=plan, selected_original_stages=selected,
            actual_entry_CodeTypes=actual, actual_common_CodeTypes=common_code,
            preflight=identity(inputs.read(preflight)))
        first = common.run_original(binary, candidate, output, "negative-native")
        report["stages"].append(first)
        native_root = output / "negative-native"
        native = common.report_contract(inputs.json(native_root / "report.json"), build, True)
        original_files = common.negative.inventory(native_root)
        print(canonical(dict(stage=first["name"], status=first["actual_status"], completed=1, planned=2)), flush=True)
        second = common.run_original(binary, candidate, output, "negative-replay", native_root)
        report["stages"].append(second)
        pure = common.report_contract(inputs.json(output / "negative-replay/report.json"), build, False)
        common.same_original_results(native, pure)
        need(pure["original_files"] == original_files == common.negative.inventory(native_root),
             "every original native evidence byte retained through full physical replay")
        for stage in report["stages"]:
            full = common.arguments(binary, candidate, output, stage["name"],
                                    native_root if stage["name"] == "negative-replay" else None)
            common.stage_receipt(stage, output, inputs, full)
        need(common.bind(binary, candidate) == build and guard.check() == before
             and common.census(sys.modules[__name__]) == actual
             and common.census(common) == common_code,
             "entire four-cold binding, source guards and live CodeTypes unchanged")
        report.update(status="PASS_ORIGINAL2440_FOUR_NATIVE_REFUSAL_LIFETIMES_AND_COMPLETE_REPLAY",
            post_execution_build=build, all_inputs_unchanged=True,
            complete_original_native_inventory=original_files,
            complete_native_report=identity(inputs.read(native_root / "report.json")),
            complete_pure_report=identity(inputs.read(output / "negative-replay/report.json")),
            cases=4, actual_native_child_processes=4, host_supervised_processes=2,
            unsupported_domain_refusals=24, late_rollbacks=12, stale_permission_refusals=8,
            rollback_frames=44, frames=native["frames"], owner_observations=native["owner_observations"],
            all_four_native_lifetimes_and_physical_replays_complete=True,
            all84_words_and_eight_tables_retained=True,
            all_original_request_domains_retained=True,
            native_executed=True, Torch_executed=False,
            independent_final_readback_required=True, runtime_qualified=False,
            complete_inputs=inputs.recheck())
    except BaseException as exc:
        report.update(status="FAIL_ORIGINAL2440_REFUSAL_ROUTE",
                      exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        common.reference.dump(output / "report.json", report)
    print(canonical({key:report[key] for key in
        ("status", "cases", "actual_native_child_processes", "host_supervised_processes",
         "unsupported_domain_refusals", "late_rollbacks", "stale_permission_refusals",
         "frames", "owner_observations", "rollback_frames", "independent_final_readback_required")}))


if __name__ == "__main__":
    main()
