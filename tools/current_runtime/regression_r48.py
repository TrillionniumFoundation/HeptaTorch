#!/usr/bin/env python3
"""Run the 3,918 original cases with complete current HIA unit binding.

The R47 workers, references, and comparators are reused unchanged. This entry
adds unit-to-cold-build validation and one to four concurrent whole groups,
preserving every original per-worker timeout.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import gc
import importlib.util
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).absolute().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


R = load("retained_r47_regression", HERE / "regression_r47.py")
UNIT = load("native_unit_binding", HERE / "native_build_binding_r48.py")


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("assembly", "native", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--records", type=Path)
    parser.add_argument("--groups", nargs="+")
    parser.add_argument("--max-workers", type=int, choices=(1, 2, 3, 4), default=2)
    parser.add_argument("--keep-raw-traces", action="store_true")
    args = parser.parse_args(arguments)
    R.require(sys.version_info >= (3, 12) and not sys.flags.optimize, "unoptimized Python 3.12+ required")
    assembly, native, output = args.assembly.absolute(), args.native.absolute(), args.output.absolute()
    R.nonsymlink(output)
    output.mkdir(parents=True, exist_ok=False)
    (output / "records").mkdir()
    (output / "groups").mkdir()
    controls = {"regression_r48.py": Path(__file__).absolute(), "regression_r47.py": Path(R.__file__),
                "native_build_binding_r48.py": Path(UNIT.__file__)}
    control_pins = {name: R.file_pin(path) for name, path in controls.items()}
    (output / "entry").mkdir()
    for name, path in controls.items():
        R.write_exact(output / "entry" / name, R.read(path, control_pins[name]))
    report = {"schema": "heptatorch.retained-native-regression.r48.v1", "status": "RUNNING", "groups": [],
              "torch_executed": False, "fresh_torch_reference_claimed": False,
              "reference_torch_git": R.TORCH_GIT, "full_pytorch_rewrite_complete": False,
              "maximum_parallel_workers": args.max_workers, "original_worker_timeouts_unchanged": True,
              "entries": control_pins, "archive_index": R.ARCHIVE_PIN, "not_rerun": [],
              "keep_raw_traces": args.keep_raw_traces,
              "records_origin": "committed compressed archive" if args.records is None else str(args.records.absolute())}
    R.save(output / "REPORT.json", report)
    try:
        checker, validator_pin = R.verified_checker()
        before = checker(assembly, native)
        units = UNIT.check_unit_binding(assembly, native)
        report.update(inputs=before, unit_binding=units, input_validator=validator_pin)
        records = R.Records(output / "records", None if args.records is None else args.records.absolute())
        groups = R.decode(records.get(R.GROUP_INDEX))
        R.require(len(groups) == len({row["group"] for row in groups}) == 19
                  and sum(row["cases"] for row in groups) == 3918, "complete original 19-group population required")
        names = {row["group"] for row in groups} if args.groups is None else set(args.groups)
        R.require(names and names <= {row["group"] for row in groups}, "unknown or empty whole-group selection")
        selected = [row for row in groups if row["group"] in names]
        report.update(selected_groups=[row["group"] for row in selected],
                      selected_cases=sum(row["cases"] for row in selected), available_groups=19, available_cases=3918,
                      group_index=R.pin(records.get(R.GROUP_INDEX)),
                      not_rerun=[{"group": row["group"], "cases": row["cases"], "reason": "not selected"}
                                 for row in groups if row["group"] not in names])
        prepared = [R.prepare_group(row, records, output, before["native"]) for row in selected]
        R.save(output / "records/RESTORED.json", records.restored)
        del records
        gc.collect()
        report["groups"] = [dict(row) for _, row in prepared]
        R.save(output / "REPORT.json", report)
        with ThreadPoolExecutor(max_workers=args.max_workers) as pool:
            futures = {pool.submit(R.run_group, directory, row, assembly, native, before["native"],
                                   args.keep_raw_traces): index for index, (directory, row) in enumerate(prepared)}
            for future in as_completed(futures):
                report["groups"][futures[future]] = future.result()
                R.save(output / "REPORT.json", report)
        report["inputs_unchanged"] = checker(assembly, native) == before
        report["unit_binding_unchanged"] = UNIT.check_unit_binding(assembly, native) == units
        report["entries_unchanged"] = all(R.file_pin(path) == control_pins[name] for name, path in controls.items())
        report.update(completed_groups=len(selected), passed_groups=sum(row["status"] == "PASS" for row in report["groups"]),
                      passed_cases=sum(row.get("passed", 0) for row in report["groups"]))
        report["status"] = ("PASS" if report["passed_groups"] == len(selected) and report["inputs_unchanged"]
                            and report["unit_binding_unchanged"] and report["entries_unchanged"] else "FAIL")
    except Exception as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    R.save(output / "REPORT.json", report)
    print(R.json.dumps({key: report.get(key) for key in ("status", "completed_groups", "passed_groups", "passed_cases", "selected_cases")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
