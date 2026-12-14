#!/usr/bin/env python3
"""Two independent calls retain the full repaired runtime dictionaries; no product execution."""
import argparse
import builtins
import hashlib
import os
from pathlib import Path
import platform
import sys
import traceback
import types

_COMMON_SHA = "0d734d24f8f7f56bfe4efdcf12b5c5612331fc107256a2708998e998150f95f3"
HERE = Path(__file__).resolve().parent
_common = (HERE / "ci_common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != _COMMON_SHA:
    raise RuntimeError("complete repaired common identity")
C = types.ModuleType("own1565_repaired_common")
exec(compile(_common, str(HERE / "ci_common.py"), "exec"), C.__dict__)

def load_inputs(lock_path, lock_sha):
    raw, info = C.regular(lock_path, {"sha256": lock_sha}, keep=True, single_link=True)
    lock = C.decode(raw)
    C.need(lock["schema"] == "heptatorch.own1565.proc-environment-repair-source-lock.v1",
           "exact source lock schema")
    C.need(C.census(HERE) == set(lock["files"]) | {"source-lock.json"}, "complete independent source scope")
    seen = {name: C.regular(HERE / C.relative(name), dict(spec, mode=0o644), single_link=True)
            for name, spec in lock["files"].items()}
    baseline = C.decode((HERE / "baseline.json").read_bytes())
    return lock, info, seen, baseline

def complete_runtime(output, expected):
    raw, identity = C.regular(HERE / "environment_witness.py", expected, keep=True, single_link=True)
    module = types.ModuleType("own1565_repaired_environment_witness")
    module.__file__ = str(HERE / "environment_witness.py")
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    calls = []
    proc_names = {"/proc/self/maps", "/proc/meminfo", "/proc/cpuinfo", "/proc/self/cgroup"}
    cgroup_names = {"/sys/fs/cgroup/" + name for name in
                   ("cgroup.controllers", "cpu.max", "memory.max", "memory.swap.max",
                    "memory.current", "memory.events", "pids.max")}
    class RecordedFile:
        def __init__(self, path, mode, buffering):
            C.need(str(path) in proc_names | cgroup_names and mode == "rb" and buffering == 0,
                   "only original exact proc/sys reads are traced")
            self.stream = builtins.open(path, mode, buffering=buffering)
            self.row = {"path": str(path), "reads": []}
            calls.append(self.row)
        def __enter__(self):
            return self
        def __exit__(self, kind, value, tb):
            self.stream.close()
        def read(self, count):
            raw = self.stream.read(count)
            self.row["reads"].append(dict(requested=count, **C.pin(raw), EOF=(raw == b"")))
            return raw
    # Passive tracing delegates every call unchanged to the real unbuffered file.
    # The exact proc_text body, its bound and the witness runtime code remain unchanged.
    module.C.proc_text.__globals__["open"] = RecordedFile
    runtime = module.runtime_identity(None, output)
    for row in calls:
        C.need(row["reads"] and row["reads"][-1]["EOF"]
               and all(0 < read["requested"] <= 65536 for read in row["reads"]),
               "each real original proc/sys call reached EOF with bounded requests")
        row["bytes"] = sum(read["bytes"] for read in row["reads"])
        C.need(row["bytes"] <= (16777216 if row["path"] in proc_names else 1048576),
               "original per-file resource bound retained")
    C.need({row["path"] for row in calls if row["path"] in proc_names} == proc_names,
           "all four original proc files observed")
    C.save(output, "proc-read-calls.json", calls)
    return runtime, identity, calls

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, required=True)
    parser.add_argument("--lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tools-root", type=Path, required=True)
    parser.add_argument("--label", choices=("first", "last"), required=True)
    args = parser.parse_args()
    os.umask(0o077)
    lock, lock_info, inputs, baseline = load_inputs(args.lock, args.lock_sha256)
    output = C.fresh_directory(args.output)
    report = {"schema": "heptatorch.own1565.repaired-runtime-observation.v1", "status": "STARTED",
              "label": args.label, "argv": sys.argv, "product_executed": False, "tools_executed": False,
              "original_product_conclusion": "failure", "input_lock": lock_info, "inputs": inputs}
    C.save(output, "initial.json", report)
    try:
        C.need(sys.platform == "linux" and platform.machine() == "x86_64"
               and list(sys.version_info[:3]) == baseline["expected_Python"]["version"]
               and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
               and sys.flags.optimize == 0, "exact independent isolated Linux runtime")
        report["disk"] = C.disk(output)
        C.need(report["disk"]["passed"], "original actual 16GiB disk gate retained")
        runtime, witness_info, calls = complete_runtime(output, lock["files"]["environment_witness.py"])
        expected = baseline["frozen_original_compatibility"]
        for key in ("python", "stdlib_sha256", "tools"):
            C.need(runtime["compatibility"][key] == expected[key],
                   "all original non-map compatibility identity retained: " + key)
        C.need(runtime["compatibility_sha256"] == C.sha(C.encoded(runtime["compatibility"])),
               "complete fresh canonical compatibility identity")
        relative = {"compiler": "hepta-stack-budget/native/stack-module-compiler",
                    "linker": "hepta-current-entropy/generator-session-linker"}
        tools = {label: C.regular(args.tools_root / rel, baseline["expected_tool_identities"][label],
                                  single_link=True) for label, rel in relative.items()}
        for name, old in inputs.items():
            C.need(C.regular(HERE / C.relative(name), old, single_link=True) == old,
                   "complete independent source unchanged: " + name)
        C.need(C.regular(args.lock, lock_info, single_link=True) == lock_info, "lock unchanged")
        report.update(status="PASS_COMPLETE_REPAIRED_RUNTIME_OBSERVATION_ONLY", runtime=runtime,
                      runtime_source=witness_info, proc_read_calls=calls, compiler_and_linker=tools,
                      mapped_library_set_complete_to_actual_EOF=True)
        C.save(output, "result.json", report)
        print(C.encoded(report).decode(), end="")
        return 0
    except BaseException as exc:
        report.update(status="FAIL_OR_UNCONFIRMED_RUNTIME_OBSERVATION", error_type=type(exc).__name__,
                      error=str(exc), traceback=traceback.format_exc())
        C.save(output, "failure.json", report)
        print(C.encoded(report).decode(), end="")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
