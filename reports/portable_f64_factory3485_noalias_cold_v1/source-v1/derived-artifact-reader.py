"""Read a fresh3478 cold tree with the unchanged complete artifact predicates."""
import argparse
import gzip
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
CUSTODY_SHA256 = "901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"
ARTIFACT_READER = "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"
ORIGINAL_PAIR = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
SOURCE_MANIFEST = {"bytes": 70970, "sha256": "ca8b4c9dbe64e9b305d1013123d5a8198844d7d363d3ce94c2c10ea799ba6bee"}


def custody():
    path = HERE / "custody.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CUSTODY_SHA256:
        raise AssertionError("whole fixed custody helper")
    spec = importlib.util.spec_from_file_location("portable3478_cold_binding_custody", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def exact_int(K, value, expected, label):
    K.need(type(value) is int and value == expected, label)


def fixed_source_inputs(K, prepared):
    raw, manifest_row = K.read(prepared / "source-manifest.json", SOURCE_MANIFEST, 0o644)
    manifest = K.parse_json(raw)
    actual = K.census(prepared / "source")
    K.need(len(actual) == 77 and set(actual) == set(manifest["files"]), "complete fixed source closure before loading any source helper")
    for name, row in actual.items():
        expected = manifest["files"][name]
        K.need(type(expected["bytes"]) is int and type(expected["mode"]) is int and K.same({key: row[key] for key in ("bytes", "sha256", "mode")}, {key: expected[key] for key in ("bytes", "sha256", "mode")}), "whole fixed source bytes and mode: " + name)
    return {"manifest": manifest_row, "files": actual}


def process(K, directory, expected_argv, expected_cwd, timeout, recorded):
    request_raw, request_row = K.read(directory / "request.json", mode=0o644)
    terminal_raw, terminal_row = K.read(directory / "terminal.json", mode=0o644)
    request, terminal = K.parse_json(request_raw), K.parse_json(terminal_raw)
    K.need(K.same(request, dict(argv=expected_argv, cwd=str(expected_cwd), timeout_seconds=timeout)), "entire fixed outer command, cwd and deadline")
    K.need(K.same(terminal, recorded) and K.same(terminal["argv"], expected_argv), "entire outer terminal equals report")
    exact_int(K, terminal["exit_code"], 0, "actual zero process exit")
    K.need(type(terminal["pid"]) is int and terminal["pid"] > 0 and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True and terminal["timed_out"] is False, "complete actual process and dual EOF")
    for name in ("stdout", "stderr"):
        raw, _ = K.read(directory / name, terminal[name], 0o644)
        if name == "stderr":
            K.need(raw == b"", "original empty stderr predicate")
    return {"request": request_row, "terminal": terminal_row, "complete_request": request, "complete_terminal": terminal}


def artifact_bind(native_root, prepared, successor_prepared, K):
    native_root, prepared = Path(native_root), Path(prepared)
    source = prepared / "source"
    source_before = fixed_source_inputs(K, prepared)
    before = K.census(native_root)
    native_raw, native_report_record = K.read(native_root / "build.json", mode=0o644)
    native = K.parse_json(native_raw)
    exact_int(K, native["functions"], 3485, "all 3485 actual functions")
    exact_int(K, native["units_planned"], 30, "all 30 actual units")
    exact_int(K, native["complete_core_bodies_matched"], 3485, "all actual core bodies")
    K.need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["schema"] == "heptatorch.complete-runtime-build.v1" and native["objects_reused"] is False and native["all_inputs_unchanged"] is True, "original native cold receipt")
    K.need(native["source_sha256"] == K.SOURCE["sha256"] and native["compiler_sha256"] == K.COMPILER and native["linker_sha256"] == K.LINKER, "all source and retained tool identities")
    K.need(len(native["units"]) == 30 and len(native["processes"]) == 31, "complete unit and process populations")
    for row in native["processes"]:
        exact_int(K, row["exit_code"], 0, "original actual native exit")
        K.need(row["started"] is True and row["stdout_EOF"] is True and row["stderr_EOF"] is True and row.get("timed_out", False) is False and not row.get("execution_error"), "complete actual native process")
        for key in ("input_bytes", "stdout_bytes", "stderr_bytes"):
            K.need(type(row[key]) is int and row[key] >= 0, "strict stream byte count")
        exact_int(K, row["stderr_bytes"], 0, "original empty native stderr")
    dense = source / "dense-support"
    image_path = dense / "tools/current_runtime/linker_image16_v1/portable.py"
    image = K.load(image_path, "portable3478_fixed_image16_builder")
    implementation, _, image_proof = image.module()
    K.need(K.same(native["linker_image16_derivation"], image_proof) and K.same(native["limits"], implementation.LIMITS), "whole original image16 derivation and every unchanged native limit")
    K.need(implementation.LIMITS["objects"] == 64 and implementation.LIMITS["image_bytes"] == 16777216 and implementation.LIMITS["link_bytes"] == 33554432, "original object, request and image budgets")
    reader_path = source / "repository/tools/current_runtime/linker_image16_v1/application_reader.py"
    pair_path = source / "repository/tests/native_extensions_v3/cold_pair.py"
    K.need(K.pin(K.read(reader_path)[0])["sha256"] == ARTIFACT_READER and K.pin(K.read(pair_path)[0])["sha256"] == ORIGINAL_PAIR, "unchanged complete artifact reader and its original source")
    reader = K.load(reader_path, "portable3478_whole_original_artifact_reader")
    profile = "factory3485_noalias_source_derived_cold"
    reader.PROFILES[profile] = dict(functions=3485, units=30, prefix="hiafactory3485noalias", source=K.SOURCE["sha256"], linker=K.LINKER)
    result = reader.bind(native_root, profile)
    K.need(len(result["artifacts"]) == 96 and set(before) == set(result["artifacts"]) | {"build.json", "manifest.json"}, "every actual source, object, stream, tool and ELF; no undeclared files")
    expected_partition = Path(successor_prepared) / "generated/partition"
    current_partition = native_root.parent / "partition"
    expected_manifest = K.read(expected_partition / "manifest.json")[0]
    K.need(K.read(native_root / "manifest.json")[0] == expected_manifest and K.read(current_partition / "manifest.json")[0] == expected_manifest, "whole actual and independently reconstructed source manifests")
    manifest = K.parse_json(expected_manifest)
    K.need(K.read(native_root / "runtime.hepta")[0] == K.read(expected_partition / "runtime.hepta")[0] == K.read(current_partition / "runtime.hepta")[0], "whole exact current runtime")
    checked_runtime, checked_units, summary = implementation.check_sources(manifest, current_partition, implementation.read_file)
    K.need(K.same({key: native[key] for key in summary}, summary), "all independently rechecked original native source summary fields")
    del checked_runtime, checked_units
    partitioner = dense / "tools/current_runtime/integrated_is_set_to1317_v1"
    partition_inputs = [partitioner / "partition_portable.py", partitioner / "build_portable.py", native_root.parent / "aggregate.hepta", partitioner / "rng03.hepta", partitioner / "owners.hepta"]
    expected_partition_report = {"schema": "heptatorch.complete-runtime-partition.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", **summary, "manifest_sha256": K.pin(expected_manifest)["sha256"], "compiler_executed": False, "runtime_executed": False, "original_unit_pins_reproduced": False, "inputs": {str(path): K.pin(K.read(path)[0])["sha256"] for path in partition_inputs}}
    K.need(K.same(K.parse_json(K.read(current_partition / "partition.json")[0]), expected_partition_report), "entire original partition report independently recomputed")
    expected_partition_files = {"runtime.hepta", "manifest.json", "partition.json"} | {row["path"] for row in manifest["units"]}
    K.need(set(K.census(current_partition)) == expected_partition_files, "all physical partition files and no undeclared files")
    inputs = {
        dense / "tools/current_runtime/linker_input32_v1/portable.py",
        image_path, image_path.parent / "native-lock.json",
        current_partition / "manifest.json", current_partition / "runtime.hepta",
        dense / "tools/stack_budget/inspect_stack.py",
        source / "toolchain/compiler", source / "toolchain/linker_image16",
    }
    for unit, declared in zip(native["units"], manifest["units"]):
        K.need(unit["name"] == declared["name"], "complete physical unit order")
        exact_int(K, unit["compiler_exit"], 0, "actual unit compiler exit")
        exact_int(K, unit["compiler_stderr_bytes"], 0, "actual unit compiler stderr")
        actual_raw = K.read(native_root / (unit["name"] + ".hepta"))[0]
        expected_raw = K.read(expected_partition / declared["path"])[0]
        current_raw = K.read(current_partition / declared["path"])[0]
        K.need(actual_raw == expected_raw == current_raw, "every independently reconstructed unit byte")
        inputs.add(current_partition / declared["path"])
    K.need(set(native["inputs"]) == {str(path) for path in inputs}, "all actual native builder inputs and no substituted external input")
    external = {}
    for path in sorted(inputs):
        _, external[str(path)] = K.read(path, native["inputs"][str(path)])
    inspector_path = dense / "tools/stack_budget/inspect_stack.py"
    K.need(K.pin(K.read(inspector_path)[0])["sha256"] == implementation.INSPECTOR == native["stack_inspector_sha256"], "whole original stack inspector")
    inspector = K.load(inspector_path, "portable3478_unchanged_whole_stack_inspector")
    views = [inspector.inspect(K.read(native_root / (unit["name"] + ".hepta"))[0], K.read(native_root / (unit["name"] + ".o"))[0]) for unit in native["units"]]
    stack = inspector.longest(views)
    K.need(stack["maximum_path_bytes"] <= implementation.LIMITS["stack_path_bytes"] and K.same({key: value for key, value in stack.items() if key != "per_function_path_bytes"}, native["stack"]), "every original object ABI and complete recomputed stack result")
    K.need(native["units"][-1]["source_sha256"] == "7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806", "whole original training Owner body")
    for path, row in external.items():
        K.need(K.same(K.read(Path(path), row, row["mode"])[1], row), "all native source inputs and physical identities unchanged")
    K.need(K.same(before, K.census(native_root)), "complete native tree unchanged through whole artifact and stack readback")
    K.need(K.same(source_before, fixed_source_inputs(K, prepared)), "all 77 source inputs unchanged after loading and reading every native artifact")
    return {"schema": "heptatorch.noalias3485.actual-native-artifact-binding.v1", "status": "PASS_COMPLETE_FRESH3485_NOALIAS_NATIVE_ARTIFACTS_ONLY", "profile": K.PROFILE, "source": K.SOURCE, "native_build": native_report_record, "complete_original_artifact_binding": result, "complete_image16_derivation": image_proof, "complete_recomputed_stack": stack, "complete_recomputed_partition_report": expected_partition_report, "complete_fixed_source_inputs": source_before, "full_native_census": before, "external_inputs": external, "units": 30, "native_compile_and_link_processes": 31, "runtime_qualified": False, "historical_parent_binding_executed": False, "historical_qualification_transferred": False}


def bind(directory, source_package, expected_source_report_sha256, expected_lock_sha256):
    K = custody()
    directory, source_package = Path(directory), Path(source_package)
    _, consumer_inputs = K.bootstrap(HERE, expected_lock_sha256)
    before = K.census(directory)
    top_raw, top_record = K.read(directory / "build.json", mode=0o644)
    top = K.parse_json(top_raw)
    K.need(top["schema"] == "heptatorch.portable3478.source-derived-cold.build.v1" and top["status"] == "PASS_SOURCE_DERIVED_FRESH_COLD_BUILD_ONLY" and top["profile"] == K.PROFILE, "separate source-derived fresh-cold result")
    for field, count in (("functions", 3478), ("units", 30), ("native_processes", 31), ("direct_inputs", 33), ("complete_source_closure_files", 77)):
        exact_int(K, top[field], count, "exact new-profile population: " + field)
    K.need(top["historical_parent_native_binding"] == "NOT_EXECUTED_NOT_TRANSFERRED" and top["historical_parent_binding_executed"] is False and top["complete_portable_source_closure_unchanged"] is True, "no false historical physical admission")
    for field in ("native_executed", "Torch_executed", "runtime_qualified", "component_numerical_qualification_transferred", "full_pytorch_rewrite_complete", "objects_reused", "historical_parent_receipts_used_as_current_physical_evidence", "retained_compiler_or_linker_rebuilt", "native_application_executed", "double_cold_qualified", "original876_35_F64_qualified"):
        K.need(top[field] is False, "build-only result: " + field)
    K.need(top["consumer_package"] == str(HERE) and top["source_package"] == str(source_package) and top["consumer_lock_sha256"] == expected_lock_sha256 and top["source_report_sha256"] == expected_source_report_sha256, "exact consumer and source admission supplied by caller")
    prepared = Path(top["prepared_source_root"])
    old = prepared / "source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    adapter = K.load(HERE / "builder_adapter.py", "portable3478_complete_builder_inverse")
    derived, proof = adapter.derive(K.read(old)[0])
    K.need(K.read(directory / "provenance/old-builder.py")[0] == K.read(old)[0] and K.read(directory / "provenance/derived-builder.py")[0] == derived and K.same(K.parse_json(K.read(directory / "provenance/builder-inverse.json")[0]), proof), "full old builder bytes and complete exact new-profile inverse")
    K.need(K.same(consumer_inputs, top["consumer_inputs_before"]) and K.same(consumer_inputs, top["consumer_inputs_after"]), "entire current consumer closure and original physical identities")
    for name, row in top["consumer_inputs_before"].items():
        K.need(K.same(K.read(HERE / name, row, row["mode"])[1], row), "all fixed consumer bytes unchanged")
    producer = old.parent
    expected_records = {
        "source_parent2962": prepared / "source/sources/source2962.hepta",
        "historical_parent_reader": prepared / "source/repository/tests/typed_leaf_overlap2962_v1/binding.py",
        "builder": HERE / "build.py", "composer": producer / "compose.py",
        "source": directory / "aggregate.hepta", "source_admission": directory / "source-admission.json",
        "native": directory / "native/heptatorch", "native_build": directory / "native/build.json",
        "source_binding_before": directory / "source-binding-before.json",
        "source_binding_after": directory / "source-binding-after.json",
        "complete_artifact_binding": directory / "native-artifact-binding.json",
        "executed_builder": directory / "provenance/derived-builder.py",
        "builder_derivation": directory / "provenance/builder-inverse.json",
        "original_builder_context": old, "source_join_basis": producer / "basis-join3470.py",
        "original_builder_basis": producer / "basis-parent-build.py",
        "support_admission_reader": producer / "support-admission.py",
        "native_support_before": directory / "native-support-before.json",
        "native_support_after": directory / "native-support-after.json",
    }
    for name, expected_path in expected_records.items():
        row = top[name]
        K.need(row["path"] == str(expected_path), "exact original or explicit new-profile file role: " + name)
        K.read(Path(row["path"]), row)
    K.need(top["support_root"] == str(prepared / "source/repository") and top["native_support_root"] == str(prepared / "source/dense-support"), "fixed source and native support roots")
    for name in ("compiler", "linker_image16"):
        row = top["tools"][name]
        K.need(row["path"] == str(prepared / "source/toolchain" / name), "exact retained native tool role")
        K.read(Path(row["path"]), row)
    for name, relative in (("left3476", "source3476.hepta"), ("common2960", "source2960.hepta"), ("original3392", "training3392.hepta")):
        row = top["source_parents"][name]
        K.need(row["path"] == str(prepared / "source/sources" / relative), "exact whole parent source role")
        K.read(Path(row["path"]), row)
    original_inputs = K.parse_json(K.read(directory / "inputs-before.json")[0])
    after_inputs = K.parse_json(K.read(directory / "inputs-after.json")[0])
    source_lock, _, _ = K.source_package(source_package)
    expected_paths = {str(prepared / "source" / row["current_relative"]) for row in source_lock["original33_inputs"].values()}
    K.need(len(expected_paths) == 33 and set(original_inputs) == expected_paths and K.same(original_inputs, after_inputs), "all original33 physical roles, without replacing historical subjects")
    for path, row in original_inputs.items():
        K.read(Path(path), row)
    native = artifact_bind(directory / "native", prepared)
    K.need(K.same(native, K.parse_json(K.read(directory / "native-artifact-binding.json")[0])), "complete independent native artifact reader result")
    source_reader = K.load(HERE / "source_binding.py", "portable3478_complete_source_current_reader")
    current = source_reader.verify(source_package, prepared, expected_source_report_sha256)
    original_composition_raw = gzip.decompress(K.read(prepared / "proofs/original3478-whole-parents.json.gz")[0])
    original_composition = K.parse_json(original_composition_raw)
    for path in (directory / "source-admission.json", directory / "composed/source-admission.json", directory / "composed/report.json"):
        K.need(K.read(path)[0] == original_composition_raw, "entire source composition report equals the independently replayed original result")
    K.need(K.read(directory / "aggregate.hepta")[0] == K.read(directory / "composed/aggregate.hepta")[0] == K.read(prepared / "generated/aggregate.hepta")[0], "all complete current aggregate source outputs equal the independent source admission")
    shared = original_composition["shared_training_bodies"]
    K.need(set(K.census(directory / "composed")) == {"aggregate.hepta", "source-admission.json", "report.json"} | {"shared-training-bodies/" + name + ".hepta" for name in shared}, "complete original composition output population")
    for name, expected_body in shared.items():
        K.read(directory / "composed/shared-training-bodies" / (name + ".hepta"), expected_body, 0o644)
    support_reader = K.load(producer / "support-admission.py", "portable3478_complete_original_support_readback")
    support_result = support_reader.bind(prepared / "source/repository", prepared / "source/dense-support", directory / "aggregate.hepta")
    for phase in ("before", "after"):
        K.need(K.same(K.parse_json(K.read(directory / ("native-support-" + phase + ".json"))[0]), support_result), "entire original support inverse, signatures, Owner and unit result recomputed")
    for phase in ("before", "after"):
        saved = K.parse_json(K.read(directory / ("source-binding-" + phase + ".json"))[0])
        child = K.parse_json(K.read(directory / "source-replays" / phase / "result.json")[0])
        K.need(K.same(current, saved) and K.same(current, child), "entire source proof before, after and independently recomputed now")
    build = K.load(HERE / "build.py", "portable3478_fixed_build_plan_reader")
    plan = K.parse_json(K.read(directory / "provenance/plan.json")[0])
    expected = build.command_plan(prepared, source_package, directory, expected_source_report_sha256, expected_lock_sha256, plan["python_argv0"])
    K.need(K.same(plan["commands"], expected["commands"]), "every fixed source, compose, partition and native command")
    K.read(Path(plan["python_executable"]["path"]), plan["python_executable"])
    source = prepared / "source/repository"
    original_processes = []
    K.need(len(top["processes"]) == 3 and set(top["source_replay_processes"]) == {"before", "after"}, "all three original outer stages plus two explicit source checks")
    for index, name in enumerate(("compose", "partition", "cold-native")):
        stage = expected["commands"][name]
        original_processes.append(process(K, directory / "processes" / name, stage["argv"], source, stage["timeout_seconds"], top["processes"][index]))
    replay_processes = {}
    for phase in ("before", "after"):
        stage = expected["commands"]["source-" + phase]
        replay_processes[phase] = process(K, directory / "processes" / ("source-" + phase), stage["argv"], source, stage["timeout_seconds"], top["source_replay_processes"][phase])
    floors = top["disk_observations"]
    K.need([row["phase"] for row in floors] == ["before-output", "before-native-tools", "after-native-tools"], "all fixed disk checks")
    for index, row in enumerate(floors):
        required = (21 if index == 0 else 20) * (1 << 30)
        exact_int(K, row["required_free_bytes"], required, "unchanged floor and explicit work reserve")
        K.need(type(row["free_bytes"]) is int and row["free_bytes"] >= required and row["passed"] is True, "actual original disk admission retained")
    K.need(K.same(before, K.census(directory)), "whole fresh cold tree unchanged through complete independent binding")
    return {"schema": "heptatorch.portable3478.source-derived-cold.binding.v1", "status": "PASS_COMPLETE_SOURCE_DERIVED3478_COLD_BINDING", "profile": K.PROFILE, "build_report": top_record, "source": K.SOURCE, "native_sha256": native["complete_original_artifact_binding"]["native_sha256"], "functions": 3478, "units": 30, "native_compile_and_link_processes": 31, "source_input_count": 77, "original_direct_roles": 33, "complete_original_source_replay": current, "complete_native_artifact_binding": native, "original_outer_processes": original_processes, "explicit_source_replay_processes": replay_processes, "whole_builder_inverse": proof, "consumer_inputs": consumer_inputs, "whole_cold_census": before, "historical_parent_binding_executed": False, "historical_qualification_transferred": False, "runtime_qualified": False, "original876_35_F64_qualified": False}


def pair(first, second, source_package, first_source_report, second_source_report, expected_lock):
    K = custody()
    first, second = Path(first), Path(second)
    K.need(first.resolve(strict=True) != second.resolve(strict=True), "two distinct actual cold directories")
    left = bind(first, source_package, first_source_report, expected_lock)
    right = bind(second, source_package, second_source_report, expected_lock)
    left_top = K.parse_json(K.read(first / "build.json")[0])
    prepared = Path(left_top["prepared_source_root"])
    path = prepared / "source/repository/tools/current_runtime/linker_image16_v1/application_reader.py"
    reader = K.load(path, "portable3478_original_full_pair_reader")
    reader.PROFILES["portable3478_source_derived_cold"] = dict(functions=3478, units=30, prefix="hiaoverlap3478", source=K.SOURCE["sha256"], linker=K.LINKER)
    original, inverse = reader.reader("portable3478_source_derived_cold")
    compared = original.check(first / "native", second / "native", 3478, "hiaoverlap3478")
    K.need(compared["compared_files"] == 96 and compared["actual_artifacts_compared_byte_for_byte"] is True and compared["shared_artifact_inodes_rejected"] is True, "all 96 original complete artifact comparisons and independent inodes")
    K.need(compared["native_sha256"] == left["native_sha256"] == right["native_sha256"], "same independently built native image")
    K.need(K.same(left, bind(first, source_package, first_source_report, expected_lock)) and K.same(right, bind(second, source_package, second_source_report, expected_lock)), "both complete source and cold bindings unchanged after every full byte comparison")
    return {"schema": "heptatorch.portable3478.source-derived-double-cold.v1", "status": "PASS_COMPLETE_SOURCE_DERIVED3478_DOUBLE_COLD_ONLY", "profile": K.PROFILE, "first": left, "second": right, "whole_original_pair_reader_inverse": inverse, "complete_original_pair_result": compared, "source": K.SOURCE, "native_sha256": compared["native_sha256"], "historical_parent_binding_executed": False, "historical_qualification_transferred": False, "runtime_qualified": False, "original876_35_F64_qualified": False}


def main():
    K = custody()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--second", type=Path)
    parser.add_argument("--source-package", type=Path, required=True)
    parser.add_argument("--expected-source-report-sha256", required=True)
    parser.add_argument("--expected-second-source-report-sha256")
    parser.add_argument("--expected-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B")
    K.need(not args.output.is_relative_to(args.build) and (args.second is None or not args.output.is_relative_to(args.second)), "independent complete binding output")
    if args.second is None:
        K.need(args.expected_second_source_report_sha256 is None, "no unused second identity")
        result = bind(args.build, args.source_package, args.expected_source_report_sha256, args.expected_lock_sha256)
    else:
        K.need(args.expected_second_source_report_sha256 is not None, "both source admissions supplied independently")
        result = pair(args.build, args.second, args.source_package, args.expected_source_report_sha256, args.expected_second_source_report_sha256, args.expected_lock_sha256)
    K.save(args.output, result)
    print(result["status"], flush=True)


if __name__ == "__main__":
    main()
