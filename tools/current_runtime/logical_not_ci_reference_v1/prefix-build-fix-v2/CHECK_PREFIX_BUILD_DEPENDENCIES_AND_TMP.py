#!/usr/bin/env python3
"""Bounded local regression for the real first independent CPython CI failure."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parent
results = []
resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
signal.alarm(30)
def need(value, label):
    if not value:
        raise AssertionError(label)
def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def record(label, function):
    value = function()
    results.append({"name": label, "pass": True, "detail": value})
def rejected(function):
    try:
        function()
    except (ValueError, OSError, UnicodeDecodeError) as error:
        return {"exception": type(error).__name__, "message": str(error)}
    raise AssertionError("negative unexpectedly accepted")
raw = (ROOT / "BUILD_OFFICIAL_CPYTHON_PREFIX.py").read_bytes()
old = (ROOT / "BUILD_OFFICIAL_CPYTHON_PREFIX.before.py").read_bytes()
smoke = (ROOT / "STDLIB_ONLY_SMOKE.original.py").read_bytes()
spec = importlib.util.spec_from_file_location("_prefix_under_test", ROOT / "BUILD_OFFICIAL_CPYTHON_PREFIX.py")
M = importlib.util.module_from_spec(spec)
exec(compile(raw, str(ROOT / "BUILD_OFFICIAL_CPYTHON_PREFIX.py"), "exec", dont_inherit=True), M.__dict__)
def whole_inverses():
    answer = {}
    for name, actual in (("COMPLETE_PREFIX_INVERSE.json", raw),
                         ("COMPLETE_PIPELINE_INVERSE.json", (ROOT / "RUN_REFERENCE_ENVIRONMENT_PIPELINE.py").read_bytes())):
        inverse = json.loads((ROOT / name).read_bytes())
        s = inverse["before"]["whole_utf8"]
        for step in inverse["steps"]:
            need(identity(s.encode()) == {k: step["before_pin"][k] for k in ("bytes", "sha256")}, "step before")
            start = step["offset"]
            need(s[start:start+len(step["before"])] == step["before"], "complete old slice")
            s = s[:start] + step["after"] + s[start+len(step["before"]):]
            need(identity(s.encode()) == {k: step["after_pin"][k] for k in ("bytes", "sha256")}, "step after")
        need(s.encode() == actual, "whole actual after")
        for step in reversed(inverse["steps"]):
            start = step["offset"]
            need(s[start:start+len(step["after"])] == step["after"], "complete inverse slice")
            s = s[:start] + step["before"] + s[start+len(step["after"]):]
        need(s == inverse["before"]["whole_utf8"], "whole restored before")
        answer[name] = len(inverse["steps"])
    return answer
record("complete_forward_and_reverse_inverses", whole_inverses)
def original_helpers():
    def bodies(content):
        tree = ast.parse(content)
        lines = content.decode().splitlines(keepends=True)
        return {node.name: "".join(lines[node.lineno-1:node.end_lineno])
                for node in tree.body if isinstance(node, ast.FunctionDef)}
    before, after = bodies(old), bodies(raw)
    names = [n for n in before if n != "main"]
    need(len(names) == 9 and all(before[n] == after[n] for n in names), "all nine original helpers")
    return names
record("all_original_nine_helpers_byte_identical", original_helpers)
def syntax():
    names = []
    for path in sorted(ROOT.glob("*.py")):
        content = path.read_bytes()
        ast.parse(content)
        compile(content, str(path), "exec", dont_inherit=True)
        names.append(path.name)
    return names
record("all_Python_AST_and_compile", syntax)
configure = (ROOT / "actual-first-failure.configure.stdout.txt").read_bytes()
install = (ROOT / "actual-first-failure.install.stderr.txt").read_bytes()
record("actual_first_configure_missing_lzma_rejected",
       lambda: rejected(lambda: M.configured_original_modules(smoke, configure)))
one_fixed = configure.replace(b"_lzma... missing", b"_lzma... yes")
record("actual_first_configure_still_missing_bz2_rejected",
       lambda: rejected(lambda: M.configured_original_modules(smoke, one_fixed)))
both_fixed_fixture = one_fixed.replace(b"_bz2... missing", b"_bz2... yes")
good = M.configured_original_modules(smoke, both_fixed_fixture)
record("configure_fixture_only_both_dependencies_present",
       lambda: {"reported": good["reported_modules"],
                "unreported_actual_import_still_required": len(good["unreported_modules_require_original_actual_import"]),
                "complete_names": len(good["original_modules"]), "fixture_not_build": True})
for name in good["original_modules"]:
    needle = ("checking for stdlib extension module " + name + "... yes").encode()
    if needle in both_fixed_fixture:
        mutant = both_fixed_fixture.replace(needle, needle[:-3]+b"missing")
    else:
        mutant = both_fixed_fixture + ("\nchecking for stdlib extension module " + name + "... missing\n").encode()
    record("original37_missing_" + name, lambda mutant=mutant: rejected(
        lambda: M.configured_original_modules(smoke, mutant)))
for name in ("_ctypes", "_ssl", "_hashlib", "_bz2", "_lzma", "zlib"):
    mutant = both_fixed_fixture + ("\nchecking for stdlib extension module " + name + "... yes\n").encode()
    record("duplicate_configure_" + name, lambda mutant=mutant: rejected(
        lambda: M.configured_original_modules(smoke, mutant)))
record("actual_first_complete_install_stderr_rejected",
       lambda: rejected(lambda: M.check_install_stderr(install)))
for text in ("Traceback (most recent call last):\n",
             "OSError: AF_UNIX path too long\n",
             "make: [Makefile:2427: libinstall] Error 1 (ignored)\n",
             "make[2]: [Makefile:2428: libinstall] Error 1 (ignored)\n"):
    record("isolated_install_failure_" + str(len(results)),
           lambda text=text: rejected(lambda: M.check_install_stderr(text.encode())))
record("benign_pip_path_warning_remains_accepted",
       lambda: M.check_install_stderr(b"WARNING: The scripts pip3 and pip3.12 are installed in '/fresh/bin' which is not on PATH.\n"))
record("invalid_UTF8_install_log_rejected", lambda: rejected(lambda: M.check_install_stderr(b"\xff")))
for bad in (b"", b"Package: liblzma-dev\nStatus: deinstall ok config-files\nVersion: 1\nArchitecture: amd64\n\n",
            b"Package: liblzma-dev\nStatus: install ok installed\nVersion: 1\nArchitecture: arm64\n\n"):
    def bad_bind(path, expected=None, committed=True, content=bad):
        need(str(path) == "/var/lib/dpkg/status" and committed is False, "negative fails before header access")
        return content
    record("missing_wrong_dependency_status_" + str(len(results)),
           lambda bad_bind=bad_bind: rejected(lambda: M.bind_required_build_dependencies(bad_bind)))
need(sys.argv[1:] in ([], ["--fixtures-only"]), "closed local regression arguments")
if sys.argv[1:] == ["--fixtures-only"]:
    report = {"schema": "heptatorch.reference-prefix.actual-local-fixture-regression.v1",
              "status": "PASS_LOCAL_FIXTURES_ONLY", "tests": results, "passed": len(results),
              "prefix": identity(raw), "before": identity(old),
              "actual_failure_configure": identity(configure), "actual_failure_install_stderr": identity(install),
              "actual_python": sys.version, "actual_executable": sys.executable,
              "AF_UNIX_and_forkserver_tests_executed": False,
              "separate_first_full_local_attempt": "PermissionError: socket(AF_UNIX, SOCK_STREAM), operation not permitted",
              "official_CPython_build_executed": False, "fixed11_environment_executed": False,
              "Torch_executed": False, "reference_qualification": None, "native_qualification": None,
              "limits": {"CPU_seconds": 15, "alarm_seconds": 30, "AS_bytes": 268435456}}
    report_raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
    with (ROOT / "LOCAL_FIXTURE_REGRESSION_REPORT.json").open("xb") as stream:
        stream.write(report_raw)
    signal.alarm(0)
    print(json.dumps({"status":report["status"],"passed":len(results),"report":identity(report_raw)},sort_keys=True))
    raise SystemExit(0)
created = []
try:
    with tempfile.TemporaryDirectory(prefix="numeric-prefix-regression-") as directory:
        own = Path(directory)
        output = own / ("long-isolated-output-" + "a"*80) / "official-python"
        root, proof = M.create_short_temporary_root(output)
        created.append(root)
        need(root.parent == Path("/tmp") and len(os.fsencode(root)) == 26, "exact short root")
        record("real_AF_UNIX_bind_listen_close", lambda: proof)
        record("same_output_existing_temp_root_rejected",
               lambda: rejected(lambda: M.create_short_temporary_root(output)))
        other_output = own / "other-official-python"
        collision = Path("/tmp") / ("htpy-" + hashlib.sha256(str(other_output).encode()).hexdigest()[:16])
        need(not collision.exists() and not collision.is_symlink(), "fresh local negative target")
        collision.symlink_to(own)
        try:
            record("existing_symlink_temp_root_rejected",
                   lambda: rejected(lambda: M.create_short_temporary_root(other_output)))
        finally:
            need(collision.is_symlink() and collision.readlink() == own, "only remove exact own negative symlink")
            collision.unlink()
        long_parent = own / ("x" * 90)
        long_parent.mkdir()
        long_address = long_parent / "listener-abcdefgh"
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
            record("real_old_shape_AF_UNIX_length_failure", lambda: rejected(
                lambda: listener.bind(str(long_address))))
        code = ("import json,multiprocessing,tempfile;"
                "p=multiprocessing.get_context('forkserver').Process(target=int);"
                "p.start();p.join(8);assert p.exitcode==0;"
                "print(json.dumps({'tempdir':tempfile.gettempdir(),'child_exit':p.exitcode},sort_keys=True))")
        process = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", code],
                                 stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 env={"PATH": "/usr/bin:/bin", "LC_ALL": "C", "TMPDIR": str(root)},
                                 timeout=15, check=False)
        need(process.returncode == 0 and not process.stderr, "actual forkserver completes without original bind failure")
        value = json.loads(process.stdout)
        need(value == {"tempdir": str(root), "child_exit": 0}, "actual short-temp forkserver result")
        record("real_multiprocessing_forkserver_subprocess",
               lambda: {"argv": [sys.executable, "-I", "-S", "-B", "-c", code],
                        "returncode": process.returncode, "stdout": process.stdout.decode(),
                        "stderr": process.stderr.decode(), "result": value})
        need(stat.S_IMODE(root.stat().st_mode) == 0o700 and not list(root.iterdir()),
             "forkserver cleaned its own socket and private root remains empty")
finally:
    for path in created:
        need(path.parent == Path("/tmp") and path.name.startswith("htpy-") and path.is_dir()
             and path.stat().st_uid == os.geteuid() and not list(path.iterdir()),
             "remove only exact own empty regression temporary directory")
        path.rmdir()
signal.alarm(0)
report = {"schema": "heptatorch.reference-prefix.actual-local-regression.v1",
          "status": "PASS_LOCAL_DEPENDENCY_AND_SOCKET_REGRESSION_ONLY",
          "tests": results, "passed": len(results), "prefix": identity(raw), "before": identity(old),
          "actual_failure_configure": identity(configure), "actual_failure_install_stderr": identity(install),
          "actual_python": sys.version, "actual_executable": sys.executable,
          "actual_AF_UNIX_probe": True, "actual_forkserver_subprocess": True,
          "official_CPython_build_executed": False, "fixed11_environment_executed": False,
          "Torch_executed": False, "reference_qualification": None, "native_qualification": None,
          "limits": {"CPU_seconds": 15, "alarm_seconds": 30, "AS_bytes": 268435456}}
report_raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
with (ROOT / "LOCAL_REGRESSION_REPORT.json").open("xb") as stream:
    stream.write(report_raw)
print(json.dumps({"status":report["status"],"passed":len(results),"report":identity(report_raw)},sort_keys=True))
