#!/usr/bin/env python3
"""Reconstruct and build the complete joint3836 HIA source from committed inputs."""
import argparse
import hashlib
import importlib.util
import json
import os
import platform
import stat
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
BAD = ("timed_out", "execution_error", "forced_cleanup", "cleanup_errors",
       "terminated_process_groups", "running_descendants_after_cleanup")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "run with python3 -I -S -B")
    need(sys.version_info >= (3, 11), "Python 3.11 or newer")
    need(sys.platform == "linux" and platform.machine() == "x86_64", "Linux x86-64 toolchain")
    os.umask(0o022)
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, default=HERE.parents[3])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repository = args.repository.resolve(strict=True)
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink(), "choose a new output directory")
    config_raw = (HERE / "candidate.json").read_bytes()
    config = json.loads(config_raw)
    need(config["schema"] == "heptatorch.joint3836.portable-build-inputs.v1", "fixed build contract")
    prepare_path = HERE / "prepare.py"
    need(pin(prepare_path.read_bytes()) == config["preparation"], "complete portable input restorer")
    M = module(prepare_path, "joint3836_portable_input_preparation")
    inputs = {}

    def read(path, expected=None):
        raw = M.stable_read(Path(path), expected)
        key = str(Path(path).resolve())
        actual = pin(raw)
        if key in inputs:
            need(inputs[key] == actual, "unchanged whole input throughout")
        inputs[key] = actual
        return raw

    read(Path(__file__))
    read(HERE / "candidate.json")
    read(prepare_path, config["preparation"])
    supervisor = repository / config["source_package"] / "basis-process.py"
    read(supervisor, config["supervisor"])
    P = module(supervisor, "joint3836_portable_original_supervisor")
    native_source = repository / config["native_package"]
    package_bytes = {}
    need(len(config["native_files"]) == len({r["path"] for r in config["native_files"]}) == 16,
         "complete original native controller package")
    for row in config["native_files"]:
        package_bytes[row["path"]] = read(native_source / M.relative(row["path"]), row)
    output.mkdir(parents=True)
    phases = []

    def phase(name, argv, timeout):
        control = output / (name + "-control")
        control.mkdir()
        command = [sys.executable, "-I", "-S", "-B", *map(str, argv)]
        M.save(control / "request-intent.json",
               dict(argv=command, cwd=str(output), timeout_seconds=timeout))
        terminal = P.execute(command, control, timeout, cwd=output, mirror_stderr=False)
        M.save(control / "terminal.json", terminal)
        phases.append(dict(name=name, terminal=terminal))
        print(json.dumps(dict(phase=name, exit_code=terminal.get("exit_code"),
                             seconds=terminal.get("elapsed_seconds"))), flush=True)
        need(terminal["started"] and terminal["exit_code"] == 0 and terminal["stdout_EOF"]
             and terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0,
             "complete successful phase: " + name)
        need(not any(terminal.get(key) for key in BAD), "normal phase termination: " + name)

    try:
        native_package = output / "native-package"
        for row in config["native_files"]:
            M.write_new(native_package / M.relative(row["path"]), package_bytes[row["path"]], row["mode"])
        phase("inputs", [prepare_path, "--repository", repository, "--output", output / "inputs"], 1800)
        prepared = json.loads(read(output / "inputs/report.json"))
        need(prepared["status"] == "PASS_ALL_COMPLETE_PORTABLE_INPUTS_MATERIALIZED"
             and prepared["files"] == 1225 and prepared["materialized_bytes"] == 319770636,
             "complete restored compiler and source inputs")
        paths = {key: Path(value) for key, value in prepared["paths"].items()}
        source = output / "source"
        phase("source", [paths["source_package"] / "compose.py", "--parent", paths["parent"],
                        "--actual-step", paths["actual_step"], "--output", source], 1200)
        source_raw = read(source / "aggregate.hepta", config["source"])
        source_report = json.loads(read(source / "source-admission.json"))
        need(source_report["status"] == "PASS_BOTH_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_GRAMMAR_ONLY"
             and source_report["source"] == config["source"] and source_report["functions"] == 3836,
             "complete reconstructed joint source")
        projections = source_report["whole_projections"]
        need(projections["both_full_source_inverses"] and projections["both_forward_compositions_whole_equal"]
             and projections["all25_added_functions_whole_equal"], "both complete source projections")
        need(len(source_report["original_AD_eight_negative_controls"]["controls"]) == 8
             and len(source_report["joint_negative_controls"]) == 10
             and all(r["rejected"] for r in source_report["original_AD_eight_negative_controls"]["controls"])
             and all(r["rejected"] for r in source_report["joint_negative_controls"]),
             "all original and joint source rejection controls")
        need(source_report["audit"] == dict(process_attempts=0, Torch_import_attempts=0),
             "source composition is pure")
        phase("preflight", [native_package / "preflight.py", "--source", source / "aggregate.hepta",
                           "--base", paths["build_basis"], "--output", output / "preflight"], 3600)
        preflight = json.loads(read(output / "preflight/report.json"))
        need(preflight["status"] == "PASS_UNCHANGED_PROJECT_AND_PARTITION"
             and preflight["source"] == config["source"] and preflight["units"] == 31,
             "original projection and partition gates")
        phase("paired-build", [native_package / "guard.py", "--source-root", source,
                              "--base", paths["build_basis"], "--preflight", output / "preflight/report.json",
                              "--output", output / "native", "--compiler", paths["compiler"],
                              "--linker", paths["linker"]], 4800)
        outer = json.loads(read(output / "native/report.json"))
        build = output / "native/build"
        pair_raw = read(build / "paired.json", outer["paired_report"])
        pair = json.loads(pair_raw)
        need(outer["status"] == "PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY"
             and outer["source"] == pair["source"] == config["source"]
             and outer["native"] == pair["native"], "whole source/image/outer linkage")
        need(outer["outer_timeout_seconds"] == config["original_paired_outer_timeout_seconds"] == 3600
             and outer["child_phase_timeout_seconds"] == config["original_child_timeout_seconds"] == 1200,
             "unchanged original paired and child deadlines")
        need(pair["status"] == "PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY"
             and pair["products_count"] == len(pair["products"]) == config["paired_products"] == 66
             and pair["all_products_whole_bytes_and_modes_identical"] and pair["all_inputs_unchanged"],
             "complete paired products")
        for row in pair["products"]:
            a = build / "native-first" / row["path"]
            b = build / "native-second" / row["path"]
            need(read(a, row) == read(b, row), "whole paired product: " + row["path"])
            need(stat.S_IMODE(a.stat().st_mode) == stat.S_IMODE(b.stat().st_mode) == row["mode"],
                 "original paired product mode")
        for side, descriptor in zip(("native-first", "native-second"), pair["build_reports"], strict=True):
            need(descriptor["path"] == side + "/build.json", "original build receipt order")
            receipt = json.loads(read(build / descriptor["path"], descriptor))
            need(receipt["status"] == "PASS_NATIVE_BUILD_ONLY" and receipt["link_exit"] == 0
                 and not receipt["objects_reused"] and receipt["all_inputs_unchanged"],
                 "two actual fresh builds")
            need(receipt["limits"] == config["original_limits"] and receipt["units_planned"] == 31
                 and len(receipt["units"]) == 31 and len(receipt["processes"]) == 32,
                 "every original compiler/linker/stack limit")
            for terminal in receipt["processes"]:
                need(terminal["started"] and terminal["exit_code"] == 0 and terminal["stdout_EOF"]
                     and terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0
                     and not any(terminal.get(key) for key in BAD), "all 64 complete compiler/linker terminals")
        capacity = json.loads(read(build / "partition/partition.json"))["partition_capacity"]
        need(capacity["global_patch_capacity"] == config["global_patch_capacity"] == 32768
             and capacity["external_call_sites"] <= 32768, "original global patch capacity")
        need(all(capacity[key] for key in (
            "all_original_unit_limits_preserved", "all_complete_function_bodies_unchanged",
            "original_topological_order_unchanged", "complete_original_partition_source_inverse")),
            "entire original partition predicates")
        binary = build / "native-first/heptatorch"
        need(read(binary, pair["native"]) == read(build / "native-second/heptatorch", pair["native"])
             and os.access(binary, os.X_OK), "two identical complete executable images")
        need(pair["native"]["bytes"] <= config["original_limits"]["image_bytes"], "original 16 MiB image budget")
        for path, expected in list(inputs.items()):
            read(Path(path), expected)
        need(read(source / "aggregate.hepta") == source_raw, "complete source unchanged after builds")
        report = dict(
            schema="heptatorch.joint3836.portable-build.v1", status="PASS_COMPLETE_FRESH_PORTABLE_PAIRED_BUILD",
            source=config["source"], native=pair["native"], binary=str(binary), functions=3836,
            paired_products=66, units=31, compiler_linker_processes=64,
            original_limits=config["original_limits"], global_patch_capacity=32768,
            external_call_sites=capacity["external_call_sites"], phases=phases, inputs=inputs,
            all_inputs_unchanged=True, source_projections=projections,
            complete_inputs=pin((output / "inputs/report.json").read_bytes()),
            complete_source_report=pin((source / "source-admission.json").read_bytes()),
            complete_outer_report=pin((output / "native/report.json").read_bytes()),
            complete_pair_report=pin(pair_raw), original_phase_timeout_seconds=1200,
            original_paired_timeout_seconds=3600, Torch_executed=False, runtime_protocol_executed=False,
            numerical_qualification_granted=False, original35_qualified=False,
            full_PyTorch_rewrite_complete=False)
        M.save(output / "report.json", report)
        print(json.dumps({key: report[key] for key in (
            "status", "source", "native", "binary", "functions", "paired_products",
            "units", "compiler_linker_processes", "external_call_sites")}, sort_keys=True), flush=True)
    except BaseException:
        M.save(output / "failure.json", dict(status="FAIL_PORTABLE_JOINT_BUILD",
               error=traceback.format_exc(), phases=phases))
        raise


if __name__ == "__main__":
    main()
