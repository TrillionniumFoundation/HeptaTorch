#!/usr/bin/env python3
"""Compile/help and audit-boundary checks only; no H3056 cold admission is run here."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import subprocess
import sys
import time
import traceback

ROOT = Path("/tmp/HeptaTorch-unified3056-native114-source-v2")
SOURCE = ROOT / "HeptaTorch/tests/unified_training3056_canonical_v1/read_cold.py"
COORDINATOR = SOURCE.with_name("run_native.py")
OUT = ROOT / "cold-only-source-preflight-v2"


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    OUT.mkdir()
    start = time.monotonic()
    result = dict(schema="heptatorch.unified3056.canonical114.cold-reader-source-preflight.v1",
                  status="RUNNING", actual_H_cold_admission_executed=False,
                  reference_result_created=False, native_executed=False, Torch_executed=False,
                  numerical_qualification=False)
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_AS, (256 << 20, 256 << 20))
        resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
        inputs = {str(path): pin(path.read_bytes()) for path in (SOURCE, COORDINATOR, Path(__file__))}
        raw = SOURCE.read_bytes()
        compile(raw, str(SOURCE), "exec", dont_inherit=True, optimize=0)
        spec = importlib.util.spec_from_file_location("cold_only_source_preflight", SOURCE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert module.COORDINATOR == pin(COORDINATOR.read_bytes())
        tree = ast.parse(raw)
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
        delegated = [node.func.attr for node in calls
                     if isinstance(node.func, ast.Attribute)
                     and isinstance(node.func.value, ast.Name) and node.func.value.id == "m"]
        assert delegated == ["Inputs", "source_inputs", "cold_admission"]
        assert sum(isinstance(node.func, ast.Attribute) and node.func.attr == "verify"
                   and isinstance(node.func.value, ast.Name) and node.func.value.id == "book"
                   for node in calls) == 2
        assert not any(isinstance(node.func, ast.Attribute) and node.func.attr in
                       ("reference_admission", "execute", "check_group", "plan") for node in calls)
        executions = []
        checks = [
            ("help", [sys.executable, "-I", "-S", "-B", str(SOURCE), "--help"], 0),
            ("wrong-cold-path-refusal",
             [sys.executable, "-I", "-S", "-B", str(SOURCE),
              "--repository", str(ROOT / "HeptaTorch"), "--resource-repository", str(ROOT / "HeptaTorch"),
              "--build", "/tmp/synthetic-only-wrong-cold/build/native",
              "--cold-report", "/tmp/synthetic-only-wrong-cold/report.json",
              "--output", str(OUT / "must-not-be-created")], 1),
        ]
        for label, argv, expected_exit in checks:
            p = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               check=False, timeout=15)
            (OUT / (label + ".stdout")).write_bytes(p.stdout)
            (OUT / (label + ".stderr")).write_bytes(p.stderr)
            assert p.returncode == expected_exit
            if label == "help":
                assert not p.stderr and b"--reference-root" not in p.stdout and b"--cold-report" in p.stdout
            else:
                assert b"only exact original H3056 physical paths" in p.stderr
                assert not (OUT / "must-not-be-created").exists()
            executions.append(dict(label=label, argv=argv, exit_code=p.returncode,
                                   stdout=pin(p.stdout), stderr=pin(p.stderr),
                                   stdout_EOF=True, stderr_EOF=True))
        audit_output = OUT / "synthetic-audit-output"
        audit_output.mkdir()
        payload = '''
import importlib.util, json, pathlib, subprocess, sys
source, output, outside = map(pathlib.Path, sys.argv[1:])
spec=importlib.util.spec_from_file_location("actual_audit_boundary", source)
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
attempts=[]; m.install_read_only_audit(output, attempts)
assert source.read_bytes()
(output/"allowed.json").write_text("{}\\n")
rows=[]
for name, operation in [
    ("subprocess-blocked", lambda: subprocess.run(["/usr/bin/true"], check=True)),
    ("Torch-import-blocked", lambda: __import__("torch")),
    ("NumPy-import-blocked", lambda: __import__("numpy")),
    ("write-outside-private-evidence-blocked", lambda: outside.write_text("forbidden"))]:
    try:
        operation()
    except RuntimeError as error:
        assert "cold-only forbidden operation:" in str(error)
        rows.append(dict(name=name, status="PASS_EXPECTED_REJECTION", message=str(error)))
    else:
        raise AssertionError(name)
assert len(attempts)==4 and not outside.exists()
print(json.dumps(dict(status="PASS_READ_ONLY_AUDIT_BOUNDARY_FIXTURES",
                     positive_complete_source_read_and_private_write=True,
                     controls=rows, blocked_operation_attempts=attempts,
                     actual_H_cold_admission=False, native_executed=False, Torch_executed=False)))
'''
        argv = [sys.executable, "-I", "-S", "-B", "-c", payload, str(SOURCE),
                str(audit_output), str(OUT / "outside-audit-output-forbidden.txt")]
        p = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=15)
        (OUT / "audit-boundaries.stdout").write_bytes(p.stdout)
        (OUT / "audit-boundaries.stderr").write_bytes(p.stderr)
        assert p.returncode == 0 and not p.stderr
        fixture = json.loads(p.stdout)
        assert fixture["status"] == "PASS_READ_ONLY_AUDIT_BOUNDARY_FIXTURES"
        assert len(fixture["controls"]) == 4
        executions.append(dict(label="actual-audit-boundaries", argv=argv, exit_code=p.returncode,
                               stdout=pin(p.stdout), stderr=pin(p.stderr),
                               stdout_EOF=True, stderr_EOF=True))
        after = {path: pin(Path(path).read_bytes()) for path in inputs}
        assert after == inputs
        result.update(status="PASS_COLD_ONLY_SOURCE_HELP_EXACT_DELEGATION_AND_AUDIT_REFUSALS",
                      complete_inputs_before=inputs, complete_inputs_after=after,
                      entire_fixed_coordinator=module.COORDINATOR,
                      actual_source_processes=executions,
                      static_exact_original_source_inputs_cold_admission_and_book_verify_delegation=True,
                      actual_audit_boundary_fixture=fixture,
                      current_H_cold_report_or_products_read=False,
                      all_sources_unchanged=True)
        return 0
    except BaseException:
        result.update(status="FAIL_COLD_ONLY_SOURCE_PREFLIGHT_RETAINED", traceback=traceback.format_exc())
        raise
    finally:
        result["elapsed_seconds"] = time.monotonic() - start
        (OUT / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: result.get(key) for key in
                          ("status", "elapsed_seconds", "all_sources_unchanged", "actual_H_cold_admission_executed")}))


if __name__ == "__main__":
    raise SystemExit(main())
