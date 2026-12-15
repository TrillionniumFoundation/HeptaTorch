#!/usr/bin/env python3
"""Run and physically reread the original270 cases on the exact Bool2044 image.

This is one complete inherited group, not a replacement default-runtime result.
No original recipe, numeric comparison, refusal threshold or Owner predicate is
edited. Other34 groups and the separate F64-view regression remain mandatory.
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
import admission2044
import admission270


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
    require(table["schema"] == "heptatorch.successor2044.inherited-base270-source.v1"
            and table["scope"] == dict(groups=["base270"], cases=270, frames=284,
                                       native_sessions=270, original_refusal_pairs=14),
            "fixed original270 scope and complete denominators")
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
            and recorded["timeout_seconds"] == 1800, "exact original270 supervised invocation")
    admission270.complete_runner(recorded)
    require(not recorded["running_descendants_after_cleanup"], "no surviving original270 descendants")
    for stream in ("stdout", "stderr"):
        raw = inputs.bind(directory / ("runner." + stream), recorded[stream + "_sha256"])
        require(len(raw) == recorded[stream + "_bytes"], "complete actual original270 " + stream)
    return recorded


def read_adapter(directory, inputs, build_sha):
    raw = inputs.bind(directory / "report.json")
    report = json.loads(raw)
    adapter_reference = report["current_adapter"]
    require(adapter_reference["path"] == "current-adapter.json",
            "exact current adapter receipt location")
    adapter_raw = inputs.bind(directory / adapter_reference["path"], adapter_reference["sha256"])
    adapter = json.loads(adapter_raw)
    require(adapter["schema"] == "heptatorch.current-runtime.original270-adapter.v1"
            and adapter["status"] == adapter_reference["status"] == "PASS"
            and adapter["prepare_only"] is False and adapter["original_runner_exit"] == 0
            and adapter["error"] is None and adapter["changed_inputs"] == [],
            "actual unmodified original270 runner and complete adapter lifetime")
    proof = adapter["binding"]
    require(proof["source_sha256"] == admission2044.SOURCE
            and proof["native_sha256"] == admission2044.IMAGE
            and proof["actual_build_sha256"] == build_sha and proof["functions"] == 2044
            and proof["units"] == 37
            and proof["runtime_rebindings"] == ["prepare.owner_module", "prepare.admission_module"]
            and proof["original_runner_and_comparator_source_unchanged"] is True
            and proof["original_numeric_inputs_assertions_tolerances_and_Torch_setup_unchanged"] is True
            and proof["runtime_qualification_transferred"] is False,
            "explicit actual source/Owner/admission binding without inherited numerical credit")
    original = inputs.bind(directory / "report.before-current-binding.json",
                           adapter_reference["original_runner_report_sha256"])
    unwrapped = dict(report)
    del unwrapped["current_adapter"]
    require(json.loads(original) == unwrapped,
            "all original runner report fields preserved before separate adapter metadata")
    for name, pin in adapter["inputs"].items():
        data = inputs.bind(Path(name), pin["sha256"])
        require(len(data) == pin["bytes"]
                and stat.S_IMODE(Path(name).stat().st_mode) == pin["mode"],
                "whole original adapter input remains unchanged: " + name)
    compared = admission270.qualify_current270(report, build_sha, directory, inputs)
    require(compared["cases"] == 270 and compared["frames"] == 284
            and compared["native_sessions"] == 270 and compared["refusal_pairs"] == 14
            and compared["oracle_provenance_checks"] == 11
            and compared["actual_Torch_reference"] is True,
            "every original numeric, transport, Owner and Torch predicate")
    return dict(report_sha256=sha(raw), adapter_sha256=sha(adapter_raw), comparison=compared)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-directory", type=Path, required=True)
    parser.add_argument("--expected-build-sha256", required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--torch-python", type=Path, required=True)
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
    torch_python = args.torch_python.absolute()
    require(torch_python.is_file(), "explicit original pinned Torch interpreter")
    output.mkdir(exist_ok=False)
    process_directory = output / "execution"
    process_directory.mkdir()
    group_directory = output / "base270"
    inputs = Inputs()
    result = dict(schema="heptatorch.successor2044.inherited-base270.v1", status="RUNNING",
                  source_sha256=admission2044.SOURCE, native_sha256=admission2044.IMAGE,
                  groups=["base270"], all35_groups_qualified=False,
                  f64_view1124_qualified=False, default_runtime_changed=False,
                  historical_numeric_results_transferred=False,
                  full_pytorch_rewrite_complete=False, original_failed_attempts_preserved=True)
    error = None
    try:
        table = contract(args.expected_contract_sha256, inputs)
        inputs.bind(torch_python.resolve(strict=True))
        built, bodies = bind_build(directory, args.expected_build_sha256, inputs)
        require(len(bodies) == 2044, "whole current2044 HIA body population")
        result["admission_before"] = built
        supervisor = load_process(inputs, table)
        command = [str(torch_python), "-B", str(HERE / "current270.py"),
                   "--build-directory", str(directory),
                   "--expected-build-sha256", args.expected_build_sha256,
                   "--output", str(group_directory)]
        result["command"] = command
        actual = supervisor.execute(command, process_directory, 1800, cwd=ROOT)
        result["runner"] = read_runner(process_directory, actual, command, inputs)
        result["physical_readback"] = read_adapter(group_directory, inputs, args.expected_build_sha256)
        after, _ = bind_build(directory, args.expected_build_sha256, inputs)
        require(after == built, "same whole actual cold build after every inherited case")
        changed = inputs.recheck()
        require(changed == [], "all bound original and successor inputs unchanged")
        result.update(status="PASS_SUCCESSOR_ORIGINAL270_ONLY", cases=270, frames=284,
                      native_sessions=270, original_refusal_pairs=14, oracle_provenance_checks=11,
                      remaining_original_groups=34, original35_total_cases=16365,
                      separate_f64_view_required_cases=1124,
                      all_bound_inputs_unchanged=True, inputs=inputs.records)
    except BaseException as caught:
        error = dict(type=type(caught).__name__, message=str(caught), traceback=traceback.format_exc())
        result.update(status="FAIL_SUCCESSOR_ORIGINAL270", error=error, inputs=inputs.records)
        traceback.print_exc(file=sys.stderr)
    finally:
        changed = inputs.recheck()
        result["changed_inputs"] = changed
        if changed:
            result["status"] = "FAIL_SUCCESSOR_ORIGINAL270"
        result["error"] = error
        result["all_partial_outputs_preserved"] = True
        write(output / "qualification.json", result)
        print(json.dumps({k: v for k, v in result.items()
                          if k not in ("inputs", "admission_before", "runner", "physical_readback")},
                         sort_keys=True))
    return 0 if result["status"] == "PASS_SUCCESSOR_ORIGINAL270_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
