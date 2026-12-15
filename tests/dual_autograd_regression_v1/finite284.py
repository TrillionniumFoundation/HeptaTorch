#!/usr/bin/env python3
"""Run the unchanged complete284 successor regression on the exact dual2154 image."""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "tests/dual_autograd_v1/binding.py": "627a5006947bf5c9490d86398bba3d3027a69b78677d8b91fd5ba845c626a073",
    "tests/typed_chain2077_recovery_v1/archive_reference.py": "bcdbc2289390eaf6a2aec7aa037149b74e3d3e3df14a2355c722df601ff210e1",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/typed_backward_original_finite_v1/run.py": "da94e5a653865e8ff5dd4fdb2423db57574fb035c777f445587a7be2a1f7a3a6",
}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def need(ok, message):
    if not ok:
        raise ValueError(message)


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated complete native regression")
    out, build = args.output.resolve(), args.build.resolve(strict=True)
    out.mkdir(parents=True, exist_ok=False)
    for name, pin in PINS.items():
        need(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == pin, "fixed complete source: " + name)
    custody = load("dual284_whole_inputs", ROOT / "tests/typed_chain2077_recovery_v1/archive_reference.py")
    inputs = custody.WholeInputs()
    inputs.read(Path(__file__).resolve())
    for name, pin in PINS.items():
        inputs.read(ROOT / name, dict(sha256=pin))
    binding = load("dual284_binding", ROOT / "tests/dual_autograd_v1/binding.py")
    supervisor = load("dual284_supervisor", ROOT / "tests/current_runtime_process.py")
    report = dict(schema="heptatorch.dual2154.finite284.complete-build-regression.v1", status="RUNNING",
        profile="dual2154", native_executed=False, fresh_Torch_execution=False,
        frozen_original_qualification_transferred=False, full_pytorch_rewrite_complete=False, failures=[])
    try:
        built, inverse, binary = binding.bind_build(ROOT, build, "dual2154", inputs)
        report.update(complete_current_build=built, complete_artifact_reader_inverse=inverse)
        directory = out / "execution"
        directory.mkdir()
        command = [sys.executable, "-I", "-S", "-B", str(ROOT / "tests/typed_backward_original_finite_v1/run.py"),
            "--binary", str(binary), "--output", str(out / "native"), "--repository", str(ROOT)]
        try:
            with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
                result = supervisor.execute(command, directory, 3600, cwd=ROOT, mirror_stderr=False)
        finally:
            if (directory / "runner.json").is_file():
                report["execution"] = json.loads((directory / "runner.json").read_bytes())
        need(result == report["execution"] and result["exit_code"] == 0 and result["started"]
             and result["stdout_EOF"] and result["stderr_EOF"] and not result.get("timed_out")
             and not result["forced_cleanup"] and not result["cleanup_errors"] and result["stderr_bytes"] == 0,
             "actual complete native runner and both streams")
        for channel in ("stdout", "stderr"):
            inputs.read(directory / ("runner." + channel),
                dict(bytes=result[channel + "_bytes"], sha256=result[channel + "_sha256"]))
        raw = inputs.read(out / "native/report.json")
        native = json.loads(raw)
        need(native["status"] == "PASS_NATIVE_ORIGINAL_FINITE_SUCCESSOR_REGRESSION"
             and native["complete284"] is True and native["cases_executed"] == 284
             and native["actual_torch_executed"] is False and native["original_results_modified"] is False,
             "complete frozen population executed with original expectations")
        need(native["counts"] == {
            "leaf": dict(cases=136, original_finite=120, retained_refusals=12, explicit_nonfinite_migrations=4),
            "chain": dict(cases=148, original_finite=132, retained_refusals=12, explicit_nonfinite_migrations=4)},
            "exact complete leaf and chain denominators")
        need(binding.bind_build(ROOT, build, "dual2154", inputs)[0] == built,
             "whole current build and every artifact unchanged")
        report.update(status="PASS_DUAL2154_COMPLETE284_NATIVE_REGRESSION", native_executed=True,
            native_report=custody.identity(raw),
            counts={k: native[k] for k in ("counts", "cases_executed", "backwards", "full17_images",
                "transaction_rollbacks", "frames", "final_reclaimed_cases")},
            complete_current_inputs=inputs.recheck())
    except BaseException as error:
        report["status"] = "FAIL"
        report["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        dump(out / "report.json", report)
        print(json.dumps({k: report.get(k) for k in ("status", "counts", "failures")}), flush=True)
    return 0 if report["status"] == "PASS_DUAL2154_COMPLETE284_NATIVE_REGRESSION" else 1


if __name__ == "__main__":
    raise SystemExit(main())
