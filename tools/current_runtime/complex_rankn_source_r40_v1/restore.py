#!/usr/bin/env python3
"""Restore the complete pinned 3941-function HIA source basis offline."""
import argparse
import base64
import lzma
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")
PREFIX = "tools/current_runtime/source/"
SCHEMA = "heptatorch.complex-rankn-source.inputs.r40.v1"
MANIFEST_SHA = "f2f22cf842b897e0dc386d301f2cfa0b9ae2096513e41e311a320029414e5e2a"
RUNTIME_SHA = "d03556a61c91519d203d43e6b27c995e54ba52eec0fd6e15cd0329d05b3f176a"
WATCH = {}

def need(value, message):
    if not value:
        raise RuntimeError(message)

def physical(st):
    return {name: str(getattr(st, name)) for name in FIELDS}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode()

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def relative(name):
    need(type(name) is str and name and "\\" not in name and "\x00" not in name, "relative path")
    p = PurePosixPath(name)
    need(not p.is_absolute() and str(p) == name and all(x not in ("", ".", "..") for x in p.parts), "canonical relative path")
    return p

def clean(path):
    need(path.is_absolute() and ".." not in path.parts and "\x00" not in str(path), "absolute canonical path required")
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        try:
            st = os.lstat(current)
        except FileNotFoundError:
            continue
        need(not stat.S_ISLNK(st.st_mode), "symlink path component")
    return path

def read(path, expected=None, watch=True):
    clean(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular file required")
        bound = expected.get("bytes") if expected else None
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(bound + 1 if bound is not None else -1)
        after = os.fstat(fd)
    finally:
        os.close(fd)
    need(physical(before) == physical(after) == physical(os.lstat(path)), "input identity changed during read")
    state = {"bytes": len(raw), "sha256": sha(raw), "physical": physical(after)}
    if expected:
        need(state["sha256"] == expected["sha256"], "whole-file SHA-256 mismatch: " + str(path))
        if "bytes" in expected:
            need(state["bytes"] == expected["bytes"], "whole-file byte count mismatch")
        if "physical" in expected:
            need(state["physical"] == expected["physical"], "nine-field file identity mismatch")
    if watch:
        key = str(path)
        need(key not in WATCH or WATCH[key] == state, "previously accepted input changed")
        WATCH[key] = state
    return raw, state

def write(path, raw):
    clean(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(0o444)
    return read(path, {"bytes": len(raw), "sha256": sha(raw)}, watch=False)[1]

def main(argv=None):
    need(__debug__ and not sys.flags.optimize, "optimized Python is unsupported")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--inputs-sha256", required=True)
    args = parser.parse_args(argv)
    package = clean(Path(__file__).absolute().parent)
    output = clean(args.output)
    need(not output.exists() and output.parent.is_dir(), "absent output with an existing parent required")
    need(len(args.inputs_sha256) == 64 and all(c in "0123456789abcdef" for c in args.inputs_sha256), "full lowercase INPUTS SHA-256 required")
    raw, _ = read(package / "INPUTS.json", {"sha256": args.inputs_sha256})
    index = parse(raw)
    need(index["schema"] == SCHEMA, "fixed input schema")
    own = {name: read(package / relative(name), pin)[0] for name, pin in index["files"].items()}
    need(Path(__file__).absolute() == package / "restore.py" and "restore.py" in own, "pinned entry identity")
    need(len(index["source_files"]) == 43, "complete 43-file source population required")
    parent = parse(own["SOURCE_CONTRACT.json"])
    all_pins = parent["target"]
    source_pins = {name: pin for name, pin in parent["target"].items() if name.startswith(PREFIX)}
    need(source_pins == index["source_files"], "complete published source contract")
    support_pins = {name: pin for name, pin in all_pins.items() if not name.startswith(PREFIX)}
    need(support_pins == index["support_files"], "complete support contract")
    frontend = {"client/heptatorch/" + name for name in ("__init__.py", "_functional.py", "_functional_binary.py", "_functional_complex.py", "_functional_ops.py", "_functional_selection.py", "_grad_mode.py", "_hooks.py", "_native.py", "_rankn.py", "_tensor.py", "nn.py", "optim.py")}
    need(set(support_pins) == frontend | {"tools/current_runtime/build.py", "tools/stack_budget/inspect_stack.py"}, "exact 13 frontend modules and two build helpers")
    need(source_pins[PREFIX + "manifest.json"]["sha256"] == MANIFEST_SHA, "fixed complex rank-N manifest")
    need(source_pins[PREFIX + "runtime.hepta"]["sha256"] == RUNTIME_SHA, "fixed complex rank-N runtime")
    names = index["carrier"]["parts"]
    need(type(names) is list and names and len(set(names)) == len(names), "unique ordered carrier parts")
    joined = b"".join(own[name] for name in names)
    need(len(joined) == index["carrier"]["encoded"]["bytes"] and sha(joined) == index["carrier"]["encoded"]["sha256"], "complete encoded carrier")
    compressed = base64.b64decode(joined, validate=True)
    need(len(compressed) == index["carrier"]["compressed"]["bytes"] and sha(compressed) == index["carrier"]["compressed"]["sha256"], "complete compressed carrier")
    limit = index["carrier"]["decoded"]["bytes"]
    need(type(limit) is int and 0 < limit <= 64 * 1024 * 1024, "bounded decoded carrier")
    with lzma.LZMAFile(io.BytesIO(compressed), mode="rb") as stream:
        decoded = stream.read(limit + 1)
    need(len(decoded) == limit and sha(decoded) == index["carrier"]["decoded"]["sha256"], "complete decoded carrier")
    carrier = parse(decoded)
    need(carrier["schema"] == "heptatorch.complex-rankn-source.carrier.r40.v1", "fixed carrier schema")
    need(set(carrier["files"]) == set(all_pins), "exact complete source and support membership")
    source = {}
    for name, text in carrier["files"].items():
        relative(name)
        need(name in all_pins and type(text) is str, "pinned source or support member")
        data = text.encode("utf-8")
        need(len(data) == all_pins[name]["bytes"] and sha(data) == all_pins[name]["sha256"], "whole source or support file differs from published contract")
        source[name] = data
    manifest = parse(source[PREFIX + "manifest.json"])
    need(manifest["schema"] == "heptatorch.complete-runtime-source.v1", "complete source manifest")
    need(manifest["runtime"]["functions"] == 3941 and len(manifest["units"]) == 41, "3941 functions and 41 units")
    unit_names = [PREFIX + row["path"] for row in manifest["units"]]
    need(len(set(unit_names)) == 41 and set(source_pins) == {PREFIX + "manifest.json", PREFIX + "runtime.hepta", *unit_names}, "all manifest units and no extra source")
    for row in manifest["units"]:
        need(source_pins[PREFIX + row["path"]]["sha256"] == row["sha256"], "manifest/source unit agreement")
    for path, pin in tuple(WATCH.items()):
        read(Path(path), pin)
    output.mkdir(mode=0o700)
    results = {name: write(output / relative(name), data) for name, data in sorted(source.items())}
    source_root = output / PREFIX
    members = sorted(str(p.relative_to(output)) for p in source_root.rglob("*") if p.is_file())
    need(members == sorted(source_pins), "complete restored source tree membership")
    for name, pin in results.items():
        read(output / relative(name), pin, watch=False)
    for path, pin in tuple(WATCH.items()):
        read(Path(path), pin)
    report = {
        "schema": "heptatorch.complex-rankn-source.restore.r40.v1",
        "status": "PASS_COMPLETE_PINNED_COMPLEX_RANKN_SOURCE",
        "source_files": 43, "source_units": 41, "source_functions": 3941,
        "frontend_modules": 13, "build_helpers": 2,
        "source_bytes": sum(len(source[name]) for name in source_pins),
        "support_bytes": sum(len(source[name]) for name in support_pins),
        "inputs_sha256": args.inputs_sha256, "inputs": WATCH, "outputs": results,
        "all_input_and_output_bytes_and_nine_physical_fields_unchanged": True,
        "complete_source_tree_membership_unchanged": True,
        "parent_source_contract_equal": True,
        "compiler_executed": False, "torch_executed": False, "network_used": False,
        "full_pytorch_rewrite_complete": False,
    }
    state = write(output / "restore-report.json", encoded(report))
    print(json.dumps({"status": report["status"], "report": state,
                      "source_files": 43, "source_units": 41, "source_functions": 3941,
        "frontend_modules": 13, "build_helpers": 2},
                     sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
