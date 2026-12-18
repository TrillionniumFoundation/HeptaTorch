"""Custody and bounded Python-only stages for the explicit e891 source successor."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
PROFILE = "SOURCE_DERIVED3478_INT64_ARGUMENT_SOURCE_ONLY"
COLD_PROFILE = "SOURCE_DERIVED_FRESH_COLD_3478_INT64_ARGUMENT"
PARENT = {"bytes": 11522765, "sha256": "a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}
SOURCE = {"bytes": 11523263, "sha256": "e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}
OVERLAP = {"bytes": 9805106, "sha256": "6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24"}
PARENT_LOCK = "939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f"
PARENT_CUSTODY = {"bytes": 6107, "sha256": "901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"}
PRODUCER_PACKAGE = {"bytes": 2989, "sha256": "d585d5b98364b5b1be62c82ea1147a555c7ca5cf90f3cb488e5a311dc1eeaf64"}
PRODUCER = {"bytes": 16603, "sha256": "0921e4cae3b8dc72de9245fa1ddc2ed793b828d494f33a316f48f7d0970a1caf"}
PRODUCER_STATUS = "PASS_TYPED_OVERLAP3478_INT64_ARGUMENT_SOURCE_AND_ORIGINAL_STATIC_GATES"
STATUS = "PASS_COMPLETE_PORTABLE3478_INT64_SUCCESSOR_SOURCE_ONLY"
CODE_FILES = {"common.py", "source.py", "support.py", "producer-inputs.json"}
OUTPUT_NAMES = {"source-gates.json", "function-provenance.json", "aggregate.hepta", "aggregate.hepta.gz.b64", "source-admission.json"}
FALSE_FLAGS = ("compiler_executed", "native_application_executed", "Torch_executed", "historical_parent_binding_executed", "historical_qualification_transferred", "runtime_qualified", "full_argument_domain_qualification", "full_pytorch_rewrite_complete")


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def parent_custody(directory):
    directory = Path(directory)
    path = directory / "custody.py"
    need(directory.is_absolute() and directory.resolve(strict=True) == directory, "canonical parent consumer")
    raw = path.read_bytes()
    need(pin(raw) == PARENT_CUSTODY and not path.is_symlink(), "whole unchanged parent custody before import")
    spec = importlib.util.spec_from_file_location("e891_original_parent_custody", path)
    K = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), K.__dict__)
    K.read(path, PARENT_CUSTODY, 0o644)
    _, inputs = K.bootstrap(directory, PARENT_LOCK)
    return K, inputs


def bootstrap(parent_consumer, expected_lock):
    K, parent_inputs = parent_custody(parent_consumer)
    raw, row = K.read(HERE / "inputs.json", mode=0o644)
    need(type(expected_lock) is str and len(expected_lock) == 64 and pin(raw)["sha256"] == expected_lock, "caller-fixed complete successor consumer lock")
    lock = K.parse_json(raw)
    need(lock["schema"] == "heptatorch.portable3478-int64.source-inputs.v1" and lock["profile"] == PROFILE and K.same(lock["source"], SOURCE) and K.same(lock["parent"], PARENT), "explicit separate successor source profile")
    need(set(lock["files"]) == CODE_FILES and lock["parent_consumer_lock_sha256"] == PARENT_LOCK, "complete new and unchanged parent consumer closures")
    current = {"inputs.json": row}
    for name, expected in lock["files"].items():
        _, current[name] = K.read(HERE / name, expected, 0o644)
    return K, {"successor_consumer": current, "parent_consumer": parent_inputs}


def immutable(K, rows):
    for name, row in rows.items():
        need(K.same(K.read(Path(row["path"]), row, row["mode"])[1], row), "complete bytes, mode and physical identity unchanged: " + name)


def module_inputs(K, directory, exact_population=False):
    directory = Path(directory)
    manifest = K.parse_json(K.read(HERE / "producer-inputs.json", mode=0o644)[0])
    need(manifest["schema"] == "heptatorch.e891.exact-producer-inputs.v1" and len(manifest["files"]) == 18, "exact full producer closure")
    raw, package_row = K.read(directory / "package.json", PRODUCER_PACKAGE, 0o644)
    package = K.parse_json(raw)
    need(package["schema"] == "heptatorch.typed-overlap3478-int64-argument-inputs.v2", "fixed original package schema")
    need(set(package["files"]) | {"package.json"} == set(manifest["files"]) and len(package["files"]) == 17, "all seventeen original inputs plus independently pinned package")
    result = {}
    for name, expected in manifest["files"].items():
        need(Path(name).name == name, "flat immutable producer input name")
        data, row = K.read(directory / name, expected, 0o644)
        need(hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == expected["git_blob"], "entire immutable Git object: " + name)
        if name != "package.json":
            need(K.same(pin(data), package["files"][name]), "original package identity: " + name)
        result[name] = row
    need(K.same(result["package.json"], package_row), "independent package read identity")
    if exact_population:
        need(set(K.census(directory)) == set(result), "fresh producer contains exactly all eighteen inputs")
    return package, result


def exact_inverse(K, before, after, edits, before_key="old", after_key="new"):
    restored = after
    for row in reversed(edits):
        at, previous, current = row["offset"], row[before_key].encode(), row[after_key].encode()
        need(type(at) is int and at >= 0 and restored[at:at + len(current)] == current, "every exact inverse offset and replacement")
        restored = restored[:at] + previous + restored[at + len(current):]
    need(restored == before, "whole predecessor source inverse")
    forward = before
    for row in edits:
        at, previous, current = row["offset"], row[before_key].encode(), row[after_key].encode()
        need(type(at) is int and at >= 0 and forward[at:at + len(previous)] == previous, "every exact forward offset and predecessor")
        forward = forward[:at] + current + forward[at + len(previous):]
    need(forward == after, "whole successor forward reconstruction")
    return {"original": pin(before), "derived": pin(after), "edits": edits, "whole_forward_exact": True, "whole_inverse_exact": True}


def producer_inverse(K, directory):
    directory = Path(directory)
    before = K.read(directory / "basis-compose.py")[0]
    after = K.read(directory / "compose.py", PRODUCER, 0o644)[0]
    recorded = K.parse_json(K.read(directory / "producer-inverse.json")[0])
    need(len(recorded["edits"]) == 21 and K.same(pin(before), recorded["original_compose"]) and K.same(pin(after), recorded["derived_compose"]), "complete original producer relation")
    proof = exact_inverse(K, before, after, recorded["edits"])
    def bodies(raw):
        lines = raw.splitlines(keepends=True)
        return {n.name: b"".join(lines[n.lineno - 1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef)}
    old, new = bodies(before), bodies(after)
    need(old == new and set(old) == set(recorded["all_original_helper_bodies_unchanged"]) and len(old) == 13, "all thirteen complete original producer helper bodies unchanged")
    return dict(proof, complete_original_helper_bodies=sorted(old), original_record=recorded)


def child_limits():
    resource.setrlimit(resource.RLIMIT_AS, (4 * (1 << 30), 4 * (1 << 30)))
    if hasattr(os, "sched_getaffinity"):
        available = os.sched_getaffinity(0)
        need(bool(available), "one actual available CPU")
        os.sched_setaffinity(0, {min(available)})


def stage(K, argv, cwd, directory, timeout=1200):
    """Only callers' fixed Python source stages; native tooling has no entry here."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    need(type(timeout) is int and timeout == 1200, "unchanged original source/partition deadline")
    need(argv[:4] == [sys.executable, "-I", "-S", "-B"], "fixed isolated Python source process")
    request = {"argv": argv, "cwd": str(cwd), "timeout_seconds": timeout, "cleanup_timeout_seconds": 15, "address_space_limit_bytes": 4 * (1 << 30), "cpu_affinity_count": 1, "file_creation_umask": 0o022}
    K.save(directory / "request.json", request)
    start = time.monotonic()
    child = None
    stdout = stderr = b""
    terminal = {"argv": argv, "pid": None, "exit_code": None, "started": False, "timed_out": False, "stdout_EOF": False, "stderr_EOF": False, "kill_requested": False, "kill_succeeded": False, "cleanup_completed": False}
    error = None
    try:
        child = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True, preexec_fn=child_limits, umask=0o022)
        terminal.update(started=True, pid=child.pid)
        try:
            stdout, stderr = child.communicate(timeout=timeout)
            terminal.update(stdout_EOF=True, stderr_EOF=True, cleanup_completed=True)
        except subprocess.TimeoutExpired as first:
            terminal["timed_out"] = True
            stdout, stderr = first.output or b"", first.stderr or b""
            K.save(directory / "timeout-initial.stdout", stdout)
            K.save(directory / "timeout-initial.stderr", stderr)
            terminal["kill_requested"] = True
            try:
                os.killpg(child.pid, signal.SIGKILL)
                terminal["kill_succeeded"] = True
            except BaseException:
                terminal["kill_error"] = traceback.format_exc()
            try:
                stdout, stderr = child.communicate(timeout=15)
                terminal.update(stdout_EOF=True, stderr_EOF=True, cleanup_completed=True)
            except subprocess.TimeoutExpired as final:
                stdout, stderr = final.output or stdout, final.stderr or stderr
                K.save(directory / "cleanup-timeout.stdout", stdout)
                K.save(directory / "cleanup-timeout.stderr", stderr)
                raise
        terminal["exit_code"] = child.returncode
    except BaseException:
        error = traceback.format_exc()
        terminal["execution_error"] = error
        if child is not None:
            terminal["exit_code"] = child.poll()
    finally:
        terminal["elapsed_seconds"] = time.monotonic() - start
        for name, raw in (("stdout", stdout), ("stderr", stderr)):
            need(type(raw) is bytes, "complete original binary stream or available prefix")
            terminal[name] = K.save(directory / name, raw)
        K.save(directory / "terminal.json", terminal)
    need(error is None and terminal["exit_code"] == 0 and type(terminal["exit_code"]) is int and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True and terminal["timed_out"] is False and stderr == b"", "complete source child exit, original deadline and dual EOF")
    return terminal


def read_stage(K, directory, argv, cwd, recorded):
    directory = Path(directory)
    req = K.parse_json(K.read(directory / "request.json", mode=0o644)[0])
    term = K.parse_json(K.read(directory / "terminal.json", mode=0o644)[0])
    need(K.same(req, {"argv": argv, "cwd": str(cwd), "timeout_seconds": 1200, "cleanup_timeout_seconds": 15, "address_space_limit_bytes": 4 * (1 << 30), "cpu_affinity_count": 1, "file_creation_umask": 0o022}), "entire exact source command and original source budget")
    need(K.same(term, recorded) and term["argv"] == argv and type(term["pid"]) is int and term["pid"] > 0, "whole source terminal and original process")
    need(type(term["exit_code"]) is int and term["exit_code"] == 0 and all(term[k] is True for k in ("started", "stdout_EOF", "stderr_EOF", "cleanup_completed")) and all(term[k] is False for k in ("timed_out", "kill_requested", "kill_succeeded")), "actual successful source process")
    for name in ("stdout", "stderr"):
        raw, row = K.read(directory / name, term[name], 0o644)
        need(K.same(row, term[name]) and (name != "stderr" or raw == b""), "complete stream and unchanged physical identity")
    return {"request": req, "terminal": term}
