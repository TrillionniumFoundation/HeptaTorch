#!/usr/bin/env python3
"""Apply the frozen whole-function and module-layout delta to public r39 sources."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import types

PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()

def relative(value):
    p = PurePosixPath(value)
    require(not p.is_absolute() and ".." not in p.parts and value != "", "unsafe relative path")
    return str(p)

def read(path):
    path = Path(path).resolve(strict=True)
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.stat()
    state = {k: getattr(after, k) for k in PHYSICAL}
    require(all(getattr(before, k) == state[k] == getattr(current, k) for k in PHYSICAL),
            "input changed while reading: " + str(path))
    return raw, {"bytes": len(raw), "sha256": sha(raw), "physical": state, "resolved": str(path)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    require(not output.exists() and not output.is_symlink(), "output must be absent")
    home = Path(__file__).resolve().parent
    bound = {}

    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw, state = read(path)
        require(expected is None or state["sha256"] == expected, "input hash differs: " + str(path))
        require(str(path) not in bound or bound[str(path)] == state, "input identity changed: " + str(path))
        bound[str(path)] = state
        return raw

    index = json.loads(bind(home / "INPUTS.json"))
    require(index["schema"] == "heptatorch.exact-native-entry-inputs.v1", "input schema differs")
    for entry in index["files"]:
        raw = bind(home / relative(entry["path"]), entry["sha256"])
        require(len(raw) == entry["bytes"], "input size differs")
    require(Path(__file__).resolve() == (home / "apply_delta.py").resolve() and
            str(Path(__file__).resolve()) in bound, "executed applicator is not indexed")
    plan = json.loads(bind(home / "delta.json"))
    require(plan["schema"] == "heptatorch.exact-runtime-body-placement.v1", "delta schema differs")
    bp = args.base.resolve(strict=True) / "tools/current_runtime/build.py"
    builder = bind(bp, plan["basis"]["builder_sha256"])
    B = types.ModuleType("frozen_builder")
    B.__file__ = str(bp)
    exec(compile(builder, str(bp), "exec"), B.__dict__)
    require(B.LIMITS == plan["limits"], "compiler limits differ")
    inspector = bind(args.base.resolve(strict=True) / "tools/stack_budget/inspect_stack.py", B.INSPECTOR)
    base_source = bp.parent / "source"
    manifest_bytes = bind(base_source / "manifest.json", plan["basis"]["manifest_sha256"])
    original, base_units, before_summary = B.check_sources(json.loads(manifest_bytes), base_source, bind)
    require(sha(original) == plan["basis"]["runtime_sha256"], "basis runtime differs")
    old = B.parse_source(original)["definitions"]
    require(len(old) == plan["basis"]["functions"] and len(base_units) == plan["basis"]["units"],
            "basis counts differ")
    definitions = dict(old)
    changed = set()
    for item in plan["changes"]:
        name, operation = item["function"], item["operation"]
        require(name not in changed, "duplicate function delta")
        changed.add(name)
        if "before" in item:
            pin = item["before"]
            raw = bind(home / relative(pin["path"]), pin["sha256"])
            require(len(raw) == pin["bytes"] and definitions.get(name) == raw, "before body differs: " + name)
        else:
            require(name not in definitions, "added body already exists: " + name)
        if operation == "remove":
            require("before" in item and "after" not in item, "invalid removal")
            del definitions[name]
        else:
            require(operation in ("replace", "add"), "unknown delta operation")
            pin = item["after"]
            raw = bind(home / relative(pin["path"]), pin["sha256"])
            require(len(raw) == pin["bytes"] and B.HEADER.match(raw)[1].decode() == name,
                    "after body identity differs: " + name)
            definitions[name] = raw
    target = plan["target"]
    order = target["runtime_order"]
    require(len(order) == len(set(order)) and set(order) == set(definitions), "runtime order differs")
    runtime = target["runtime_header"].encode() + b"".join(definitions[n] for n in order)
    require(sha(runtime) == target["runtime_sha256"], "target runtime differs")
    require(B.parse_source(runtime)["definitions"] == {n: definitions[n] for n in order},
            "target function framing differs")
    reconstructed = original.split(b"\n", 1)[0] + b"\n" + b"".join(
        old[n] if n in changed else definitions[n] for n in old)
    require(reconstructed == original, "unchanged whole-body inverse differs")
    target_manifest = bind(home / relative(target["manifest"]["path"]), target["manifest_sha256"])
    manifest = json.loads(target_manifest)
    old_units = {entry["name"]: (entry, raw) for entry, raw, _ in base_units}
    output.mkdir(parents=True)
    candidate = output / "source/tools/current_runtime"
    source = candidate / "source"
    source.mkdir(parents=True)
    (candidate / "build.py").write_bytes(builder)
    inspector_destination = output / "source/tools/stack_budget/inspect_stack.py"
    inspector_destination.parent.mkdir(parents=True, exist_ok=True)
    inspector_destination.write_bytes(inspector)
    for unit in plan["units"]:
        if unit["mode"] == "copy":
            old_entry, raw = old_units[unit["base_name"]]
            require(old_entry["path"] == unit["path"], "copied unit path differs")
        else:
            require(unit["mode"] == "compose", "unknown unit mode")
            pin = unit["prefix"]
            prefix = bind(home / relative(pin["path"]), pin["sha256"])
            require(len(prefix) == pin["bytes"], "unit prefix size differs")
            raw = prefix + b"".join(definitions[name] for name in unit["function_order"])
        require(len(raw) == unit["bytes"] and sha(raw) == unit["sha256"], "unit bytes differ: " + unit["name"])
        destination = source / relative(unit["path"])
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
    (source / "runtime.hepta").write_bytes(runtime)
    (source / "manifest.json").write_bytes(target_manifest)
    checked_runtime, checked_units, summary = B.check_sources(manifest, source, bind)
    require(checked_runtime == runtime and len(checked_units) == target["units"], "target source validation differs")
    require(len(definitions) == target["functions"], "target function count differs")
    for name, state in bound.items():
        require(read(Path(name))[1] == state, "bound input changed: " + name)
    report = {"schema": "heptatorch.exact-body-placement-application.v1",
              "status": "PASS_SOURCE_BODY_DAG_LIMITS_AND_INVERSE",
              "basis_runtime_sha256": sha(original), "runtime_sha256": sha(runtime),
              "manifest_sha256": sha(target_manifest), "functions": target["functions"],
              "units": target["units"], "limits": B.LIMITS, "whole_parent_inverse": True,
              "changed_functions": len(changed), "source_summary": summary,
              "native_compiler_executed": False, "numerical_qualification": False,
              "inputs": bound}
    (output / "report.json").write_bytes(encode(report))
    print(json.dumps({key: report[key] for key in
                     ("status", "runtime_sha256", "manifest_sha256", "functions", "units")}, sort_keys=True))

if __name__ == "__main__":
    main()
