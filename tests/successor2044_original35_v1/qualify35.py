#!/usr/bin/env python3
"""Execute the unchanged original35 live-reference cases on actual Bool2044.

Original reports, full6344 transport pairs, complete84-word Owner journals,
4positive and18negative controls are retained. No historical PASS is inherited.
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
sys.path.insert(0, str(HERE))
from binding import Inputs, bind_build, require, sha
import admission35
import source_bridge
import physical35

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
    require(table["schema"] == "heptatorch.successor2044.inherited-original35-source.v1"
            and table["scope"] == dict(groups=["current35"], cases=35, frames=6344,
                                       compared_values=2590274, positive_controls=4, negative_controls=18,
                                       preserved_explicit_state_version_differences=283),
            "fixed original35 scope and complete denominators")
    require(table["source_sha256"] == source_bridge.SOURCE
            and table["native_sha256"] == source_bridge.IMAGE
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
            and recorded["timeout_seconds"] == 1800, "exact original35 supervised invocation")
    admission35.complete_runner(recorded)
    require(not recorded["running_descendants_after_cleanup"], "no surviving original35 descendants")
    for stream in ("stdout", "stderr"):
        raw = inputs.bind(directory / ("runner." + stream), recorded[stream + "_sha256"])
        require(len(raw) == recorded[stream + "_bytes"], "complete actual original35 " + stream)
    return recorded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-directory", type=Path, required=True)
    parser.add_argument("--expected-build-sha256", required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--torch-python", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
            and sys.version_info[:2] == (3, 12), "isolated original CPython3.12 supervisor")
    output = args.output.absolute()
    require(output.parent.resolve(strict=True) == output.parent and not output.exists()
            and not output.is_symlink() and not output.is_relative_to(ROOT),
            "fresh independent canonical original35 result directory")
    directory = args.build_directory.resolve(strict=True)
    require(directory == args.build_directory.absolute(), "canonical actual own-cold build directory")
    torch_python = args.torch_python.absolute()
    require(torch_python.is_file(), "explicit original pinned Torch interpreter")
    output.mkdir(exist_ok=False)
    process_directory = output / "execution"
    process_directory.mkdir()
    group_directory = output / "original35"
    inputs = Inputs()
    result = dict(schema="heptatorch.successor2044.inherited-original35.v1", status="RUNNING",
                  source_sha256=source_bridge.SOURCE, native_sha256=source_bridge.IMAGE,
                  groups=["current35"], all35_groups_qualified=False,
                  f64_view1124_qualified=False, default_runtime_changed=False,
                  historical_numeric_results_transferred=False, full_pytorch_rewrite_complete=False)
    error = None
    try:
        table = contract(args.expected_contract_sha256, inputs)
        inputs.bind(torch_python.resolve(strict=True))
        built, bodies = bind_build(directory, args.expected_build_sha256, inputs)
        require(len(bodies) == 2044, "complete actual2044 source function population")
        result["admission_before"] = built
        _, _, source_proof = source_bridge.source_domain(built, bodies, inputs)
        result["source_domain_before"] = source_proof
        supervisor = load_process(inputs, table)
        command = [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"),
                   "--build-directory", str(directory), "--expected-build-sha256",
                   args.expected_build_sha256, "--torch-python", str(torch_python),
                   "--output", str(group_directory)]
        result["command"] = command
        actual = supervisor.execute(command, process_directory, 1800, cwd=ROOT)
        result["runner"] = read_runner(process_directory, actual, command, inputs)
        result["physical_readback"] = physical35.read_group(
            group_directory, directory, built, bodies, args.expected_build_sha256,
            inputs, torch_python, sys.executable, HERE)
        after, _ = bind_build(directory, args.expected_build_sha256, inputs)
        require(after == built, "entire actual cold build unchanged after all35 cases")
        changed = inputs.recheck()
        require(changed == [], "all original and successor inputs unchanged")
        result.update(status="PASS_SUCCESSOR_ORIGINAL35_ONLY", cases=35, frames=6344,
                      compared_values=2590274, positive_controls=4, negative_controls=18,
                      preserved_explicit_state_version_differences=283, oracle_provenance_checks=11,
                      other_original_groups_not_qualified_here=34, original35_total_cases=16365,
                      separate_f64_view_required_cases=1124, all_bound_inputs_unchanged=True,
                      inputs=inputs.records)
    except BaseException as caught:
        error = dict(type=type(caught).__name__, message=str(caught), traceback=traceback.format_exc())
        result.update(status="FAIL_SUCCESSOR_ORIGINAL35", error=error, inputs=inputs.records)
        traceback.print_exc(file=sys.stderr)
    finally:
        changed = inputs.recheck()
        result["changed_inputs"] = changed
        if changed:
            result["status"] = "FAIL_SUCCESSOR_ORIGINAL35"
        result["error"] = error
        result["all_partial_outputs_preserved"] = True
        write(output / "qualification.json", result)
        print(json.dumps({k: v for k, v in result.items() if k not in
                         ("inputs", "admission_before", "runner", "physical_readback", "source_domain_before")},
                         sort_keys=True))
    return 0 if result["status"] == "PASS_SUCCESSOR_ORIGINAL35_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
