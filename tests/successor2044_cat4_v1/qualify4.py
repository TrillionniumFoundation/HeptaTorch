#!/usr/bin/env python3
"""Run and physically reread the original four cat/stack packets on Bool2044.

The three exact response fixtures and the separately named native capacity
control stay unchanged. This finite group does not close default migration.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tests/successor2044_inherited_v1"))
from binding import Inputs, bind_build, require, sha
import admission2044
import admission270
import lineage


def write(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as stream:
        stream.write(raw)
    require(Path(path).read_bytes() == raw, "complete exclusive result write")
    return dict(path=str(path), bytes=len(raw), sha256=sha(raw))


def checked(path, expected, inputs):
    raw = inputs.bind(path, expected["sha256"])
    if "bytes" in expected:
        require(len(raw) == expected["bytes"], "complete declared input length: " + str(path))
    if "git_blob_sha1" in expected:
        require(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
                == expected["git_blob_sha1"], "complete declared Git body: " + str(path))
    return raw


def contract(expected, inputs):
    raw = inputs.bind(HERE / "source-contract.json", expected)
    table = json.loads(raw)
    require(table["schema"] == "heptatorch.successor2044.inherited-cat4-source.v1"
            and table["scope"] == dict(groups=["cat4"], cases=4, frames=4, native_sessions=4,
                                       original_success_cases=3, expanded_capacity_controls=1),
            "fixed original four-packet scope and complete denominators")
    require(table["source_sha256"] == admission2044.SOURCE
            and table["native_sha256"] == admission2044.IMAGE
            and table["functions"] == 2044 and table["units"] == 37,
            "same exact observed successor source and native")
    for name, pin in table["runtime_files"].items():
        require(Path(name).name == name and name != "source-contract.json",
                "noncircular fixed local runtime file population")
        checked(HERE / name, pin, inputs)
    actual = set()
    for path in HERE.iterdir():
        if path.suffix not in (".py", ".json"):
            continue
        value = path.lstat()
        require(stat.S_ISREG(value.st_mode) and value.st_nlink == 1
                and not path.is_symlink(), "ordinary single-link declared local source")
        actual.add(path.name)
    require(actual == set(table["runtime_files"]) | {"source-contract.json"},
            "complete declared local Python/JSON population without hidden aliases or special files")
    for relative, pin in table["repository_inputs"].items():
        path = Path(relative)
        require(not path.is_absolute() and ".." not in path.parts and str(path) == relative,
                "canonical repository dependency path")
        checked(ROOT / path, pin, inputs)
    return table


def load_process(inputs, table):
    path = ROOT / "tests/current_runtime_process.py"
    raw = checked(path, table["repository_inputs"]["tests/current_runtime_process.py"], inputs)
    module = importlib.util.module_from_spec(importlib.util.spec_from_file_location(
        "successor2044_original_process_supervisor", path))
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def read_runner(directory, actual, command, inputs):
    recorded = json.loads(inputs.bind(directory / "runner.json"))
    require(recorded == actual and recorded["argv"] == command
            and recorded["timeout_seconds"] == 600, "exact original cat4 supervised invocation")
    admission270.complete_runner(recorded)
    require(not recorded["running_descendants_after_cleanup"], "no surviving original cat4 descendants")
    for stream in ("stdout", "stderr"):
        raw = inputs.bind(directory / ("runner." + stream), recorded[stream + "_sha256"])
        require(len(raw) == recorded[stream + "_bytes"], "complete actual cat4 " + stream)
    return recorded


def read_adapter(directory, inputs, build_sha, build):
    path = HERE / "qualify.py"
    raw = inputs.bind(path)
    name = "successor2044_cat4_full_original_reader"
    module = importlib.util.module_from_spec(importlib.util.spec_from_file_location(name, path))
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    report_raw = inputs.bind(directory / "report.json")
    report = json.loads(report_raw)
    compared = module.qualify_cat4(report, ROOT, build, build_sha, directory, inputs)
    require(compared["cases"] == compared["frames"] == compared["native_sessions"] == 4
            and compared["original_success_cases"] == 3 and compared["expanded_capacity_controls"] == 1
            and compared["owner_observations"] == compared["native_EOF_observations"] == 8
            and compared["exact_source_binding_recomputed"] is True
            and compared["new_native_execution_by_qualification"] is False
            and compared["Torch_executed_by_qualification"] is False
            and compared["original_failure_reference_reclassified"] is False,
            "all four original packets, three exact responses, separate capacity growth and eight Owner reads")
    expected = set()
    for name in inputs.records:
        path = Path(name)
        if path.is_relative_to(directory):
            expected.add(path.relative_to(directory).as_posix())
    actual = set()
    for path in directory.rglob("*"):
        value = path.lstat()
        require(not path.is_symlink(), "no unrecorded alias in the complete cat4 output")
        if stat.S_ISDIR(value.st_mode):
            continue
        require(stat.S_ISREG(value.st_mode) and value.st_nlink == 1,
                "no special or multiply linked output")
        actual.add(path.relative_to(directory).as_posix())
    require(actual == expected, "every physical original cat4 file was independently read; no extra files")
    return dict(report_sha256=sha(report_raw), comparison=compared,
                physical_file_count=len(actual), every_output_full_read=True)


def verify_domain(bodies, inputs):
    table = json.loads(inputs.bind(HERE / "source-domain.json"))
    old_raw = inputs.bind(ROOT / "tools/current_runtime/source/runtime.hepta",
                          "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
    _, old_order, old = lineage.functions(old_raw)
    require(len(old_order) == 800 and len(bodies) == 2044
            and table["schema"] == "heptatorch.successor2044.cat4-full-kernel-source.v1"
            and table["before"] == lineage.BEFORE and table["after"] == lineage.AFTER,
            "complete real ancestor and successor source identities")
    names = ["cat", "stack", "concat_command", "concat_extent", "concat_dimension",
             "concat_shape", "tensor_join", "concat_target", "concat_part", "concat_copy",
             "back_concat", "concat_channels_last", "concat_layout", "incoming_describe_cat",
             "incoming_concat_part", "concat_forward_target", "concat_forward_part",
             "concat_forward_copy", "concat_forward_layout", "concat_forward"]
    require(table["kernel_names"] == names
            and [row["name"] for row in table["whole_unchanged_kernel_functions"]] == names,
            "independent fixed cat and stack kernel population")
    for row in table["whole_unchanged_kernel_functions"]:
        name = row["name"]
        raw = row["text"].encode()
        require(raw == old[name] == bodies[name]
                and lineage.pin(raw) == {key: row[key] for key in ("bytes", "sha256", "git_blob_sha1")},
                "entire retained cat/stack kernel: " + name)
    require(table["changed_dispatch_semantics_claimed"] is False and table["native_executed"] is False,
            "source relation never substitutes for this candidate's new native execution")
    return dict(whole_unchanged_kernels=names, whole_original_inverse_admitted=True,
                numeric_results_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-directory", type=Path, required=True)
    parser.add_argument("--expected-build-sha256", required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
            and sys.version_info[:2] == (3, 12), "isolated unchanged CPython3.12 supervisor")
    output = args.output.absolute()
    require(output.parent.resolve(strict=True) == output.parent
            and not output.exists() and not output.is_symlink()
            and not output.is_relative_to(ROOT), "fresh independent canonical result directory")
    directory = args.build_directory.resolve(strict=True)
    require(directory == args.build_directory.absolute(), "canonical selected complete own-cold build")
    output.mkdir(exist_ok=False)
    process_directory = output / "execution"
    process_directory.mkdir()
    group_directory = output / "cat4"
    inputs = Inputs()
    result = dict(schema="heptatorch.successor2044.inherited-cat4.v1", status="RUNNING",
                  source_sha256=admission2044.SOURCE, native_sha256=admission2044.IMAGE,
                  groups=["cat4"], all35_groups_qualified=False,
                  f64_view1124_qualified=False, default_runtime_changed=False,
                  historical_numeric_results_transferred=False,
                  full_pytorch_rewrite_complete=False, original_failed_attempts_preserved=True,
                  Torch_executed=False, original_capacity_failure_reference_reclassified=False)
    error = None
    try:
        table = contract(args.expected_contract_sha256, inputs)
        built, bodies = bind_build(directory, args.expected_build_sha256, inputs)
        require(len(bodies) == 2044, "whole current2044 HIA body population")
        result["source_domain"] = verify_domain(bodies, inputs)
        result["admission_before"] = built
        supervisor = load_process(inputs, table)
        command = [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"),
                   "--repository", str(ROOT), "--build-directory", str(directory),
                   "--expected-build-sha256", args.expected_build_sha256,
                   "--output", str(group_directory)]
        result["command"] = command
        actual = supervisor.execute(command, process_directory, 600, cwd=ROOT)
        result["runner"] = read_runner(process_directory, actual, command, inputs)
        result["physical_readback"] = read_adapter(group_directory, inputs, args.expected_build_sha256, directory)
        after, _ = bind_build(directory, args.expected_build_sha256, inputs)
        require(after == built, "same whole actual cold build after every inherited case")
        changed = inputs.recheck()
        require(changed == [], "all bound original and successor inputs unchanged")
        result.update(status="PASS_SUCCESSOR_ORIGINAL_CAT4_ONLY", cases=4, frames=4,
                      native_sessions=4, original_success_cases=3, expanded_capacity_controls=1,
                      owner_observations=8, native_EOF_observations=8,
                      remaining_original_groups=34, original35_total_cases=16365,
                      separate_f64_view_required_cases=1124,
                      all_bound_inputs_unchanged=True, inputs=inputs.records)
    except BaseException as caught:
        error = dict(type=type(caught).__name__, message=str(caught), traceback=traceback.format_exc())
        result.update(status="FAIL_SUCCESSOR_ORIGINAL_CAT4", error=error, inputs=inputs.records)
        traceback.print_exc(file=sys.stderr)
    finally:
        changed = inputs.recheck()
        result["changed_inputs"] = changed
        if changed:
            result["status"] = "FAIL_SUCCESSOR_ORIGINAL_CAT4"
        result["error"] = error
        result["all_partial_outputs_preserved"] = True
        write(output / "qualification.json", result)
        print(json.dumps({k: v for k, v in result.items()
                          if k not in ("inputs", "admission_before", "runner", "physical_readback")},
                         sort_keys=True))
    return 0 if result["status"] == "PASS_SUCCESSOR_ORIGINAL_CAT4_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
