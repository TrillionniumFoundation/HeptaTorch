#!/usr/bin/env python3
"""Build a separate fresh3478 cold from a fully materialized source-only closure."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
CUSTODY_SHA256 = "901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"
DISK_FLOOR_BYTES = 20 * (1 << 30)
WORK_RESERVE_BYTES = 1 << 30
INITIAL_FREE_BYTES = DISK_FLOOR_BYTES + WORK_RESERVE_BYTES


def custody():
    path = HERE / "custody.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CUSTODY_SHA256:
        raise AssertionError("whole fixed custody helper")
    spec = importlib.util.spec_from_file_location("portable3478_cold_build_custody", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def disk_result(free_bytes, initial):
    K = custody()
    K.need(type(free_bytes) is int and free_bytes >= 0 and type(initial) is bool, "strict actual disk measurement")
    required = INITIAL_FREE_BYTES if initial else DISK_FLOOR_BYTES
    return {"free_bytes": free_bytes, "original_floor_bytes": DISK_FLOOR_BYTES, "work_reserve_bytes": WORK_RESERVE_BYTES if initial else 0, "required_free_bytes": required, "passed": free_bytes >= required}


def command_plan(prepared, source_package, output, expected_source_report, expected_consumer_lock, python_argv0):
    prepared, source_package, output = Path(prepared), Path(source_package), Path(output)
    source = prepared / "source"
    producer = source / "repository/tools/current_runtime/typed_overlap_training3476_v1"
    dense = source / "dense-support"
    partitioner = dense / "tools/current_runtime/integrated_is_set_to1317_v1"
    flags = [python_argv0, "-I", "-S", "-B"]
    commands = {}
    for phase in ("before", "after"):
        commands["source-" + phase] = {"argv": [*flags, str(HERE / "source_binding.py"), "--source-package", str(source_package), "--prepared", str(prepared), "--expected-source-report-sha256", expected_source_report, "--expected-lock-sha256", expected_consumer_lock, "--output", str(output / "source-replays" / phase / "result.json")], "timeout_seconds": 1200}
    commands["compose"] = {"argv": [*flags, str(producer / "compose.py"), "--left3476", str(source / "sources/source3476.hepta"), "--right2962", str(source / "sources/source2962.hepta"), "--base2960", str(source / "sources/source2960.hepta"), "--training3392", str(source / "sources/training3392.hepta"), "--basis", str(producer / "basis-join3470.py"), "--checker", str(producer / "basis-source-checker.py"), "--parser", str(producer / "basis-full-parser.py"), "--output", str(output / "composed")], "timeout_seconds": 1200}
    commands["partition"] = {"argv": [*flags, str(partitioner / "partition_portable.py"), "--runtime", str(output / "aggregate.hepta"), "--rng", str(partitioner / "rng03.hepta"), "--owners", str(partitioner / "owners.hepta"), "--name", "typed-leaf-overlap3478-v1", "--prefix", "hiaoverlap3478", "--output", str(output / "partition")], "timeout_seconds": 1200}
    commands["cold-native"] = {"argv": [*flags, str(dense / "tools/current_runtime/linker_image16_v1/portable.py"), "--manifest", str(output / "partition/manifest.json"), "--source-root", str(output / "partition"), "--compiler", str(source / "toolchain/compiler"), "--linker", str(source / "toolchain/linker_image16"), "--output", str(output / "native")], "timeout_seconds": 1800}
    old_argv = [str(producer / "build.py"), "--parent", str(source / "sources/source2962.hepta"), "--left3476", str(source / "sources/source3476.hepta"), "--base2960", str(source / "sources/source2960.hepta"), "--training3392", str(source / "sources/training3392.hepta"), "--compiler", str(source / "toolchain/compiler"), "--linker-image16", str(source / "toolchain/linker_image16"), "--repo-root", str(source / "repository"), "--native-support-root", str(dense), "--output", str(output)]
    return {"commands": commands, "original_builder_argv": old_argv, "cwd": str(source / "repository")}


def preflight(source_package, prepared, output, expected_report, expected_lock):
    K = custody()
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B and active assertions")
    source_package, prepared, output = Path(source_package), Path(prepared), Path(output)
    K.need(source_package.is_absolute() and source_package.resolve(strict=True) == source_package and prepared.is_absolute() and prepared.resolve(strict=True) == prepared, "canonical existing source inputs")
    K.need(output.is_absolute() and output.parent.resolve(strict=True) == output.parent and not output.exists() and not output.is_symlink(), "fresh independent cold output")
    K.need(not output.is_relative_to(prepared) and not output.is_relative_to(source_package) and not prepared.is_relative_to(output), "separate source and cold directories")
    _, inputs = K.bootstrap(HERE, expected_lock)
    lock, C, source_producers = K.source_package(source_package)
    report_raw, report_identity = C.read(prepared / "report.json", mode=0o644)
    K.need(type(expected_report) is str and C.pin(report_raw)["sha256"] == expected_report, "whole caller-selected source admission")
    report = C.parse_json(report_raw)
    K.need(report["status"] == "PASS_COMPLETE_PORTABLE3478_SOURCE_ONLY" and report["profile"] == "SOURCE_ONLY" and C.same(report["source"], K.SOURCE), "complete fixed source-only materialization")
    K.need(C.same(source_producers, report["producer_inputs"]), "same actual source producer identities")
    manifest_raw, _ = C.read(prepared / "source-manifest.json", lock["manifest"], 0o644)
    K.need(manifest_raw == C.read(source_package / "capsule-manifest.json", lock["manifest"], 0o644)[0], "whole fixed manifest")
    manifest = C.parse_json(manifest_raw)
    physical = C.census(prepared / "source", manifest["files"])
    K.need(len(physical) == 77 and C.same(physical, report["complete_source_inputs_before"]) and C.same(physical, report["complete_source_inputs_after"]), "all 77 source inputs retain current actual identities")
    K.need(report["historical_parent_native_binding"] == "NOT_EXECUTED_NOT_TRANSFERRED" and report["compiler_executed"] is False and report["qualification_transferred"] is False, "no prior cold or numerical admission imported")
    original = prepared / "source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    original_raw, _ = K.read(original)
    adapter = K.load(HERE / "builder_adapter.py", "portable3478_fresh_profile_source_derivation")
    derived, inverse = adapter.derive(original_raw)
    python_path = Path(sys.executable).resolve(strict=True)
    _, python_record = K.read(python_path)
    commands = command_plan(prepared, source_package, output, expected_report, expected_lock, sys.executable)
    plan = {"schema": "heptatorch.portable3478.source-derived-cold.plan.v1", "profile": K.PROFILE, "status": "SOURCE_PLAN_ONLY_NATIVE_NOT_STARTED", "source": K.SOURCE, "source_admission": report_identity, "source_package": str(source_package), "prepared": str(prepared), "consumer_package": str(HERE), "consumer_lock_sha256": expected_lock, "consumer_inputs": inputs, "source_producers": source_producers, "complete_source_input_count": len(physical), "original_direct_input_roles": 33, "whole_original_builder_inverse": inverse, "python_argv0": sys.executable, "python_executable": python_record, **commands, "units": 30, "planned_native_compile_and_link_processes": 31, "original_native_tool_timeout_seconds": 120, "original_disk_floor_bytes": DISK_FLOOR_BYTES, "initial_work_reserve_bytes": WORK_RESERVE_BYTES, "required_initial_free_bytes": INITIAL_FREE_BYTES, "current_disk_admission": disk_result(shutil.disk_usage(output.parent).free, True), "full_source_replay_performed_by_this_plan": False, "compiler_executed": False, "native_application_executed": False, "Torch_executed": False, "historical_parent_binding_executed": False, "historical_qualification_transferred": False, "runtime_qualified": False}
    return plan, derived, inverse, original_raw


def execute(source_package, prepared, output, expected_report, expected_lock):
    K = custody()
    source_package, prepared, output = Path(source_package), Path(prepared), Path(output)
    plan, derived, inverse, original_raw = preflight(source_package, prepared, output, expected_report, expected_lock)
    observations, source_processes = [], {}
    native_binding = None

    def floor(path, phase, initial):
        path = Path(path)
        row = dict(phase=phase, path=str(path), **disk_result(shutil.disk_usage(path).free, initial))
        observations.append(row)
        K.need(row["passed"] is True, "unchanged 20GiB disk floor and explicit 1GiB initial work reserve")
        return row

    floor(output.parent, "before-output", True)
    original_path = prepared / "source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    backend = types.ModuleType("portable3478_explicit_source_derived_original_builder")
    # This is the original producer path-resolution context, not a claim that
    # its unchanged file was executed. All different executed bytes are saved.
    backend.__file__ = str(original_path)

    def begin(out):
        K.need(out == output, "exact cold output selected before execution")
        (out / "provenance").mkdir()
        K.save(out / "provenance/old-builder.py", original_raw)
        K.save(out / "provenance/derived-builder.py", derived)
        K.save(out / "provenance/builder-inverse.json", inverse)
        K.save(out / "provenance/plan.json", plan)
        K.save(out / "provenance/consumer-inputs-before.json", plan["consumer_inputs"])

    def source_binding(out, phase):
        K.need(phase in ("before", "after") and phase not in source_processes, "one complete source replay per original binding boundary")
        result_dir = out / "source-replays" / phase
        result_dir.mkdir(parents=True, exist_ok=False)
        command = plan["commands"]["source-" + phase]
        source_processes[phase] = backend.run(command["argv"], out / "processes" / ("source-" + phase), command["timeout_seconds"])
        result = K.parse_json(K.read(result_dir / "result.json", mode=0o644)[0])
        K.need(result["status"] == "PASS_COMPLETE_PORTABLE3478_SOURCE_REPLAY_ONLY" and type(result["source_input_count"]) is int and result["source_input_count"] == 77 and result["all_original_fields_and_physical_identities_equal"] is True and result["historical_parent_native_binding_executed"] is False, "complete new source gate, never a historical native binding")
        return result

    def artifact_binding(out):
        nonlocal native_binding
        K.need(native_binding is None, "one initial whole native artifact binding")
        reader = K.load(HERE / "binding.py", "portable3478_current_complete_native_reader")
        native_binding = reader.artifact_bind(out / "native", prepared)
        K.save(out / "native-artifact-binding.json", native_binding)

    def additional(out):
        _, after = K.bootstrap(HERE, expected_lock)
        K.need(K.same(after, plan["consumer_inputs"]) and native_binding is not None and set(source_processes) == {"before", "after"}, "all source, native artifact and consumer gates complete")
        K.save(out / "provenance/consumer-inputs-after.json", after)
        record = lambda path: K.read(path)[1]
        return {"profile": K.PROFILE, "consumer_package": str(HERE), "consumer_lock_sha256": expected_lock, "consumer_inputs_before": plan["consumer_inputs"], "consumer_inputs_after": after, "source_package": str(source_package), "source_lock_sha256": K.SOURCE_LOCK, "source_report_sha256": expected_report, "prepared_source_root": str(prepared), "complete_source_closure_files": 77, "source_replay_processes": source_processes, "disk_observations": observations, "complete_artifact_binding": record(out / "native-artifact-binding.json"), "executed_builder": record(out / "provenance/derived-builder.py"), "builder_derivation": record(out / "provenance/builder-inverse.json"), "original_builder_context": record(original_path), "historical_parent_native_binding": "NOT_EXECUTED_NOT_TRANSFERRED", "historical_parent_binding_executed": False, "historical_parent_receipts_used_as_current_physical_evidence": False, "retained_compiler_or_linker_rebuilt": False, "native_compile_and_link_processes_executed": 31, "native_application_executed": False, "double_cold_qualified": False, "original876_35_F64_qualified": False}

    backend.__dict__.update(_PORTABLE_BEGIN=begin, _PORTABLE_SOURCE_BINDING=source_binding, _PORTABLE_FLOOR=floor, _PORTABLE_FULL_NATIVE_CHECK=artifact_binding, _PORTABLE_REPORT=additional, _PORTABLE_BUILDER_PATH=HERE / "build.py")
    exec(compile(derived, str(original_path) + ":explicit-source-derived-fresh-cold", "exec", dont_inherit=True, optimize=0), backend.__dict__)
    saved_argv = sys.argv
    sys.argv = plan["original_builder_argv"]
    try:
        backend.main()
    finally:
        sys.argv = saved_argv
    K.need(K.read(original_path)[0] == original_raw, "entire original builder remains unchanged")
    return K.parse_json(K.read(output / "build.json")[0])


def main():
    K = custody()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--source-package", type=Path, required=True)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--expected-source-report-sha256", required=True)
    parser.add_argument("--expected-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true", help="Only read fixed inputs and prepare the exact new-profile command plan.")
    args = parser.parse_args()
    try:
        if args.check_only:
            plan, derived, inverse, original = preflight(args.source_package, args.prepared, args.output, args.expected_source_report_sha256, args.expected_lock_sha256)
            args.output.mkdir(exist_ok=False)
            K.save(args.output / "plan.json", plan)
            K.save(args.output / "old-builder.py", original)
            K.save(args.output / "derived-builder.py", derived)
            K.save(args.output / "builder-inverse.json", inverse)
            print(json.dumps({"status": plan["status"], "profile": plan["profile"], "source": plan["source"], "current_disk_admission": plan["current_disk_admission"], "compiler_executed": False}, sort_keys=True), flush=True)
        else:
            execute(args.source_package, args.prepared, args.output, args.expected_source_report_sha256, args.expected_lock_sha256)
    except BaseException:
        failure = args.output.with_name(args.output.name + ".attempt-failure.json")
        if failure.parent.is_dir() and not failure.exists():
            K.save(failure, {"schema": "heptatorch.portable3478.cold-attempt-failure.v1", "status": "FAIL_SOURCE_DERIVED3478_COLD_ATTEMPT", "profile": K.PROFILE, "traceback": traceback.format_exc(), "output": str(args.output), "source_only_plan_requested": args.check_only, "historical_parent_binding_executed": False, "historical_qualification_transferred": False})
        raise


if __name__ == "__main__":
    main()
