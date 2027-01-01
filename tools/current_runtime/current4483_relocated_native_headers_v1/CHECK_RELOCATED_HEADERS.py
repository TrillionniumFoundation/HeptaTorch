#!/usr/bin/env python3
"""Check exact relocated dependencies using the original input reader."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import sys
import time
import types

HEADER = {"bytes": 24974, "sha256": "039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"}
DIRS = ("current4483_empty_sgd_zero_strides_native_v1", "current4483_empty_zero_strides_native_v1")


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def identity(row):
    return {k: row[k] for k in ("bytes", "sha256")}


def load(name, raw, path):
    m = types.ModuleType(name)
    m.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), m.__dict__)
    return m


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    signal.alarm(15)
    os.setpriority(os.PRIO_PROCESS, 0, 19)
    started, cpu = time.monotonic(), time.process_time()
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--relation", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    root = args.repo.absolute()
    relations = json.loads(args.relation.read_bytes())
    assert [x["directory"] for x in relations] == list(DIRS)
    original_path = root / "tools/current_runtime/CHECK_COMPLETE_ORIGINAL_HEADER.py"
    original = original_path.read_bytes()
    assert pin(original) == HEADER
    rows = []
    for name, relation in zip(DIRS, relations):
        base = root / "tools/current_runtime" / name
        inputs_raw = (base / "INPUTS.json").read_bytes()
        trigger_raw = (base / "TRIGGER.json").read_bytes()
        assert inputs_raw == relation["complete_new_input_utf8"].encode()
        assert trigger_raw == relation["complete_new_trigger_utf8"].encode()
        inputs, trigger = json.loads(inputs_raw), json.loads(trigger_raw)
        old_inputs = json.loads(relation["complete_original_input_utf8"])
        old_trigger = json.loads(relation["complete_original_trigger_utf8"])
        new_path = "tools/current_runtime/" + name + "/CHECK_COMPLETE_ORIGINAL_HEADER.py"
        remaining = [r for r in inputs["files"] if r["path"] != new_path]
        assert sorted(remaining, key=lambda r: r["path"]) == sorted(old_inputs["files"], key=lambda r: r["path"])
        assert len(remaining) == len(old_inputs["files"])
        assert inputs["files_count"] == len(inputs["files"]) == old_inputs["files_count"] + 1
        assert inputs["total_bytes"] == sum(r["bytes"] for r in inputs["files"]) == old_inputs["total_bytes"] + HEADER["bytes"]
        before = {k: v for k, v in old_inputs.items() if k not in ("files", "files_count", "total_bytes")}
        after = {k: v for k, v in inputs.items() if k not in ("files", "files_count", "total_bytes")}
        assert before == after
        assert {k: v for k, v in trigger.items() if k not in ("inputs", "corrected_dependency_run")} == {k: v for k, v in old_trigger.items() if k != "inputs"}
        assert identity(trigger["inputs"]) == pin(inputs_raw)
        table = {r["path"]: r for r in inputs["files"]}
        assert len(table) == len(inputs["files"])
        entry_path = base / "ENTRY.py"
        entry_raw = entry_path.read_bytes()
        assert pin(entry_raw) == identity(table[entry_path.relative_to(root).as_posix()])
        entry = load("_exact_relocated_original_entry", entry_raw, entry_path)
        dependencies = []
        for controller in ("SUPERVISED65.py", "MACHINE64.py"):
            path = base / controller
            raw = path.read_bytes()
            assert pin(raw) == identity(table[path.relative_to(root).as_posix()])
            calls = [n for n in ast.walk(ast.parse(raw)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "with_name"]
            assert len(calls) == 2
            names = []
            for call in calls:
                assert len(call.args) == 1 and not call.keywords and isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str)
                sibling = call.args[0].value
                assert sibling in ("ENTRY.py", "CHECK_COMPLETE_ORIGINAL_HEADER.py")
                names.append(sibling)
                dep = path.with_name(sibling)
                wanted = table[dep.relative_to(root).as_posix()]
                body, version = entry.read(dep, wanted)
                assert pin(body) == identity(wanted)
                again, version2 = entry.read(dep, wanted)
                assert again == body and version2 == version
                if sibling == "CHECK_COMPLETE_ORIGINAL_HEADER.py":
                    assert body == original and pin(body) == HEADER
                    module = load("_exact_original_header_model", body, dep)
                    assert all(callable(getattr(module, k)) for k in ("parse", "validate", "header", "check_layout"))
                dependencies.append({"controller": controller, "name": sibling, "line": call.lineno, "identity": pin(body), "original_reader_rechecked": True})
            assert sorted(names) == ["CHECK_COMPLETE_ORIGINAL_HEADER.py", "ENTRY.py"]
        rows.append({"directory": name, "inputs": pin(inputs_raw), "trigger": pin(trigger_raw), "old_files": len(old_inputs["files"]), "new_files": len(inputs["files"]), "dependencies": dependencies, "old_rows_and_metadata_unchanged": True})
    report = {"schema": "heptatorch.current4483.relocated-header-closure-check.v1", "status": "PASS_EXACT_ORIGINAL_RELOCATED_HELPERS", "header": HEADER, "rows": rows, "all_eight_relative_reads_and_rechecks": True, "native_processes_started": 0, "application_executed": False, "runtime_qualified": False, "full_SOURCE_admission": False, "full_PyTorch_rewrite_complete": False, "elapsed_seconds": time.monotonic() - started, "cpu_seconds": time.process_time() - cpu, "limits": {"cpu_seconds": 10, "alarm_seconds": 15, "address_space_bytes": 268435456, "nice": 19}}
    out = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as f:
        f.write(out)
    assert args.output.read_bytes() == out
    print(json.dumps({"status": report["status"], "report": pin(out), "elapsed_seconds": report["elapsed_seconds"]}, sort_keys=True))


if __name__ == "__main__":
    main()
