#!/usr/bin/env python3
"""Read all relocated preflight inputs and outputs without starting any process."""
import argparse
import importlib.util
import json
import math
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("portable_preflight_reader", HERE / "replay.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)

def qualify(capsule, manifest_sha256, directory, output):
    capsule = capsule.resolve(strict=True)
    directory = directory.resolve(strict=True)
    replay.verify(capsule, manifest_sha256)
    original_raw, _ = replay.read_regular(capsule / "input-report.json", replay.PROFILE["report_sha256"])
    original = replay.read_report(original_raw)
    execution_raw, _ = replay.read_regular(directory / "relocation-report.json")
    execution = json.loads(execution_raw)
    replay.need(execution["schema"] == replay.RUN_SCHEMA and
                execution["status"] == "PASS_FROZEN_PREFLIGHT_IN_RELOCATED_CAPSULE" and
                execution["exit_code"] == 0 and
                execution["capsule_manifest_sha256"] == manifest_sha256 and
                execution["original_input_report_sha256"] == replay.PROFILE["report_sha256"],
                "actual successful relocated execution identity")
    for key in ("original_modules_modified", "verification_functions_replaced",
                "original_home_mounted", "network_available", "linker_executed",
                "cold_build_executed", "native_runtime_executed",
                "numerical_qualification_transferred"):
        replay.need(execution[key] is False, "unchanged execution boundary: " + key)
    replay.need(execution["compiler_executed"] is True and
                execution["capsule_inputs_unchanged"] is True, "actual compiler-only scope")
    argv = execution["argv"]
    replay.need(isinstance(argv, list) and argv.count("--") == 1, "one process command")
    executable = PurePosixPath(argv[argv.index("--") + 1])
    prefix = PurePosixPath("/opt/heptatorch-python")
    replay.need(executable.is_absolute() and executable.is_relative_to(prefix) and
                ".." not in executable.parts, "declared external interpreter mount")
    relative = Path(*executable.relative_to(prefix).parts)
    python = dict(root=Path(execution["interpreter_root"]), relative=relative)
    replay.need(argv == replay.namespace_command(Path(argv[0]), capsule, directory, python),
                "exact closed namespace command without any host /home fallback")
    replay.read_regular(Path(argv[0]), execution["bubblewrap_sha256"])
    replay.read_regular(python["root"] / relative, execution["interpreter_sha256"])
    for name in ("stdout", "stderr"):
        raw, _ = replay.read_regular(directory / name, execution[name + "_sha256"])
        replay.need(len(raw) == execution[name + "_bytes"], "whole actual process stream")
    replay.need(execution["stderr_bytes"] == 0, "original preflight has no stderr")
    preflight = directory / "preflight"
    report_raw, _ = replay.read_regular(preflight / "report.json", execution["actual_report_sha256"])
    report = json.loads(report_raw)
    for key in ("status", "source_sha256", "compiler_sha256", "functions", "units"):
        replay.need(report[key] == replay.PROFILE[key], "actual compiler report profile")
    for key in ("linker_executed", "native_runtime_executed",
                "objects_reused_by_cold_build", "numerical_qualification_transferred",
                "full_pytorch_rewrite_complete"):
        replay.need(report[key] is False, "compiler report scope unchanged")
    replay.need(report["blocks"] == original["blocks"] == 16447 and
                report["all_block_parameters_and_instruction_definitions_unique"] is True and
                report["complete_generic_summary"] == original["complete_generic_summary"],
                "complete original global SSA and generic compiler summary")
    original_output = PurePosixPath("/home/qq/heptatorch-work/20261210-96be4b2d/common1217-source-v2/formal-v1/compiler-preflight")
    relocated_output = PurePosixPath("/output/preflight")
    def relocate_output(value):
        if isinstance(value, str):
            if value == str(original_output) or value.startswith(str(original_output) + "/"):
                return str(relocated_output) + value[len(str(original_output)):]
            return value
        if isinstance(value, list):
            return [relocate_output(item) for item in value]
        if isinstance(value, dict):
            result = {}
            for key, item in value.items():
                translated = relocate_output(key)
                replay.need(translated not in result, "unique parser input relocation")
                result[translated] = relocate_output(item)
            return result
        return value
    expected_parser = relocate_output(original["original_parser_partition_report"])
    actual_parser = report["original_parser_partition_report"]
    replay.need(len(expected_parser["processes"]) == len(actual_parser["processes"]) == 1,
                "entire original parser process population")
    def actual_seconds(value):
        replay.need(type(value) in (int, float) and math.isfinite(value) and value >= 0,
                    "finite nonnegative actual elapsed time")
        return value
    expected_parser["seconds"] = actual_seconds(actual_parser["seconds"])
    expected_parser["processes"][0]["seconds"] = actual_seconds(actual_parser["processes"][0]["seconds"])
    replay.need(actual_parser["processes"][0]["argv"][0] == str(executable),
                "same explicitly mounted external interpreter for original partitioner")
    expected_parser["processes"][0]["argv"][0] = str(executable)
    replay.need(actual_parser == expected_parser,
                "entire original parser report, controls, input population and limits")
    reference = original["processes"]
    actual = report["processes"]
    replay.need(len(reference) == len(actual) == replay.PROFILE["units"],
                "entire original unit denominator")
    comparisons = []
    expected_files = set()
    fields = ("name", "input_sha256", "input_bytes", "exit_code", "stdout_bytes",
              "stdout_sha256", "stderr_bytes", "stderr_sha256", "stdout_EOF",
              "stderr_EOF", "timed_out", "timeout_seconds")
    for old, current in zip(reference, actual):
        replay.need(all(old[key] == current[key] for key in fields),
                    "complete original ordered compiler input/output identity")
        name = current["name"]
        replay.need(isinstance(name, str) and name and "/" not in name and
                    "\\" not in name and name not in (".", ".."), "canonical unit name")
        checks = ((".hepta", "input_sha256", "input_bytes"),
                  (".o", "stdout_sha256", "stdout_bytes"),
                  (".stderr", "stderr_sha256", "stderr_bytes"))
        for suffix, sha_key, size_key in checks:
            path = preflight / "objects" / (name + suffix)
            raw, _ = replay.read_regular(path, current[sha_key])
            replay.need(len(raw) == current[size_key], "whole actual compiler file")
            expected_files.add(path)
        process_path = preflight / "objects" / (name + ".process.json")
        raw, _ = replay.read_regular(process_path)
        replay.need(json.loads(raw) == current, "whole actual per-unit process record")
        expected_files.add(process_path)
        comparisons.append(dict(name=name, source_sha256=current["input_sha256"],
                                object_sha256=current["stdout_sha256"],
                                object_bytes=current["stdout_bytes"],
                                complete_original_input_and_object_identity=True))
    replay.need(set((preflight / "objects").iterdir()) == expected_files,
                "all and only complete compiler outputs")
    replay.read_regular(preflight / "stack-module-compiler", replay.PROFILE["compiler_sha256"])
    expected_manifest = {}
    relocated_entries = 0
    for origin, row in original["input_manifest"].items():
        old_path = PurePosixPath(origin)
        if old_path.is_relative_to(original_output):
            name = str(relocated_output / old_path.relative_to(original_output))
            relocated_entries += 1
        else:
            name = origin
        replay.need(name not in expected_manifest, "unique exact input relocation")
        expected_manifest[name] = row
    replay.need(relocated_entries > 0 and report["input_manifest"] == expected_manifest,
                "all original input names, bytes and hashes under the sole output relocation")
    input_count = 0
    input_bytes = 0
    for origin, row in report["input_manifest"].items():
        path = PurePosixPath(origin)
        replay.need(str(path) == origin and path.is_absolute() and ".." not in path.parts,
                    "canonical full preflight input locator")
        if path.is_relative_to(PurePosixPath("/output")):
            physical = directory / Path(*path.relative_to(PurePosixPath("/output")).parts)
        else:
            physical = replay.capsule_path(capsule, origin)
        raw, _ = replay.read_regular(physical, row["sha256"])
        replay.need(len(raw) == row["bytes"], "whole actual original preflight input")
        input_count += 1
        input_bytes += len(raw)
    replay.need(input_count == replay.PROFILE["input_files"] and
                input_bytes == replay.PROFILE["input_bytes"],
                "complete relocated preflight denominator")
    replay.verify(capsule, manifest_sha256)
    result = dict(schema="heptatorch.frozen-preflight-capsule-readback.v1",
                  status="PASS_COMPLETE_RELOCATED_PREFLIGHT_READBACK",
                  source_sha256=replay.PROFILE["source_sha256"],
                  original_preflight_sha256=replay.PROFILE["preflight_sha256"],
                  original_input_report_sha256=replay.PROFILE["report_sha256"],
                  capsule_manifest_sha256=manifest_sha256,
                  execution_report_sha256=replay.digest(execution_raw),
                  actual_preflight_report_sha256=replay.digest(report_raw),
                  units=len(comparisons), original_units=replay.PROFILE["units"],
                  all_ordered_original_sources_and_objects_equal=True,
                  all_original_input_entries_equal_after_exact_output_relocation=True,
                  full_original_parser_partition_report_preserved=True,
                  original_global_SSA_and_generic_summary_preserved=True,
                  relocated_input_entries=relocated_entries,
                  physical_compiler_copy_sha256=replay.PROFILE["compiler_sha256"],
                  input_files=input_count, input_bytes=input_bytes,
                  comparisons=comparisons, subprocesses_started=0,
                  original_modules_modified=False, original_home_mounted=False,
                  compiler_executed_by_reader=False, native_runtime_executed=False,
                  numerical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)
    output = output.absolute()
    replay.need(output.resolve(strict=False) == output and
                not output.is_relative_to(capsule), "new readback output outside capsule")
    replay.write_new(output, replay.encoded(result))
    print(json.dumps({key: result[key] for key in ("status", "units", "input_files",
          "input_bytes", "all_ordered_original_sources_and_objects_equal")}, sort_keys=True))
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capsule", type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    qualify(args.capsule, args.manifest_sha256, args.directory, args.output)

if __name__ == "__main__":
    main()
