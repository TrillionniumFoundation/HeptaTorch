#!/usr/bin/env python3
"""Supervise one real migrated270 run, or purely reread its complete records.

The execute phase retains the original 1800-second process-tree supervisor.
The reread phase starts neither a native process nor Torch; it repeats all
original physical predicates and all three complete recorded owned lifetimes.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build-directory", "torch-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("expected-config-sha256", "expected-build-sha256",
                 "expected-inherited-contract-sha256", "expected-owned-contract-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--phase", choices=("execute", "reread"), required=True)
    parser.add_argument("--replay-output", type=Path)
    parser.add_argument("--output-report", type=Path)
    args = parser.parse_args()
    core.need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
        and sys.dont_write_bytecode and sys.version_info[:2] == (3, 12),
        "unchanged isolated CPython3.12 supervisor with assertions")
    repository, directory, torch_python, output = (
        path.absolute() for path in (args.repository, args.build_directory, args.torch_python, args.output))
    core.need(repository.resolve(strict=True) == repository
        and directory.resolve(strict=True) == directory, "canonical actual repository and cold build")
    core.need(output.parent.resolve(strict=True) == output.parent
        and not output.is_relative_to(repository), "independent canonical qualification root")
    core.need(torch_python.parent.resolve(strict=True) == torch_python.parent
        and torch_python.is_file(), "explicit actual private Torch interpreter")
    if args.phase == "execute":
        core.need(args.replay_output is None and args.output_report is None and not os.path.lexists(output),
            "new unique native execution namespace")
        core.need(shutil.disk_usage(output.parent).free >= 512 << 20, "original full-record free-space floor")
        output.mkdir()
        (output / "execution").mkdir()
        replay_output, report_path = output / "physical-replay", output / "qualification.json"
    else:
        core.need(output.resolve(strict=True) == output and output.is_dir()
            and args.replay_output is not None and args.output_report is not None,
            "original actual evidence and independent pure-result outputs")
        replay_output, report_path = args.replay_output.absolute(), args.output_report.absolute()
        for path in (replay_output, report_path):
            core.need(path.parent.resolve(strict=True) == path.parent and not os.path.lexists(path)
                and not path.is_relative_to(repository) and not path.is_relative_to(output)
                and not path.is_relative_to(directory), "new exclusive pure-only output")
    group, process_directory = output / "entry", output / "execution"
    result = dict(schema="heptatorch.public-state.default270.supervised.v1", status="RUNNING",
        phase=args.phase, actual_argv=list(sys.argv), actual_orig_argv=list(sys.orig_argv),
        interpreter=str(Path(sys.executable).resolve()), Python=sys.version,
        source_sha256=core.SOURCE, original_cases=270, unchanged_consumers=267,
        migrated_SGD_consumers=3, original_refusals=14, original_SGD_steps=18,
        Version_exceptions_allowed=0, old283_history="PRESERVED_DIFFERENT_API",
        all35_qualification=False, default_application_changed=False, old64866_replayed=False,
        entry_process_started=False, native_started=None, Torch_started=None, native_or_Torch_executed_by_rereader=False)
    failure = None
    context = None
    try:
        context = core.source_admission(repository, args.expected_config_sha256,
            args.expected_inherited_contract_sha256, args.expected_owned_contract_sha256)
        config, frozen, entry, _, _, gate, bound = context
        bound.bind(torch_python.resolve(strict=True))
        built, bodies = gate.bind_build(directory, args.expected_build_sha256, bound)
        core.need(len(bodies) == 2090, "entire actual same-run source body population")
        actual_authority = core.authority(repository, config, entry, directory, built, bound)
        result.update(source_inputs_before=frozen, admission_before=built, actual_authority=actual_authority,
            complete_scope=config["scope"], source_contract=core.pin(core.stable(core.HERE / "config.json")[0]))
        wanted = core.command(repository, config, torch_python, directory, args.expected_build_sha256,
                              args.expected_inherited_contract_sha256,
                              args.expected_owned_contract_sha256, group)
        result["command"] = wanted
        if args.phase == "execute":
            process = core.checked_module(repository, "tests/current_runtime_process.py",
                                           "public_state_original_process_supervisor", config)
            actual = process.execute(wanted, process_directory, 1800, cwd=repository)
            result["runner"] = actual
            result["entry_process_started"] = actual.get("started") is True
            gate.read_runner(process_directory, actual, wanted, bound)
        else:
            original_raw, original_record = core.stable(output / "qualification.json")
            original = json.loads(original_raw)
            core.need(original["schema"] == result["schema"]
                and original["phase"] == "execute"
                and original["status"] == "PASS_SUPERVISED_CURRENT270_PUBLIC_STATE_MIGRATION"
                and original["error"] is None and original["command"] == wanted
                and original["source_inputs_before"] == frozen and original["admission_before"] == built
                and original["actual_authority"] == actual_authority
                and original["native_started"] is True and original["Torch_started"] is True
                and original["changed_inputs"] == []
                and original["Version_exceptions_allowed"] == 0
                and original["old64866_replayed"] is False,
                "whole original newly supervised result, no numerical qualification transfer")
            result["original_supervised_report"] = core.pin(original_raw)
            result["original_supervised_physical_record"] = original_record
            result["runner"] = json.loads(bound.bind(process_directory / "runner.json"))
            core.need(result["runner"] == original["runner"], "same actual original supervisor receipt")
        reader = core.checked_module(repository, core.OUTER + "/read_records.py",
                                      "public_state_complete_physical_reader", config)
        physical = reader.read_complete(repository, directory, args.expected_build_sha256,
            args.expected_inherited_contract_sha256, args.expected_owned_contract_sha256,
            group, process_directory, wanted, replay_output, context, built)
        if args.phase == "reread":
            core.need(physical == original["physical_readback"],
                "whole second independent physical replay result equals original supervisor replay")
        if args.phase == "reread":
            core.need(core.stable(output / "qualification.json") == (original_raw, original_record),
                "whole original supervisor report unchanged through independent physical replay")
        result["physical_readback"] = physical
        result["comparison"] = physical["complete_comparison"]
        result["native_started"] = result["Torch_started"] = args.phase == "execute"
        core.need(gate.bind_build(directory, args.expected_build_sha256, bound)[0] == built,
            "both complete120-artifact cold builds unchanged after the entire run or reread")
        current = core.inputs(repository, args.expected_config_sha256)[1]
        core.need(current == frozen and bound.recheck() == [], "complete source and original data identity")
        result.update(status=("PASS_SUPERVISED_CURRENT270_PUBLIC_STATE_MIGRATION"
                              if args.phase == "execute" else "PASS_PURE_CURRENT270_PUBLIC_STATE_REREAD"),
            source_inputs_after=current, changed_inputs=[], all_original_partial_outputs_preserved=True)
    except BaseException as caught:
        failure = dict(type=type(caught).__name__, message=str(caught), traceback=traceback.format_exc())
        result.update(status="FAIL_PUBLIC_STATE270_" + args.phase.upper(), error=failure)
        if args.phase == "execute" and (process_directory / "runner.json").is_file():
            try:
                actual_runner = core.stable(process_directory / "runner.json")[0]
                result["runner"] = json.loads(actual_runner)
                result["entry_process_started"] = result["runner"].get("started") is True
                result["original_runner_receipt"] = core.pin(actual_runner)
            except BaseException as receipt_error:
                result["partial_receipt_error"] = repr(receipt_error)
        traceback.print_exc(file=sys.stderr)
    finally:
        result["error"] = failure
        result["all_original_partial_outputs_preserved"] = True
        if context is not None:
            try:
                current = core.inputs(repository, args.expected_config_sha256)[1]
                if current != context[1]:
                    result["status"] = "FAIL_PUBLIC_STATE270_CHANGED_SOURCES"
                    result["source_inputs_after"] = current
                result["changed_inputs"] = context[-1].recheck()
                if result["changed_inputs"]:
                    result["status"] = "FAIL_PUBLIC_STATE270_CHANGED_INPUTS"
            except BaseException as caught:
                result["status"] = "FAIL_PUBLIC_STATE270_FINAL_RECHECK"
                result["final_recheck_error"] = dict(type=type(caught).__name__, message=str(caught),
                                                     traceback=traceback.format_exc())
        core.put(report_path, core.encode(result), 0o600)
        print(json.dumps({key: result.get(key) for key in
            ("schema", "status", "phase", "source_sha256", "original_cases", "unchanged_consumers",
             "migrated_SGD_consumers", "original_refusals", "original_SGD_steps",
             "Version_exceptions_allowed", "old283_history", "native_started", "Torch_started",
             "old64866_replayed", "error")}, sort_keys=True), flush=True)
    return 0 if result["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
