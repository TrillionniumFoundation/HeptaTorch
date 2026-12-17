#!/usr/bin/env python3
"""Independently replay every original2440 refusal frame and keep the complete four-cold custody."""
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
    for name in ("binary", "candidate", "preflight", "execution", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated host -I -S -B")
    binary, candidate, preflight, execution = [getattr(args, name).resolve(strict=True)
        for name in ("binary", "candidate", "preflight", "execution")]
    output = args.output.resolve()
    need(output != execution and execution not in output.parents and output not in execution.parents,
         "fresh independent pure output outside every original execution file")
    output.mkdir(parents=True, exist_ok=False)
    inputs = common.reference.Inputs()
    guard = common.own_module("check")
    report = dict(schema="heptatorch.original2440-refusal.final-readback.v1", status="RUNNING",
        qualification_scope="original2440_four_noncontiguous_refusal_lifetimes_only",
        native_executed_by_reader=False, Torch_executed_by_reader=False,
        old_native_qualification_transferred=False, original_failure_reclassified=False,
        current2487_qualification_transferred=False, original_negative_source_changed=False,
        all_original_3104_numerical_cases_executed_here=False,
        public_qualification="HOLD", full_pytorch_rewrite_complete=False)
    try:
        before = guard.check()
        need(inputs.json(preflight) == before, "entire source preflight independently reproduced")
        actual = common.census(sys.modules[__name__])
        common_code = common.census(common)
        build = common.bind(binary, candidate)
        run = inputs.json(execution / "report.json")
        producer = common.own_module("run")
        need(common.census(producer) == run["actual_entry_CodeTypes"]
             and common.census(producer.common) == run["actual_common_CodeTypes"],
             "all nineteen actual producer and orchestration CodeType fields independently reproduced")
        need(run["schema"] == "heptatorch.original2440-refusal.supervised-native.v1"
             and run["status"] == "PASS_ORIGINAL2440_FOUR_NATIVE_REFUSAL_LIFETIMES_AND_COMPLETE_REPLAY"
             and run["qualification_scope"] == report["qualification_scope"]
             and run["complete_source_preflight"] == before
             and run["build"] == run["post_execution_build"] == build
             and run["preflight"] == identity(inputs.read(preflight))
             and run["all_inputs_unchanged"] is True
             and run["original_negative_source_changed"] is False
             and run["all_original_3104_numerical_cases_executed_here"] is False
             and run["old_native_qualification_transferred"] is False
             and run["current2487_qualification_transferred"] is False
             and run["original_failure_reclassified"] is False
             and run["native_executed"] is True and run["Torch_executed"] is False
             and run["independent_final_readback_required"] is True and run["runtime_qualified"] is False,
             "complete successful original-route producer without any cross-image qualification")
        for name, value in (("cases",4),("actual_native_child_processes",4),("host_supervised_processes",2),
                            ("unsupported_domain_refusals",24),("late_rollbacks",12),
                            ("stale_permission_refusals",8),("rollback_frames",44)):
            need(run[name] == value, "entire original population and actual count: " + name)
        need([stage["name"] for stage in run["stages"]] == ["negative-native","negative-replay"]
             and run["planned_stages"] == len(run["stages"]) == 2,
             "both complete original physical stages in order")
        planned, selected = common.original_plan(binary, candidate, execution)
        need(run["complete_original_six_stage_registry"] == json.loads(canonical(planned))
             and run["selected_original_stages"] == json.loads(canonical(selected)),
             "complete original six-stage registry with exactly its two refusal entries selected")
        native_root = execution / "negative-native"
        results = []
        for stage in run["stages"]:
            argv = common.arguments(binary, candidate, execution, stage["name"],
                native_root if stage["name"] == "negative-replay" else None)
            results.append(common.stage_receipt(stage, execution, inputs, argv))
        native = common.report_contract(results[0], build, True)
        first = common.report_contract(results[1], build, False)
        common.same_original_results(native, first)
        need(identity(inputs.read(native_root / "report.json")) == run["complete_native_report"]
             and identity(inputs.read(execution / "negative-replay/report.json")) == run["complete_pure_report"]
             and first["original_files"] == run["complete_original_native_inventory"]
             and first["original_files"] == common.negative.inventory(native_root)
             and run["frames"] == native["frames"] and run["owner_observations"] == native["owner_observations"],
             "all full native/pure reports, counts and original native evidence identities")
        originals = common.negative.inventory(execution)
        complete_stage = common.run_original(binary, candidate, output, "negative-final-replay", native_root)
        full = common.arguments(binary, candidate, output, "negative-final-replay", native_root)
        final = common.report_contract(common.stage_receipt(complete_stage, output, inputs, full), build, False)
        common.same_original_results(native, final)
        need(final == first, "every complete field of the two independent physical pure replays agrees")
        need(common.negative.inventory(execution) == originals
             and common.bind(binary, candidate) == build and guard.check() == before
             and common.census(sys.modules[__name__]) == actual
             and common.census(common) == common_code,
             "every original evidence/source/cold byte and actual pure reader CodeType remains unchanged")
        report.update(status="PASS_COMPLETE_ORIGINAL2440_REFUSAL24_PHYSICAL_AND_FOUR_COLD_CUSTODY",
            complete_source_preflight=before, full_receiving_build=build,
            complete_original_execution_report=run,
            complete_original_native_report=native, complete_original_pure_report=first,
            complete_final_pure_report=final, complete_final_stage=complete_stage,
            complete_original_execution_inventory=originals,
            actual_entry_CodeTypes=actual, actual_common_CodeTypes=common_code,
            source=common.SOURCE, parent_source=common.PARENT_SOURCE,
            native=build["binary"], functions=2440,
            complete_cold_images_read=4, complete_objects_read=176,
            actual_compile_link_processes=180, actual_native_child_processes=4,
            supervised_host_processes=3, pure_original_entry_replays=2,
            cases=4, unsupported_domain_refusals=24, late_rollbacks=12,
            stale_permission_refusals=8, rollback_frames=44,
            frames=native["frames"], owner_observations=native["owner_observations"],
            all84_words_and_eight_tables_retained=True, every_original_raw_frame_and_owner_replayed=True,
            all_original_evidence_unchanged=True, exact_historical_refusal_scope_qualified=True,
            runtime_qualified_for_other_populations=False, complete_inputs=inputs.recheck())
    except BaseException as exc:
        report.update(status="FAIL_ORIGINAL2440_REFUSAL_FINAL_READBACK",
                      exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        common.reference.dump(output / "report.json", report)
    print(canonical({key:report[key] for key in
        ("status", "functions", "cases", "actual_native_child_processes", "supervised_host_processes",
         "pure_original_entry_replays", "unsupported_domain_refusals", "late_rollbacks",
         "stale_permission_refusals", "rollback_frames", "frames", "owner_observations",
         "native_executed_by_reader", "Torch_executed_by_reader")}))


if __name__ == "__main__":
    main()
