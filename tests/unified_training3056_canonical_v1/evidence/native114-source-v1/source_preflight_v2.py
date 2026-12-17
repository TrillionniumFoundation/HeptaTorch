#!/usr/bin/env python3
"""Source-only checks for the complete114 coordinator; never execute HIA/Torch."""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import resource
import subprocess
import sys
import time
import traceback
ROOT = Path("/tmp/HeptaTorch-unified3056-native114-source-v1/HeptaTorch")
OUT = ROOT.parent / "preflight-v2"
HERE = ROOT / "tests/unified_training3056_canonical_v1"
def pin(raw): return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def save(path, value):
    with path.open("x") as stream: json.dump(value, stream, indent=2, sort_keys=True); stream.write("\n")
def main():
    OUT.mkdir()
    started = time.monotonic()
    result = dict(schema="heptatorch.unified3056.native114.source-preflight.v1", status="RUNNING",
                  native_executed=False, Torch_executed=False, numerical_qualification=False)
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_AS, (384 << 20, 384 << 20))
        resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
        all_paths = sorted(path for path in ROOT.rglob("*") if path.is_file())
        before = {str(path): pin(path.read_bytes()) for path in all_paths}
        for path in all_paths:
            if path.suffix == ".py":
                compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0)
        spec = importlib.util.spec_from_file_location("canonical114_complete_new_source", HERE / "run_native.py")
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        book = m.Inputs()
        lock, original, supervisor, inverse = m.source_inputs(ROOT, ROOT, book)
        assert len(original["original_inputs"]) == 22 and len(original["derived_files"]) == 5
        assert len(book.files) == 37 and inverse["complete_original_file_inverse"]
        native_plan = m.plan(ROOT, Path("/tmp/HeptaTorch-unified3056-native-v1/build/native"),
                             Path("/tmp/source-only-nonexistent-fresh-reference-v2"), OUT / "never-executed")
        assert [row["original_cases"] for row in native_plan] == [44, 20, 44, 6]
        assert len(native_plan) == 4 and sum(row["original_cases"] for row in native_plan) == 114
        assert all("--limit" not in row["argv"] and "--only-errors" not in row["argv"] and row["timeout_seconds"] == 600 for row in native_plan)
        assert m.profile()["startup_disk_bytes"] == 6 << 30 and m.profile()["startup_memory_bytes"] == 3 << 30
        assert m.profile()["disk_reserve_bytes"] == m.profile()["memory_reserve_bytes"] == 2 << 30
        assert m.profile()["group_output_cap_bytes"] == 512 << 20 and m.profile()["stop_before_group_bytes"] == 480 << 20
        actual = []
        for label, argv in (
            ("new-coordinator-help", [sys.executable, "-I", "-S", "-B", str(HERE / "run_native.py"), "--help"]),
            ("whole-original-source-check", [sys.executable, "-I", "-S", "-B", str(HERE / "check.py"),
                                            "--repository", str(ROOT), "--output", str(OUT / "original-source-check")])):
            start = time.monotonic()
            process = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
            (OUT / (label + ".stdout")).write_bytes(process.stdout)
            (OUT / (label + ".stderr")).write_bytes(process.stderr)
            row = dict(argv=argv, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True,
                       stdout=pin(process.stdout), stderr=pin(process.stderr), elapsed_seconds=time.monotonic()-start)
            actual.append(row)
            assert process.returncode == 0 and process.stderr == b""
        original_check = json.loads((OUT / "original-source-check/report.json").read_bytes())
        assert original_check["status"] == "PASS_COMPLETE_ORIGINAL_TEST_INVERSES_AND_FOUR_ACTUAL_HELP"
        assert len(original_check["whole_file_inverses"]) == len(original_check["actual_help"]) == 4
        cases = json.loads((ROOT / "tests/f64_unary_input_matmul_v1/cases.json").read_bytes())["cases"]
        mismatch_names = [row["name"] for row in cases if row["guard"] and row["guard"]["status"]]
        assert len(mismatch_names) == 8
        controls = []
        def reject(label, function):
            try: function()
            except (ValueError, SystemExit) as error:
                controls.append(dict(name=label, status="PASS_EXPECTED_REJECTION", exception=type(error).__name__, message=str(error)))
            else: raise AssertionError("accepted " + label)
        baseline = dict(started=True, exit_code=0, stdout_EOF=True, stderr_EOF=True,
                        termination_method="exact-PID-starttime-and-pidfd-signals")
        m.process_ok(baseline, "synthetic predicate fixture")
        for key in ("timed_out", "forced_cleanup", "resource_violation", "execution_error",
                    "cleanup_errors", "running_descendants_after_cleanup"):
            row = dict(baseline, **{key: True})
            reject("original-process-" + key, lambda row=row: m.process_ok(row, "synthetic refusal fixture"))
        for key in ("stdout_EOF", "stderr_EOF"):
            row = dict(baseline, **{key: False})
            reject("original-process-" + key, lambda row=row: m.process_ok(row, "synthetic refusal fixture"))
        reject("original-process-nonzero", lambda: m.process_ok(dict(baseline, exit_code=1), "synthetic refusal fixture"))
        correct_lock = dict(exclusive=True, created=False, mandatory_original_D_path=m.D_LOCK,
                            locks=[dict(path=m.D_LOCK, device=1, inode=2, exclusive=True, created=False, shared_inode_already_locked=False)],
                            unique_locked_inodes=1, absent_legacy_paths=[m.S_LOCK])
        assert m.shared_lock_receipt(correct_lock) == correct_lock
        double_lock = copy.deepcopy(correct_lock)
        double_lock["locks"].append(dict(path=m.S_LOCK, device=1, inode=2, exclusive=True, created=False, shared_inode_already_locked=True))
        double_lock["absent_legacy_paths"] = []
        double_lock["locks"].sort(key=lambda row: (row["device"], row["inode"], row["path"]))
        seen = set()
        for row in double_lock["locks"]:
            row["shared_inode_already_locked"] = (row["device"], row["inode"]) in seen
            seen.add((row["device"], row["inode"]))
        assert m.shared_lock_receipt(double_lock) == double_lock
        reject("missing-mandatory-D", lambda: m.shared_lock_receipt(dict(correct_lock, locks=[])))
        reject("invented-new-Oracle-lock", lambda: m.shared_lock_receipt(dict(correct_lock, created=True)))
        reject("unrecorded-optional-S", lambda: m.shared_lock_receipt(dict(correct_lock, absent_legacy_paths=[])))
        changed = copy.deepcopy(double_lock); changed["locks"][-1]["shared_inode_already_locked"] = False
        reject("wrong-physical-lock-deduplication", lambda: m.shared_lock_receipt(changed))
        base_args = ["--repository", str(ROOT), "--resource-repository", str(ROOT), "--build", "/tmp/not-executed",
                     "--cold-report", "/tmp/not-executed/report.json", "--reference-root", "/tmp/not-executed-ref",
                     "--reference-report-bytes", "1", "--reference-report-sha256", "0"*64, "--output", "/tmp/not-executed-output"]
        with contextlib.redirect_stderr(io.StringIO()):
            reject("no-prefix-option", lambda: m.parser().parse_args(base_args + ["--limit", "1"]))
            reject("no-errors-only-option", lambda: m.parser().parse_args(base_args + ["--only-errors"]))
        reject("different-cold-root-cannot-borrow-H-identity",
               lambda: m.cold_admission(Path("/tmp/not-the-original-H-report.json"), Path("/tmp/not-the-original-H-build"), lock, m.Inputs(), supervisor))
        after = {str(path): pin(path.read_bytes()) for path in all_paths}
        assert before == after and book.verify() == book.files
        assert "torch" not in sys.modules and "numpy" not in sys.modules
        result.update(status="PASS_COMPLETE_SOURCE_INVERSES_HELP_PLAN_AND_ADMISSION_REFUSALS",
                      complete_fixed_source_inputs=book.files, all_source_files_before=before, all_source_files_after=after,
                      all_sources_unchanged=True, actual_source_processes=actual,
                      complete_original_runner_check=pin((OUT / "original-source-check/report.json").read_bytes()),
                      whole_original_supervisor_inverse=inverse, complete_unexecuted_native_plan=native_plan,
                      new_outer_profile=m.profile(), atomic_original_eight_error_state_mismatch_names=mismatch_names,
                      synthetic_admission_predicate_controls=controls,
                      actual_H_cold_and_fresh_reference_admission_executed=False,
                      whole114_native_executed=False)
        return 0
    except BaseException:
        result.update(status="FAIL_SOURCE_PREFLIGHT_RETAINED", traceback=traceback.format_exc())
        raise
    finally:
        result["elapsed_seconds"] = time.monotonic()-started
        save(OUT / "report.json", result)
        print(json.dumps({key: result.get(key) for key in ("status", "elapsed_seconds", "all_sources_unchanged", "whole114_native_executed")}))
if __name__ == "__main__": raise SystemExit(main())
