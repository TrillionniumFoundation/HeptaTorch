#!/usr/bin/env python3
"""Supervise the source-only retain800 preflight with the original1200-second controller."""
import argparse, importlib.util, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--basis", type=Path, required=True)
    parser.add_argument("--canonical-source", type=Path, required=True)
    parser.add_argument("--expected-source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("retain800_outer_adapter", HERE / "project.py")
    A = importlib.util.module_from_spec(spec); sys.modules[spec.name] = A; spec.loader.exec_module(A)
    A.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "checked isolated supervisor")
    lock = A.check_package(args.expected_source_lock_sha256)
    process_path = HERE / "basis-process.py"
    A.check_pin(A.read(process_path), dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),
                "original complete process supervisor")
    P = A.load_module("retain800_original_process_supervisor", process_path)
    out = args.output.absolute(); out.mkdir(parents=True, exist_ok=False)
    control = out / "control"; control.mkdir()
    argv = [sys.executable, "-I", "-S", "-B", str(HERE / "preflight.py"),
            "--source", str(args.source.absolute()), "--basis", str(args.basis.absolute()),
            "--canonical-source", str(args.canonical_source.absolute()),
            "--expected-source-lock-sha256", args.expected_source_lock_sha256,
            "--output", str(out / "preflight")]
    A.save(control / "request-intent.json", dict(argv=argv, cwd=str(out), timeout_seconds=1200, source_lock=lock))
    terminal = P.execute(argv, control, 1200, cwd=out)
    A.save(control / "terminal.json", terminal)
    clean = terminal["exit_code"] == 0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0
    clean = clean and not any(terminal.get(key) for key in (
        "timed_out", "execution_error", "forced_cleanup", "cleanup_errors",
        "terminated_process_groups", "running_descendants_after_cleanup"))
    result_path = out / "preflight/report.json"
    result = json.loads(A.read(result_path)) if result_path.exists() else None
    passed = clean and result is not None and result["status"] == "PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY"
    report = dict(schema="heptatorch.original800.supervised-retain-projection.v1",
                  status="PASS_SUPERVISED_SOURCE_PREFLIGHT_ONLY" if passed else "FAIL_SUPERVISED_SOURCE_PREFLIGHT",
                  terminal=terminal, source_lock=lock, original_phase_seconds=1200,
                  inner_report=A.pin(A.read(result_path)) if result is not None else None,
                  compiler_executed=False, linker_executed=False, native_executed=False, Torch_executed=False,
                  original35_qualified=False, whole_pytorch_rewrite_complete=False)
    A.save(out / "report.json", report)
    A.need(A.check_package(args.expected_source_lock_sha256) == lock, "complete source package unchanged after original supervision")
    print(json.dumps(report, sort_keys=True))
    return 0 if passed else 1

if __name__ == "__main__":
    raise SystemExit(main())
