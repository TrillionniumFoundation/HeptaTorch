#!/usr/bin/env python3
"""Admit fully validated complex ToCopy nodes to the live dtype owner audit.

Only the existing cast selector changes. The complete graph validator, owner
record/reference checks, and copy_ admission and mutation rules stay in use.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

GROUPS = {"source82": 82, "client14": 14, "canonical-client14": 14}
SOURCE = "source82/tools/current_runtime/source"
RUNTIME = SOURCE + "/runtime.hepta"
MANIFEST = SOURCE + "/manifest.json"
OWNER = SOURCE + "/units/scan3920v1_11.hepta"
BUILDER = "source82/tools/current_runtime/build.py"
BUILDER_SHA256 = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
FUNCTION = "native_half_cast_fill_audit_r47_v1"
FUNCTION_SHA256 = "abeffab95b11238932dc68918e1150f261d1402d8965d38640b781c9e08a8340"
BEFORE = b"  typed:bool = bool.or(bfloat,complex_half)\n"
AFTER = b'''  reduced_typed:bool = bool.or(bfloat,complex_half)
  complex64_dtype:u64 = const() {"value":7}
  complex128_dtype:u64 = const() {"value":8}
  complex64:bool = compare.eq(dtype,complex64_dtype)
  complex128:bool = compare.eq(dtype,complex128_dtype)
  wide_complex:bool = bool.or(complex64,complex128)
  typed:bool = bool.or(reduced_typed,wide_complex)
'''
LIMITS = {"source_bytes": 1048576, "object_bytes": 1048576,
          "functions": 256, "blocks": 2560, "blocks_per_function": 256,
          "instructions": 8192, "parameters": 16, "results": 3,
          "objects": 64, "link_bytes": 33554432, "image_bytes": 16777216,
          "stack_path_bytes": 8384512, "stack_bytes": 8388608,
          "stack_reserve_bytes": 4096}


def require(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path, expected=None):
    path = Path(path)
    require(path.is_file() and not any(p.is_symlink() for p in (path, *path.parents)),
            "regular input required: " + str(path))
    raw = path.read_bytes()
    if expected is not None:
        require(identity(raw)["sha256"] == expected, "input hash: " + str(path))
    return raw


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def assemble(base, output):
    base, output = base.absolute(), output.absolute()
    require(not output.exists() and base != output and base not in output.parents
            and output not in base.parents, "fresh output outside the parent assembly required")
    require(not any(p.is_symlink() for p in (base, *base.parents, output, *output.parents)),
            "symlinked assembly paths refused")
    before = {}
    for group, count in GROUPS.items():
        members = sorted(p for p in (base / group).rglob("*") if p.is_file())
        require(len(members) == count, "complete assembly group: " + group)
        for path in members:
            before[path.relative_to(base).as_posix()] = read(path)
    require(identity(before[BUILDER])["sha256"] == BUILDER_SHA256, "original cold builder")
    builder = types.ModuleType("gradient_copy_original_builder")
    builder.__file__ = str(base / BUILDER)
    exec(compile(before[BUILDER], builder.__file__, "exec"), builder.__dict__)
    require(builder.LIMITS == LIMITS, "unchanged original 14 limits")
    manifest = json.loads(before[MANIFEST])
    runtime, units, _ = builder.check_sources(manifest, base / SOURCE, read)
    original = builder.parse_source(runtime)
    require(len(units) == 64 and original["functions"] == 4455, "complete runtime population")
    old = original["definitions"][FUNCTION]
    require(identity(old)["sha256"] == FUNCTION_SHA256 and old.count(BEFORE) == 1,
            "exact cast audit preimage")
    new = old.replace(BEFORE, AFTER, 1)
    after = dict(before)
    for name in (RUNTIME, OWNER):
        require(after[name].count(old) == 1, "same original function in aggregate and owner")
        after[name] = after[name].replace(old, new, 1)
    parsed = builder.parse_source(after[RUNTIME])
    require(parsed["signatures"] == original["signatures"], "unchanged runtime ABI")
    require(set(parsed["definitions"]) == set(original["definitions"]), "unchanged function set")
    require(all(parsed["definitions"][name] == body for name, body in original["definitions"].items()
                if name != FUNCTION), "all other functions unchanged")
    require(parsed["blocks"] == original["blocks"]
            and parsed["instructions"] == original["instructions"] + 6, "exact six-instruction change")
    manifest = copy.deepcopy(manifest)
    require("expected_native_sha256" not in manifest, "no inherited native qualification")
    manifest["name"] = "current96_gradient_copy_r50"
    manifest["runtime"].update(sha256=identity(after[RUNTIME])["sha256"],
                               **{k: parsed[k] for k in ("functions", "blocks", "instructions")})
    for unit in manifest["units"]:
        require("expected_object_sha256" not in unit, "no inherited object qualification")
        unit["sha256"] = identity(after[SOURCE + "/" + unit["path"]])["sha256"]
    after[MANIFEST] = encode(manifest)

    def candidate_read(path, expected=None):
        raw = after[Path(path).relative_to(base).as_posix()]
        if expected is not None:
            require(identity(raw)["sha256"] == expected, "candidate member identity")
        return raw

    _, checked_units, summary = builder.check_sources(manifest, base / SOURCE, candidate_read)
    require(len(checked_units) == 64, "complete candidate unit set")
    require(all(read(base / name) == raw for name, raw in before.items()), "parent inputs unchanged")
    output.mkdir(parents=True)
    for name, raw in after.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        require(read(path) == raw, "candidate file readback")
    index = {"schema": "heptatorch.gradient-copy-r50.assembly.v1", "groups": GROUPS,
             "files": {name: identity(raw) for name, raw in after.items()}, "limits": LIMITS}
    (output / "ASSEMBLY_INDEX.json").write_bytes(encode(index))
    report = {"schema": "heptatorch.gradient-copy-r50.patch.v1", "status": "PASS_SOURCE",
              "function": FUNCTION, "owner": OWNER, "before": identity(old), "after": identity(new),
              "parent_runtime": identity(runtime), "runtime": identity(after[RUNTIME]),
              "changed_files": sorted(name for name in before if after[name] != before[name]),
              "source_files": len(after), "unit_count": len(checked_units), "limits": LIMITS,
              "counts": {k: parsed[k] for k in ("functions", "blocks", "instructions")},
              "source_summary": summary, "clients_unchanged": True, "parent_inputs_unchanged": True,
              "compiler_executed": False, "runtime_qualified": False,
              "full_pytorch_rewrite_complete": False}
    (output / "PATCH_REPORT.json").write_bytes(encode(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "run with -I -S -B and assertions enabled")
    report = assemble(args.assembly, args.output)
    print(json.dumps({k: report[k] for k in ("status", "function", "changed_files", "counts")}, sort_keys=True))


if __name__ == "__main__":
    main()
