"""Custody and process helpers for the finite R53 integration qualification."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]
FROZEN_SHA256 = "035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e"
PAGE_RUNNER = "tests/page_cursor_native_r53_v1/run.py"
SCOPE = {
    "finite_declared_cases_only": True,
    "full_SOURCE_admission": False,
    "full_3043_qualification": False,
    "full_optimizer_contract_qualified": False,
    "whole_pytorch_rewrite_complete": False,
    "raw_page_addresses_observed": False,
    "complete_owner_tables_observed": False,
}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def file_pin(path):
    digest, size = hashlib.sha256(), 0
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    return {"bytes": size, "sha256": digest.hexdigest()}


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def write(path, value):
    Path(path).write_bytes(json_bytes(value))


def read(path):
    return json.loads(Path(path).read_bytes())


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def frozen_inputs():
    need(not sys.flags.optimize, "enabled assertions required")
    raw = (HERE / "FROZEN_INPUTS.json").read_bytes()
    need(pin(raw)["sha256"] == FROZEN_SHA256, "frozen qualification manifest changed")
    frozen = json.loads(raw)
    need(frozen["schema"] == "heptatorch.integrated-compat.frozen-inputs.r53.v1",
         "frozen qualification schema")
    plans_raw = (HERE / "FIXED_PLANS.json").read_bytes()
    need(pin(plans_raw) == frozen["plans"], "frozen full case plans changed")
    plans = json.loads(plans_raw)["suites"]
    for name, expected in frozen["files"].items():
        need(file_pin(REPOSITORY / name) == expected, "frozen runner changed: " + name)
    need(frozen["roles"] == ["client14", "canonical-client14"], "both client roles required")
    need(sum(suite["cases"] for suite in frozen["suites"]) == 340
         and frozen["total_cases"] == 680, "fixed complete population")
    for suite in frozen["suites"]:
        need(pin(json_bytes(plans[suite["name"]])) == suite["plan"], "fixed suite plan pin")
        size = len(plans[suite["name"]]["cases"] if suite["name"] == "page12"
                   else plans[suite["name"]])
        need(size == suite["cases"], "fixed suite population")
    return frozen, plans


def page_module(frozen):
    path = REPOSITORY / PAGE_RUNNER
    need(file_pin(path) == frozen["files"][PAGE_RUNNER], "unchanged page-cursor implementation")
    return load_module(path, "integrated_frozen_page_cursor")


def safe_relative(name):
    path = PurePosixPath(name)
    need(not path.is_absolute() and ".." not in path.parts and str(path) == name,
         "canonical relative input path required")
    return path


def source_tree(candidate, expected):
    need(len(expected) == 110, "complete source82 and both client14 trees required")
    for role, count in (("source82", 82), ("client14", 14), ("canonical-client14", 14)):
        need(sum(name.startswith(role + "/") for name in expected) == count,
             "complete " + role + " manifest")
    actual = {}
    for path in sorted(candidate.rglob("*")):
        need(not path.is_symlink(), "source tree may not contain symbolic links")
        if path.is_file():
            actual[path.relative_to(candidate).as_posix()] = file_pin(path)
    need(actual == expected, "all 110 source/client files and exact file set must match")
    for name in expected:
        safe_relative(name)
    return actual


def unchanged(expected):
    failures = []
    for path, original in expected.items():
        try:
            if file_pin(path) != original:
                failures.append({"path": str(path), "reason": "bytes changed"})
        except Exception as error:
            failures.append({"path": str(path), "reason": type(error).__name__ + ": " + str(error)})
    return failures


def trace_record(page, directory, native):
    streams = page.frames(directory, native)
    terminal = read(directory / "transport.json")
    return {
        "directory": str(directory), "transport": file_pin(directory / "transport.json"),
        "pid": terminal["pid"], "clean_eof": terminal["clean_eof"],
        "process_stopped": terminal["process_stopped"], "exit_code": terminal["exit_code"],
        "error": terminal["error"], "cleanup_errors": terminal["cleanup_errors"],
        "automatic_request_retry": terminal["automatic_request_retry"],
        "attempted_frames": terminal["attempted_frames"], "completed_frames": streams["frame_count"],
        "requests": streams["request"]["pin"], "responses": streams["response"]["pin"],
        "frames_jsonl": file_pin(directory / "frames.jsonl"),
        "stderr": terminal["stderr"], "stdout_after_responses": terminal["stdout_after_responses"],
        "binary_before": terminal["binary_before"], "binary_after": terminal["binary_after"],
        "all_frame_envelopes_and_statuses_checked": True,
    }


def child(command, output, label, timeout):
    """Observe both pipe EOFs; terminate the entire isolated process group on timeout."""
    started = time.monotonic()
    record = {"command": command, "started": False, "stdout_EOF": False,
              "stderr_EOF": False, "exit_code": None, "timeout_seconds": timeout,
              "timed_out": False, "status": "FAIL"}
    stdout, stderr = b"", b""
    process = None
    try:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True)
        record.update(started=True, pid=process.pid)
        try:
            stdout, stderr = process.communicate(timeout=timeout)
            record.update(stdout_EOF=True, stderr_EOF=True)
        except subprocess.TimeoutExpired:
            record["timed_out"] = True
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=10)
            record.update(stdout_EOF=True, stderr_EOF=True)
        record["exit_code"] = process.returncode
        if (process.returncode == 0 and record["stdout_EOF"] and record["stderr_EOF"]
                and not record["timed_out"] and stderr == b""):
            record["status"] = "PASS"
    except BaseException as error:
        record["controller_error"] = {"type": type(error).__name__, "message": str(error)}
        if process is not None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            try:
                stdout, stderr = process.communicate(timeout=10)
                record.update(stdout_EOF=True, stderr_EOF=True, exit_code=process.returncode)
            except Exception as cleanup_error:
                record["cleanup_error"] = repr(cleanup_error)
        if isinstance(error, (KeyboardInterrupt, SystemExit)):
            record["interrupted"] = True
    record.update(elapsed_seconds=time.monotonic() - started,
                  stdout=pin(stdout), stderr=pin(stderr))
    (output / (label + ".stdout")).write_bytes(stdout)
    (output / (label + ".stderr")).write_bytes(stderr)
    write(output / (label + ".process.json"), record)
    return record
