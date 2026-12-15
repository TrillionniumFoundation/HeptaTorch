#!/usr/bin/env python3
"""Run one original Sum32 worker with full admission and process diagnostics."""
import argparse
import json
from pathlib import Path
import resource
import runpy
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-directory", type=Path, required=True)
    parser.add_argument("--expected-build-sha256", required=True)
    parser.add_argument("--case-index", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    helper = runpy.run_path(str(HERE / "run.py"), run_name="sum32_diagnostic_helpers")
    load, need, dump = (helper[name] for name in ("load", "need", "dump"))
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated execution with original assertions")
    need(0 <= args.case_index < 32, "one original ordered case")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source_path = ROOT / "tests/common2019_originalsum32_v1/source.py"
    source = load(source_path, "sum32_diagnostic_original_source", helper["SOURCE_READER"])
    inputs = source.Inputs()
    result = dict(schema="heptatorch.owned2269.original-sum32-diagnostic.v1",
                  status="FAIL", case_index=args.case_index, full32_qualified=False,
                  full_pytorch_rewrite_complete=False, original_worker_modified=False,
                  historical_qualification_transferred=False)
    started = time.monotonic()
    code = 1
    try:
        for path in (Path(__file__), HERE / "run.py", HERE / "worker.py", HERE / "derive.py", source_path):
            inputs.bind(path)
        dump(out / "original-source-proof.json", source.verify(inputs))
        fixed_path = ROOT / "tests/current_runtime_fixtures.py"
        fixed = load(fixed_path, "sum32_diagnostic_fixtures", source.FROZEN_SHA[str(fixed_path.relative_to(ROOT))])
        baseline = fixed.restore_baseline(ROOT, out / "frozen700", inputs)
        dump(out / "original-legacy-proof.json", fixed.verify_legacy_sources(ROOT, baseline, inputs))
        fixture_path = ROOT / "tests/common2019_originalsum32_v1/fixture_gate.py"
        inputs.bind(fixture_path, helper["FIXTURE_READER"])
        fixture = load(fixture_path, "sum32_diagnostic_qualifier", helper["FIXTURE_READER"])
        restoration = fixture.Fixtures()
        restoration.cache, restoration.inputs, restoration.output = {}, inputs, out
        shared = restoration.shared()
        binding_path = HERE / "binding.py"
        inputs.bind(binding_path)
        binding = load(binding_path, "sum32_diagnostic_binding")
        before = binding.admit(args.build_directory, args.expected_build_sha256, helper["ReadAdapter"](inputs))
        dump(out / "complete-build-before.json", before)
        profile = out / "profile"
        profile.mkdir()
        for name, pin in (("heptatorch", binding.IMAGE), ("runtime.hepta", binding.SOURCE)):
            original = args.build_directory / name
            raw = inputs.bind(original, pin)
            path = profile / name
            path.write_bytes(raw)
            path.chmod(0o500 if name == "heptatorch" else 0o400)
            need(inputs.bind(path, pin) == raw and path.stat().st_ino != original.stat().st_ino,
                 "independent complete native execution copy")
        supervisor_path = ROOT / "tests/current_runtime_process.py"
        inputs.bind(supervisor_path, helper["SUPERVISOR"])
        supervisor = load(supervisor_path, "sum32_diagnostic_supervisor", helper["SUPERVISOR"])
        child, process_dir = out / "case-work", out / "process"
        process_dir.mkdir()
        argv = [sys.executable, "-I", "-S", "-B", str(HERE / "worker.py"),
                "--case-index", str(args.case_index), "--build-directory", str(args.build_directory.resolve()),
                "--expected-build-sha256", args.expected_build_sha256, "--profile", str(profile),
                "--original-source", str(shared / "original32-source"),
                "--parent-source", str(shared / "parent-native32-source"),
                "--reference-source", str(shared / "reference32-source"),
                "--reference", str(shared / "reference32/actual.json"), "--output", str(child)]
        receipt = supervisor.execute(argv, process_dir, 3600, cwd=ROOT, mirror_stderr=False)
        dump(process_dir / "process.json", receipt)
        result.update(process=receipt, waited_children_peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
        need(receipt["started"] and receipt["exit_code"] == 0 and receipt["stdout_EOF"]
             and receipt["stderr_EOF"] and not receipt["forced_cleanup"]
             and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == [],
             "original supervised child completed normally")
        child_report = json.loads((child / "child-report.json").read_bytes())
        need(child_report["status"] == "PASS_ONE_COMPLETE_ORIGINAL_SUM32_CASE"
             and child_report["all_inputs_unchanged"] and child_report["index"] == args.case_index,
             "complete original child qualification")
        after = binding.admit(args.build_directory, args.expected_build_sha256, helper["ReadAdapter"](inputs))
        need(before == after, "complete build unchanged through diagnostic")
        dump(out / "complete-build-after.json", after)
        result.update(status="PASS_ONE_ORIGINAL_SUM32_DIAGNOSTIC", child_report=child_report)
        code = 0
    except BaseException as exc:
        result["error"] = dict(type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
    finally:
        errors = inputs.recheck()
        result.update(all_inputs_unchanged=not errors, input_recheck_errors=errors,
                      checked_inputs=inputs.rows, elapsed_seconds=time.monotonic() - started)
        if errors:
            result["status"], code = "FAIL", 1
        dump(out / "report.json", result)
    print(json.dumps({name: result.get(name) for name in
                     ("status", "case_index", "waited_children_peak_rss_kib", "all_inputs_unchanged", "error")}), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
