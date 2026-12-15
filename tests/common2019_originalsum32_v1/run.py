#!/usr/bin/env python3
"""Run all original Sum32 cases on the fully admitted common2019 image."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load_source():
    path = HERE / "source.py"
    module = types.ModuleType("originalsum32_complete_source_admission")
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-directory", type=Path)
    parser.add_argument("--expected-build-sha256")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--prepare-fixtures-only", action="store_true")
    args = parser.parse_args()
    source = load_source()
    source.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                "isolated interpreter with every original assertion enabled")
    source.need(args.prepare_fixtures_only or (args.build_directory is not None
                                             and args.expected_build_sha256 is not None),
                "the exact complete build is required for all32 native cases")
    out = args.output.resolve()
    source.need(out != ROOT and out != HERE and not HERE.is_relative_to(out),
                "independent output directory")
    out.mkdir(parents=True, exist_ok=False)
    inputs = source.Inputs()
    started = time.monotonic()
    result = dict(schema="heptatorch.common2019.original-sum32.qualification.v1",
                  status="FAIL", case_count=32, reference_event_count=626,
                  native_executed=False, Torch_executed=False, compiler_executed=False,
                  old_PASS_transferred=False, schema_closure=False,
                  full_project_status="HOLD", full_pytorch_rewrite_complete=False)
    bridge = None
    exit_code = 1
    try:
        inverse = source.verify(inputs)
        source.dump(out / "source-inverse.json", inverse)
        fixed_path = ROOT / "tests/current_runtime_fixtures.py"
        fixed = source.load(fixed_path, inputs.bind(fixed_path, source.FROZEN_SHA[str(fixed_path.relative_to(ROOT))]),
                            "originalsum32_unchanged_fixtures")
        baseline = fixed.restore_baseline(ROOT, out / "frozen700", inputs)
        legacy = fixed.verify_legacy_sources(ROOT, baseline, inputs)
        source.dump(out / "legacy-whole-source-inverse.json", legacy)
        fixture_path = HERE / "fixture_gate.py"
        fixture = source.load(fixture_path, inputs.bind(fixture_path), "originalsum32_retained_fixture_gate")
        restoration = fixture.Fixtures()
        restoration.cache, restoration.inputs, restoration.output = {}, inputs, out
        shared = restoration.shared()
        result.update(original_legacy_whole_source_inverse=True, shared_reference_files=113,
                      shared_reference_payload_bytes=47548385,
                      complete_worker_inverse=inverse["complete_worker_inverse"],
                      predicate_edits=[])
        if args.prepare_fixtures_only:
            result["status"] = "PREPARED_ORIGINAL_FIXTURES_NOT_RUN"
            exit_code = 0
        else:
            bridge_path = HERE / "build_bridge.py"
            bridge = source.load(bridge_path, inputs.bind(bridge_path), "originalsum32_full2019_bridge")
            supervisor_path = ROOT / "tests/current_runtime_process.py"
            supervisor = source.load(supervisor_path,
                inputs.bind(supervisor_path, source.FROZEN_SHA[str(supervisor_path.relative_to(ROOT))]),
                "originalsum32_unchanged_process_supervisor")
            process = out / "process"
            process.mkdir()
            native = out / "native"
            command = [sys.executable, "-I", "-S", "-B", str(HERE / "worker.py"),
                       "--build-directory", str(args.build_directory.resolve(strict=True)),
                       "--expected-build-sha256", args.expected_build_sha256,
                       "--original-source", str(shared / "original32-source"),
                       "--parent-source", str(shared / "parent-native32-source"),
                       "--reference-source", str(shared / "reference32-source"),
                       "--reference", str(shared / "reference32/actual.json"),
                       "--output", str(native)]
            source.dump(process / "request.json", dict(argv=command, cwd=str(ROOT), timeout_seconds=3600,
                                                        complete_original_32_case_population=True))
            result["native_executed"] = None
            receipt = supervisor.execute(command, process, 3600, cwd=ROOT, mirror_stderr=False)
            result["process_receipt"] = receipt
            numerical = None
            if (native / "report.json").is_file():
                numerical = json.loads(inputs.bind(native / "report.json"))
                result["native_executed"] = numerical["native_executed"]
            source.need(receipt["started"] is True and receipt["exit_code"] == 0
                        and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                        and not receipt.get("timed_out", False) and not receipt["forced_cleanup"]
                        and receipt.get("cleanup_errors") == []
                        and receipt.get("running_descendants_after_cleanup") == [],
                        "complete original32 supervisor exit and both streams, without timeout or cleanup")
            source.need(numerical is not None, "the actual complete original32 report exists")
            population = fixture.qualify_sum32(numerical, args.expected_build_sha256)
            result.update(status="PASS_FULL_ORIGINAL_SUM32_ON_COMMON2019", native_executed=True,
                          original_qualifier_result=population, source_sha256=bridge.SOURCE_SHA,
                          native_sha256=bridge.NATIVE_SHA, functions=bridge.FUNCTIONS, units=bridge.UNITS,
                          actual_build_sha256=args.expected_build_sha256,
                          all32_native_EOF=True, completed_reference_events=626,
                          original_report=str(native / "report.json"),
                          original_report_sha256=hashlib.sha256(inputs.bind(native / "report.json")).hexdigest())
            exit_code = 0
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error),
                                               traceback=traceback.format_exc()))
    finally:
        before_path = out / "native/complete2019-build-before.json"
        if bridge is not None and before_path.is_file():
            try:
                before = json.loads(inputs.bind(before_path))
                after = bridge.admit(args.build_directory, args.expected_build_sha256, inputs.bind)
                source.dump(out / "complete2019-build-after.json", after)
                source.need(before == after, "every complete2019 artifact, child and ancestor unchanged after Sum32")
                result.update(complete_build_binding_before_and_after_equal=True,
                              complete_current_native_artifacts=117,
                              complete_parent_and_child_ancestry_rechecked=True)
            except BaseException as error:
                result.update(status="FAIL", final_build_error=dict(type=type(error).__name__,
                              message=str(error), traceback=traceback.format_exc()))
                exit_code = 1
        elif not args.prepare_fixtures_only:
            result["complete_build_binding_before_and_after_equal"] = False
            result["status"], exit_code = "FAIL", 1
        errors = inputs.recheck()
        result.update(checked_inputs=inputs.rows, all_inputs_unchanged=not errors,
                      input_recheck_errors=errors, elapsed_seconds=time.monotonic() - started)
        if errors:
            result["status"], exit_code = "FAIL", 1
        source.dump(out / "report.json", result)
    print(json.dumps(dict(status=result["status"], cases=32, reference_events=626,
                          native_executed=result["native_executed"], report=str(out / "report.json")),
                     sort_keys=True), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

