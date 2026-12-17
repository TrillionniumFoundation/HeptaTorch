#!/usr/bin/env python3
"""Verify complete producer closure and real interfaces without native or Torch execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        parser.error("use Python -I -S -B")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    records = []
    try:
        spec = importlib.util.spec_from_file_location("coexistence_source_only_preflight", HERE / "run.py")
        ci = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ci)
        lock, core_lock, before, core = ci.fixed_inputs()
        execution = ROOT.parent / "coexistence-plan-only-not-executed"
        phase = execution / "clone-coexistence"
        plan = ci.plan(execution, phase)
        ci.save(output / "complete-plan.json", plan)
        ci.need(plan["new_cold_builds"] == 0 and plan["original_f32_cases"] == [8, 300]
                and plan["original_typed_cases"] == 4 and plan["original_f64_clone_cases"] == 2
                and plan["actual_f64_clone_Torch_calls_planned"] == 8 and len(plan["stages"]) == 14,
                "all original populations share the existing actual joint ELF")
        ci.need(plan["stages"][8]["argv"][-4:] ==
                ["--expected-frames", "56", "--expected-witnesses", "64"],
                "entire typed normal4 population is fixed before execution")
        for label, sessions in (("f32-probe8", "16"), ("f32-full300", "600")):
            stage = next(row for row in plan["stages"] if row["name"] == label)
            ci.need(stage["argv"][stage["argv"].index("--expected-sessions") + 1] == sessions
                    and stage["frame_counts_bound_only_after_complete_original_qualification"] is True,
                    "every full original F32 session and post-qualification frame census")
        paths = [HERE / "run.py", ci.DIFFERENTIAL, ci.ORIGINAL,
                 ci.TYPED_PACKAGE / "restore.py",
                 ROOT / "tools/current_runtime/typed_clone2732_normal4_ci_v1/run.py",
                 ci.F64CLONE_ORIGINAL / "collect_reference.py", ci.F64CLONE_GATE / "run.py"]
        paths.extend(ROOT / "tests/rankn_clone_leaf_overlap_v1" / name for name in
                     ("probe_reference.py", "reference.py", "probe_successor.py",
                      "probe_replay.py", "run.py", "replay.py"))
        for index, path in enumerate(paths):
            proc = subprocess.run([sys.executable, "-I", "-S", "-B", str(path), "--help"],
                                  stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
            stdout, stderr = output / ("help-%02d.stdout" % index), output / ("help-%02d.stderr" % index)
            stdout.write_bytes(proc.stdout)
            stderr.write_bytes(proc.stderr)
            record = dict(path=str(path.relative_to(ROOT)), exit_code=proc.returncode,
                          stdout=ci.identity(stdout), stderr=ci.identity(stderr),
                          stdout_EOF=True, stderr_EOF=True)
            records.append(record)
            ci.need(proc.returncode == 0 and proc.stdout and not proc.stderr,
                    "actual entire CLI parses and exits successfully")
        rejections = []
        for name in ("typed-normal4", "f32-probe8", "f32-full300"):
            for value in ({}, {"status": "PASS_ALL_ORIGINAL_FRAMES_AND_OWNERS_ON_PARENT_AND_COMBINED_ELFS"}):
                try:
                    ci.qualify_comparison(value, name, {"bytes": 1, "sha256": "not-a-real-image"})
                except (ValueError, KeyError) as exc:
                    rejections.append(dict(population=name, status="REJECTED_INCOMPLETE_NATIVE_REPORT",
                                           error_type=type(exc).__name__))
                else:
                    raise ValueError("incomplete report was incorrectly admitted")
        for native, replay in (({}, {}), ({"status": "PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS"}, {})):
            try:
                ci.qualify_f64_clone(native, replay, {"bytes": 1, "sha256": "not-a-real-image"})
            except (ValueError, KeyError) as exc:
                rejections.append(dict(population="f64-clone2", status="REJECTED_INCOMPLETE_NATIVE_REPORT",
                                       error_type=type(exc).__name__))
            else:
                raise ValueError("incomplete F64 clone report was incorrectly admitted")
        after_lock, after_core_lock, after, unused = ci.fixed_inputs()
        ci.need((after_lock, after_core_lock, after) == (lock, core_lock, before),
                "every complete frozen and new producer unchanged")
        report = dict(schema="heptatorch.common2764.clone-coexistence.source-preflight.v1",
            status="PASS_WHOLE_INPUT_CLOSURE_THIRTEEN_ACTUAL_HELPS_AND_COMPLETE_FOURTEEN_STAGE_PLAN",
            source_inputs=before, source_count=len(before), plan=plan,
            actual_help_processes=records, incomplete_report_controls=rejections,
            complete_original_differential_unchanged=True,
            complete_original_F32_8_and_300_readers_unchanged=True,
            all_inputs_unchanged=True, native_executed=False, Torch_executed=False,
            complete_original_F64_clone2_reader_unchanged=True,
            numerical_qualification=False, full_pytorch_rewrite_complete=False)
        ci.save(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], inputs=len(before), helps=len(records), stages=14)))
    except BaseException:
        (output / "failure.json").write_text(json.dumps(dict(status="FAIL_SOURCE_PREFLIGHT_RETAINED",
            traceback=traceback.format_exc(), completed_help_processes=records,
            native_executed=False, Torch_executed=False), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
