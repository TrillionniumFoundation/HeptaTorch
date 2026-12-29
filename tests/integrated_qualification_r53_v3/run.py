#!/usr/bin/env python3
"""Execute five unchanged finite populations on one complete source and cold image."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FROZEN_SHA256 = "2e3a7ed7d2608a87f05cfce31d598863cec21fa4732b514ec88dbe81f3b03c7b"


def child(command, output, name, timeout, C):
    record = {"argv": command, "environment": {}, "started": False, "timed_out": False,
              "wall_limit_seconds": timeout, "status": "FAIL", "started_ns": time.time_ns()}
    process, stdout, stderr = None, b"", b""
    try:
        process = subprocess.Popen(command, env={}, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        record.update(started=True, pid=process.pid)
        try:
            stdout, stderr = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            record["timed_out"] = True
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=10)
        record.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        if process.returncode == 0 and not record["timed_out"] and stderr == b"":
            record["status"] = "PASS"
    except BaseException:
        record["error"] = traceback.format_exc()
        if process is not None and process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=10)
            record.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
    record.update(stdout=C.pin(stdout), stderr=C.pin(stderr), finished_ns=time.time_ns())
    (output / (name + ".stdout")).write_bytes(stdout)
    (output / (name + ".stderr")).write_bytes(stderr)
    C.write(output / (name + ".process.json"), record)
    return record


def read_result(directory, kind, expected, native, C):
    filename = "report.json" if kind == "shared4" else "REPORT.json"
    raw = (directory / filename).read_bytes()
    report = json.loads(raw)
    success_status = "PASS_FINITE_INTEGRATED_QUALIFICATION" if kind == "compat680" else "PASS"
    C.need(report["status"] in (success_status, "FAIL"), "original terminal status is recognized")
    C.need(report["native"] == native, "result belongs to the selected native image")
    if kind == "compat680":
        C.need(report["total_planned"] == expected and not report["preflight_only"]
               and report["native_execution_started"] and report["suite_count_planned"] == 12,
               "complete original 680 execution")
        total, passed, stable = report["actual_cases_reported"], report["passed"], report["all_bound_inputs_unchanged"]
        C.need((report["status"] == success_status) == report["full_fixed_population_qualified"], "original complete 680 status")
    elif kind in ("typed38", "parameter33"):
        size = 38 if kind == "typed38" else 33
        C.need(report["suite"] == kind and len(report["roles"]) == 2
               and {r["role"] for r in report["roles"]} == {"client14", "canonical-client14"}, "both original client populations")
        C.need(all(r.get("total") == size and r.get("complete_wire_readback") for r in report["roles"]), "all original cases and raw records")
        total, passed = sum(r["total"] for r in report["roles"]), sum(r["passed"] for r in report["roles"])
        stable = report["all_inputs_unchanged"]
    else:
        total, passed = report["total"], report["passed"]
        stable = report["inputs_unchanged"] if kind == "gradient_clear6" else report["all_inputs_unchanged"]
        C.need(len(report["cases"]) == total and passed == sum(r["status"] == "PASS" for r in report["cases"]), "complete original supplemental case census")
    C.need(total == expected and 0 <= passed <= total and stable, "exact population and unchanged inputs")
    C.need((report["status"] == success_status) == (passed == total), "original failures remain failures")
    return {"status": "PASS" if report["status"] == success_status else "FAIL",
            "original_status": report["status"], "passed": passed, "total": total,
            "report": C.pin(raw), "all_inputs_unchanged": stable}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("candidate", "composition-index", "binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-index-sha256", required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):
        raise ValueError("use unoptimized Python -I -S -B")
    compat = REPO / "tests/integrated_compat_r53_v1"
    import hashlib
    frozen_path = HERE / "FROZEN_INPUTS.json"
    frozen_raw = frozen_path.read_bytes()
    if hashlib.sha256(frozen_raw).hexdigest() != FROZEN_SHA256:
        raise ValueError("frozen complete population changed")
    frozen = json.loads(frozen_raw)
    for name, expected in frozen["files"].items():
        raw = (REPO / name).read_bytes()
        if {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()} != expected:
            raise ValueError("original pinned controller changed: " + name)
    sys.path.insert(0, str(compat))
    import common as C
    import verify as V
    original, _ = C.frozen_inputs()
    candidate, index, binary, build, output = [p.resolve() for p in
        (args.candidate, args.composition_index, args.binary, args.build_report, args.output)]
    C.need(not output.exists() and not output.is_relative_to(candidate), "fresh separate qualification output")
    custody = V.build(candidate, index, args.source_index_sha256, binary, args.expected_sha256, build, original)
    bound = {**custody["bound_inputs"], **custody["build_artifacts"]}
    bound.update({str(REPO / name): identity for name, identity in frozen["files"].items()})
    bound.update({str(frozen_path): C.pin(frozen_raw), str(Path(__file__)): C.file_pin(Path(__file__))})
    output.mkdir(parents=True)
    C.write(output / "CUSTODY.json", {**custody, "all_bound_inputs": bound})
    for path in (Path(__file__), frozen_path):
        (output / ("CONTROLLER-" + path.name)).write_bytes(path.read_bytes())
    (output / "SOURCE_INDEX.original.json").write_bytes(index.read_bytes())
    (output / "BUILD.original.json").write_bytes(build.read_bytes())
    report = {"schema": "heptatorch.integrated-qualification.native842.r53.v3", "status": "RUNNING",
              "native": custody["native"], "source_index": custody["source_index"], "build_report": custody["build_report"],
              "limits": custody["limits"], "total_planned": 842, "passed": 0, "groups": [], "started_ns": time.time_ns(),
              "native_execution_started": False, "all_five_populations_qualified": False,
              "full_SOURCE_admission": False, "full3043_qualified": False, "full_pytorch_rewrite_complete": False}
    C.write(output / "REPORT.json", report)
    if args.preflight_only:
        report.update(status="PASS_PREFLIGHT_ONLY", all_bound_inputs_unchanged=not C.unchanged(bound), finished_ns=time.time_ns())
        C.write(output / "REPORT.json", report)
        print(json.dumps(report, sort_keys=True))
        return 0 if report["all_bound_inputs_unchanged"] else 1
    python = [sys.executable, "-I", "-S", "-B"]
    original_command = python + [str(compat / "run.py"), "--candidate", str(candidate),
        "--composition-index", str(index), "--source-index-sha256", args.source_index_sha256,
        "--binary", str(binary), "--expected-sha256", args.expected_sha256,
        "--build-report", str(build), "--output", str(output / "compat680")]
    # Existing 680 children retain their original 600-second limits. This outer
    # cleanup deadline is their sum plus one preparation allowance.
    commands = [("compat680", "compat680", 680, original_command, 13 * 600)]
    typed = REPO / "tests/integrated_typed_owner_r53_v1/run.py"
    for name, total in (("typed38", 76), ("parameter33", 66)):
        command = python + [str(typed), "--candidate", str(candidate), "--source-index", str(index),
            "--source-index-sha256", args.source_index_sha256, "--binary", str(binary),
            "--expected-sha256", args.expected_sha256, "--suite", name,
            "--label", "integrated842-" + name, "--output", str(output / name)]
        commands.append((name, name, total, command, 3 * 600))
    for role in frozen["roles"]:
        name = role + "-gradient_clear6"
        command = python + [str(REPO / "tests/integrated_gradient_clear_r53_v1/run.py"),
            "--client", str(candidate / role), "--native", str(binary),
            "--expected-native-sha256", args.expected_sha256, "--output", str(output / name)]
        commands.append((name, "gradient_clear6", 6, command, 600))
        name = role + "-shared4"
        command = python + [str(REPO / "tests/gradient_state_r53_v1/shared.py"),
            "--client", str(candidate / role), "--binary", str(binary),
            "--expected-sha256", args.expected_sha256, "--output", str(output / name),
            "--label", "integrated842-" + role]
        commands.append((name, "shared4", 4, command, 600))
    C.need(sum(row[2] for row in commands) == frozen["total_cases"] == 842
           and len(commands) == 7, "all unchanged populations scheduled")
    C.write(output / "PLAN.json", [{"name": name, "population": kind, "cases": count,
            "argv": command, "outer_timeout_seconds": timeout} for name, kind, count, command, timeout in commands])
    for name, kind, total, command, timeout in commands:
        row = {"name": name, "population": kind, "total_planned": total, "status": "FAIL"}
        try:
            C.need(not C.unchanged(bound), "all fixed inputs unchanged before each population")
            report["native_execution_started"] = True
            process = child(command, output, name, timeout, C)
            row["process"] = process
            row.update(read_result(output / name, kind, total, custody["native"], C))
            if process["status"] != "PASS":
                row["status"] = "FAIL"
        except BaseException:
            row.update(status="FAIL", error=traceback.format_exc())
        report["groups"].append(row)
        report["passed"] = sum(item.get("passed", 0) for item in report["groups"])
        C.write(output / "REPORT.json", report)
        print(json.dumps({key: row.get(key) for key in ("name", "status", "passed", "total", "error")}), flush=True)
    # Re-read every actual transport, including page replays. Failed and aborted
    # transports stay in the result with their terminal record and diagnostic.
    page, traces = C.page_module(original), []
    for terminal_path in sorted(output.rglob("transport.json")):
        row = {"path": terminal_path.relative_to(output).as_posix(), "status": "FAIL",
               "terminal": C.file_pin(terminal_path)}
        try:
            row["record"] = C.trace_record(page, terminal_path.parent, custody["native"])
            row["status"] = "PASS"
        except BaseException:
            row["error"] = traceback.format_exc()
            row["actual_terminal"] = C.read(terminal_path)
        traces.append(row)
    C.write(output / "ALL_NATIVE_TRANSPORTS.json", traces)
    changed = C.unchanged(bound)
    success = (not changed and len(report["groups"]) == 7
               and all(row["status"] == "PASS" for row in report["groups"])
               and report["passed"] == 842 and len(traces) == frozen["expected_native_transports_if_all_pass"] == 866
               and all(row["status"] == "PASS" for row in traces))
    report.update(status="PASS" if success else "FAIL", all_five_populations_qualified=success,
                  all_bound_inputs_unchanged=not changed, changed_inputs=changed,
                  actual_cases_reported=sum(row.get("total", 0) for row in report["groups"]),
                  actual_native_processes=len(traces), complete_native_transport_readback=all(row["status"] == "PASS" for row in traces),
                  verified_native_frame_pairs=sum(row.get("record", {}).get("completed_frames", 0) for row in traces),
                  actual_completed_frames_reported=sum(row.get("record", row.get("actual_terminal", {})).get("completed_frames", 0) for row in traces),
                  transport_failures=sum(row["status"] != "PASS" for row in traces),
                  finished_ns=time.time_ns(), runner=C.file_pin(Path(__file__)), frozen_inputs=C.pin(frozen_raw))
    C.write(output / "REPORT.json", report)
    print(json.dumps({key: report[key] for key in ("status", "passed", "total_planned", "actual_native_processes", "verified_native_frame_pairs", "transport_failures")}), flush=True)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
