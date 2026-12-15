#!/usr/bin/env python3
"""Preserve the complete original mode-zero56 OPEN result on common2322."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "parent-application", "original-repository", "reference-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    references = args.reference_root.resolve(strict=True)
    helper_path = repository / "tests/triangle_captured_training_v1/functional_sgd120.py"
    assert hashlib.sha256(helper_path.read_bytes()).hexdigest() == "a01ca18bb54ae2de91ab5cbaac9aca8c86a85b0d380fe0a780d7bdbff892f891"
    helper = load(helper_path, "common2322_mode0_original_helper")
    identity, need, dump = helper.identity, helper.need, helper.dump
    inherited_lock_path = helper_path.with_name("functional-sgd120-inputs.json")
    inherited = json.loads(inherited_lock_path.read_text())
    lock_path = repository / "tests/typed_owned_sgd_pytorch_v1/original-inputs.json"
    need(identity(lock_path)["sha256"] == "b9d3ef6c232a718eff47f6fe4b730386df9e7075bfeb1a71b1b30db8cd084ae2",
         "complete frozen original mode-zero cases and source lock")
    lock = json.loads(lock_path.read_text())
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    pins = {str(p): identity(p) for p in (Path(__file__).resolve(), HERE / "binding.py", HERE / "inputs.json",
        lock_path, helper_path, inherited_lock_path)}
    report = dict(schema="heptatorch.triangle-integrated.original-mode0-56.v1", status="RUNNING",
        processes=[], gates={}, original_gate_source_edits=0, original_failure_reclassified=False,
        actual_torch_executed_this_run=False, full_pytorch_rewrite_complete=False, qualification_producers=pins)
    try:
        for relative, expected in lock["sources"].items():
            p = (repository if relative.startswith("tools/") else original) / relative
            need(identity(p) == expected, "unchanged complete original producer: " + relative)
            pins[str(p)] = expected
        for label, expected_files in lock["historical_references"].items():
            need({p.name for p in (references / label).iterdir()} == set(expected_files), "complete original actual reference census")
            for name, expected in expected_files.items():
                p = references / label / name
                need(identity(p) == expected, "whole independent original actual reference")
                pins[str(p)] = expected
        binding = load(HERE / "binding.py", "common2322_atomic_source_build_binding")
        before, _ = binding.bind_application(args.application.resolve(strict=True), args.parent_application.resolve(strict=True),
            repository, inherited, helper, output / "build-before.json")
        report["build"] = before
        binary = args.application.resolve(strict=True) / "native-first/heptatorch"
        report["binary"] = identity(binary)
        sources = dict(domain24="domain_run.py", wd16="alpha_range_run.py", lr16="lr_range_run.py")

        def run(label):
            argv = [sys.executable, "-I", "-S", "-B", str(original / "tests/typed_owned_sgd_weight_decay_v1" / sources[label]),
                "--binary", str(binary), "--repository", str(original), "--reference", str(references / label),
                "--output", str(output / label)]
            child = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=600, check=False)
            directory = output / "processes" / label
            directory.mkdir()
            for name, raw in (("stdout", child.stdout), ("stderr", child.stderr)):
                (directory / (name + ".bin")).write_bytes(raw)
            row = dict(stage=label, argv=argv, exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True,
                stdout=identity(directory / "stdout.bin"), stderr=identity(directory / "stderr.bin"))
            dump(directory / "process.json", row)
            return row

        with ThreadPoolExecutor(max_workers=3) as pool:
            report["processes"] = list(pool.map(run, sources))
        need(all(row["exit_code"] == 2 and row["stderr"]["bytes"] == 0 for row in report["processes"]),
             "each unchanged original gate must retain its exact complete OPEN exit2 result")
        total = dict(cases=0, namespace_differences=0, reference_image_mismatches=0,
                     owner_observations=0, cumulative_raw_bytes=0)
        for label, population in lock["populations"].items():
            path = output / label / "report.json"
            native = json.loads(path.read_text())
            need(native["status"] == "OPEN_TORCH_ERROR_STATE_NAMESPACE_DIFFERENCE"
                 and native["cases_executed"] == population["cases"]
                 and native["torch_error_state_namespace_differences"] == population["expected_mode0_state_differences"]
                 and native["reference_image_mismatches"] == 0
                 and native["native_transactional_refusal_contract_preserved"] is True
                 and native["all_inputs_unchanged"] is True
                 and native["binary"]["sha256"] == before["native_sha256"]
                 and native["all_raw_owner_observations_read_back"] == native["owner_storage"]["actual_observations"],
                 "complete original OPEN and whole-Owner rollback/readback on the common ELF")
            report["gates"][label] = dict(report=identity(path), status=native["status"],
                cases=native["cases_executed"], namespace_differences=native["torch_error_state_namespace_differences"],
                complete_owner_observations=native["all_raw_owner_observations_read_back"],
                cumulative_raw_bytes=native["owner_storage"]["cumulative_raw_bytes"])
            total["cases"] += native["cases_executed"]
            total["namespace_differences"] += native["torch_error_state_namespace_differences"]
            total["owner_observations"] += native["all_raw_owner_observations_read_back"]
            total["cumulative_raw_bytes"] += native["owner_storage"]["cumulative_raw_bytes"]
        after, _ = binding.bind_application(args.application.resolve(strict=True), args.parent_application.resolve(strict=True),
            repository, inherited, helper, output / "build-after.json")
        need(before == after and all(identity(p) == expected for p, expected in pins.items()),
             "all complete common build inputs, actual references and original producers unchanged")
        need(total == dict(cases=56, namespace_differences=36, reference_image_mismatches=0,
             owner_observations=3160, cumulative_raw_bytes=2208915840), "complete unchanged original56 denominators")
        report.update(status="OPEN_TORCH_ERROR_STATE_NAMESPACE_DIFFERENCE", totals=total,
            complete_original56_executed=True, actual_native_executed=True, all_inputs_unchanged=True,
            native_atomic_rollback_contract_preserved=True, expected_exit_code=2)
    except BaseException:
        report.update(status="FAIL_COMMON2322_ORIGINAL_MODE0_OBSERVATION", failure=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "totals", "binary", "expected_exit_code")}, sort_keys=True))
    raise SystemExit(2)


if __name__ == "__main__":
    main()
