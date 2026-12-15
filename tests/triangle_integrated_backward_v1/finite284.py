#!/usr/bin/env python3
"""Execute the complete unchanged original finite284 gate on common2322."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary complete input file")
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_owners(native, report):
    """Read every retained complete gzip Owner and bind the entire raw census."""
    observations = logical = physical = 0
    expected_directories = set()
    for case in report["cases"]:
        folder = native / (case["kind"] + "-" + str(case["index"]).zfill(3) + "-" + case["name"])
        expected_directories.add(folder.name)
        rows = json.loads((folder / "owners.json").read_text())
        need(len(rows) == case["observations"] + case["rejected_frames"],
             "every original audit and rejected frame has its complete retained Owner")
        files = {}
        for row in rows:
            digest = row["sha256"]
            need(re.fullmatch("[0-9a-f]{64}", digest) is not None
                 and row["file"] == "owners/" + digest + ".bin.gz"
                 and isinstance(row["bytes"], int) and row["bytes"] > 0,
                 "literal original whole-Owner identity")
            path = folder / row["file"]
            if path not in files:
                need(path.is_file() and not path.is_symlink(), "ordinary retained complete Owner")
                with gzip.open(path, "rb") as stream:
                    raw = stream.read()
                need(len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == digest,
                     "complete original retained Owner, gzip EOF and CRC")
                files[path] = len(raw)
                physical += 1
            need(files[path] == row["bytes"], "consistent repeated whole-Owner length")
            observations += 1
            logical += row["bytes"]
        need({p for p in (folder / "owners").iterdir()} == set(files),
             "exact original physical Owner census for each case")
    need({p.name for p in native.iterdir() if p.is_dir() and p.name != "producer"} == expected_directories,
         "exact complete original284 case directory census")
    inventory = []
    for path in sorted(native.rglob("*")):
        need(not path.is_symlink(), "no substituted raw evidence path")
        if path.is_file():
            inventory.append(dict(path=path.relative_to(native).as_posix(), **identity(path)))
    payload = json.dumps(inventory, sort_keys=True, separators=(",", ":")).encode()
    return dict(status="PASS_COMPLETE_ORIGINAL284_OWNER_READBACK", cases=len(report["cases"]),
        owner_observations=observations, cumulative_raw_bytes=logical, physical_owner_files=physical,
        exact_case_and_owner_census=True, complete_gzip_crc_and_owner_hashes_checked=True,
        full_raw_files=len(inventory), inventory_sha256=hashlib.sha256(payload).hexdigest()), inventory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "parent-application", "original-repository", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    need(args.timeout > 0, "positive bounded native gate timeout")
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    application = args.application.resolve(strict=True)
    parent = args.parent_application.resolve(strict=True)
    lock_path = HERE / "finite284-inputs.json"
    lock = json.loads(lock_path.read_text())
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    pins = {str(p): identity(p) for p in (Path(__file__).resolve(), lock_path)}
    report = dict(schema="heptatorch.triangle-integrated.original-finite284.v1", status="RUNNING",
        actual_native_executed=False, actual_torch_executed_this_run=False,
        original_source_edits=0, original_mathematical_owner_and_rollback_predicates_unchanged=True,
        original_nonfinite_migrations_unchanged=True, earlier_image_pass_transferred=False,
        all_backward_family_populations_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        for relative, expected in lock["qualification_sources"].items():
            path = repository / relative
            need(identity(path) == expected, "complete frozen image-admission producer: " + relative)
            pins[str(path)] = expected
        helper = load(repository / "tests/triangle_captured_training_v1/functional_sgd120.py", "original284_helper")
        binding = load(repository / "tests/triangle_integrated_training_v1/binding.py", "original284_binding")
        inherited_lock = json.loads((repository / "tests/triangle_captured_training_v1/functional-sgd120-inputs.json").read_text())
        before, _ = binding.bind_application(application, parent, repository, inherited_lock, helper,
                                            output / "build-before.json")
        need(before["source"]["sha256"] == lock["source_sha256"]
             and before["native_sha256"] == lock["native_sha256"], "exact common2322 image")
        copied = output / "original-repository"
        for relative, expected in lock["original_sources"].items():
            path = original / relative
            need(identity(path) == expected, "whole unchanged original finite source: " + relative)
            pins[str(path)] = expected
            target = copied / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
            need(identity(target) == expected, "complete original source copy")
            pins[str(target)] = expected
        native = output / "native"
        binary = application / "native-first/heptatorch"
        argv = [sys.executable, "-I", "-S", "-B",
                str(copied / "tests/typed_backward_original_finite_v1/run.py"),
                "--binary", str(binary), "--repository", str(copied), "--output", str(native)]
        stdout, stderr = output / "native.stdout.bin", output / "native.stderr.bin"
        with stdout.open("wb") as out, stderr.open("wb") as err:
            child = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                   timeout=args.timeout, check=False)
        process = dict(argv=argv, exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True,
                       stdout=identity(stdout), stderr=identity(stderr))
        dump(output / "native.process.json", process)
        report.update(actual_native_executed=True, process=process)
        need(child.returncode == 0 and process["stderr"]["bytes"] == 0,
             "the unchanged complete original284 gate must exit zero with empty stderr")
        result = json.loads((native / "report.json").read_text())
        need(result["status"] == "PASS_NATIVE_ORIGINAL_FINITE_SUCCESSOR_REGRESSION"
             and result["complete284"] and result["cases_executed"] == result["final_reclaimed_cases"] == 284
             and result["counts"] == lock["expected_counts"] and len(result["cases"]) == 284
             and not result["actual_torch_executed"] and not result["original_results_modified"]
             and result["binary"]["sha256"] == lock["native_sha256"]
             and all(row["final_eight_tables_reclaimed"] and not row["original_expected_result_changed"]
                     for row in result["cases"]), "all original284 success and exact complete-population predicates")
        readback, inventory = read_owners(native, result)
        dump(output / "raw-files.json", inventory)
        readback["raw_inventory"] = identity(output / "raw-files.json")
        readback["native_report"] = identity(native / "report.json")
        dump(output / "owner-readback.json", readback)
        after, _ = binding.bind_application(application, parent, repository, inherited_lock, helper,
                                           output / "build-after.json")
        need(before == after and all(identity(p) == expected for p, expected in pins.items()),
             "complete common build, parent, original comparators and admission producers unchanged")
        report.update(status="PASS_ORIGINAL_FINITE284_ON_TRIANGLE_INTEGRATED2322",
            source=before["source"], binary=identity(binary), functions=2322,
            build_before=identity(output / "build-before.json"), build_after=identity(output / "build-after.json"),
            complete_build_rechecks_equal=True, original_native_report=identity(native / "report.json"),
            owner_readback=readback, qualification_producers=pins, complete_original284=True,
            counts=result["counts"], backwards=result["backwards"], frames=result["frames"],
            transaction_rollbacks=result["transaction_rollbacks"], full17_images=result["full17_images"],
            all_complete_inputs_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_ORIGINAL_FINITE284_ON_TRIANGLE_INTEGRATED2322",
                      error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "counts", "backwards", "frames", "transaction_rollbacks", "owner_readback")}, sort_keys=True))


if __name__ == "__main__":
    main()
