#!/usr/bin/env python3
"""Observe this runner's real cold2711 bytes before writing a native identity lock."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GATES = ROOT / "tests/rankn_clone_leaf_overlap_v1"


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "whole source unchanged during import")
    return value


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--execution-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    execution, output = args.execution_root.absolute(), args.output.absolute()
    need(not output.exists() and not output.is_relative_to(ROOT), "fresh complete cold readback output")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(status="FAIL_OBSERVED_COLD_BUILD_ADMISSION_PRESERVED", native_executed=False,
                  Torch_executed=False, numerical_qualification=False)
    try:
        baseline = load(ROOT / "tools/ci/common2699_full_gates_v1/run.py",
                        "fresh2711_complete_original_three_build_binder")
        base_lock, unused = baseline.fixed_inputs()
        parent = baseline.bind_build(execution, base_lock)
        save(output / "complete-original2699-before.json", parent)
        binder = load(GATES / "binding.py", "fresh2711_complete_original_new_native_admission")
        build = execution / "common2711-build"
        native_report = build / "native/build.json"
        binary = build / "native/heptatorch"
        actual = binder.reader.bind(native_report, binary, binder.SOURCE)
        raw = binder.reader.read(native_report)
        native = json.loads(raw)
        need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["objects_reused"] is False
             and native["all_inputs_unchanged"] is True and native["functions"] == 2711
             and actual["functions"] == 2711 and actual["objects"] == native["units_planned"]
             == len(native["units"]) and len(native["processes"]) == len(native["units"]) + 1,
             "every new source/object/process was actually cold compiled")
        need(binder.identity(build / "aggregate.hepta")["sha256"] == binder.SOURCE
             and binder.identity(binary)["sha256"] == actual["native_sha256"],
             "whole actual source and native bytes, never an inferred ELF")
        observed = dict(status="OBSERVED_COMPLETE_COLD_BUILD", functions=2711,
            source_sha256=binder.SOURCE, native_sha256=actual["native_sha256"],
            units=len(native["units"]), portable_inputs=len(native["inputs"]))
        lock_path = GATES / "execution-lock.json"
        need(not lock_path.exists(), "no historical or guessed native identity lock may preexist")
        encoded = (json.dumps(observed, sort_keys=True, indent=2) + "\n").encode()
        with lock_path.open("xb") as stream:
            stream.write(encoded)
        with (output / "observed-execution-lock.json").open("xb") as stream:
            stream.write(encoded)
        bound = binder.bind(native_report, binary, execution / "common2699-build/aggregate.hepta",
            execution / "common2699-build/native/build.json", execution / "donor2553/aggregate.hepta",
            execution / "common2678-build/native/build.json", execution / "common2671-build/native/build.json")
        need(bound["complete_original_common2699_admission"] == parent
             and binder.reader.read(native_report) == raw and lock_path.read_bytes() == encoded,
             "all complete three-layer baseline and new cold artifacts remain unchanged")
        report.update(status="PASS_OBSERVED_COMPLETE_COLD2711_AND_ALL_THREE_BASE_BUILDS",
            observed_execution=observed, observed_lock=binder.identity(lock_path),
            native_build_report=binder.identity(native_report), complete_binding=bound,
            complete_source_object_stream_and_input_readback=True,
            entire_original_2699_2678_2671_admission_reexecuted=True)
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        save(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], observed_execution=report["observed_execution"]),
                     sort_keys=True))


if __name__ == "__main__":
    main()
