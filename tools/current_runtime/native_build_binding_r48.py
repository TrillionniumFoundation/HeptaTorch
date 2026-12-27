#!/usr/bin/env python3
"""Match every assembled HIA unit to its manifest and actual cold-build record.

Use this check in addition to complete source/client membership, native image,
and compiler-process validation. It rejects a modified unit even when a caller
has updated that unit's entry in ASSEMBLED_FILES.json to match the modified file.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath

PREFIX = "tools/current_runtime/source/"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def read(path):
    require(not any(item.is_symlink() for item in (path, *path.parents)) and path.is_file(),
            "regular direct file required: " + str(path))
    return path.read_bytes()


def relative(value):
    require(isinstance(value, str) and value, "unit path must be a nonempty string")
    path = PurePosixPath(value)
    require(not path.is_absolute() and str(path) == value and ".." not in path.parts and "\\" not in value,
            "unit path must be normalized and relative")
    return path


def validate_records(index, manifest, cold):
    """Check independent index, manifest and compiler-unit identities."""
    declared, compiled = manifest["units"], cold["units"]
    require(len(declared) == len(compiled) == 64, "all 64 declared and compiled units are required")
    names = [unit["name"] for unit in declared]
    compiled_names = [unit["name"] for unit in compiled]
    paths = [str(relative(unit["path"])) for unit in declared]
    require(len(set(names)) == len(set(compiled_names)) == len(set(paths)) == 64,
            "duplicate unit name or source path")
    require(set(names) == set(compiled_names), "manifest and compiler unit populations differ")
    require(type(cold["complete_core_bodies_matched"]) is int
            and cold["complete_core_bodies_matched"] == cold["functions"] > 0,
            "complete compiled HIA bodies required")
    source = index["source82"]
    require(source[PREFIX + "manifest.json"]["sha256"] == cold["manifest_sha256"], "manifest/cold identity mismatch")
    runtime_path = PREFIX + str(relative(manifest["runtime"]["path"]))
    require(source[runtime_path]["sha256"] == manifest["runtime"]["sha256"] == cold["source_sha256"],
            "runtime source/manifest/cold identity mismatch")
    for name in ("functions", "blocks", "instructions"):
        require(manifest["runtime"][name] == cold[name], "runtime count differs from cold build: " + name)
    by_name = {unit["name"]: unit for unit in compiled}
    bound = {}
    for unit in declared:
        path = PREFIX + unit["path"]
        record = by_name[unit["name"]]
        require(source[path]["sha256"] == unit["sha256"] == record["source_sha256"],
                "unit source/index/manifest/cold identity mismatch: " + unit["name"])
        require(record["compiler_exit"] == 0 and record["compiler_stderr_bytes"] == 0,
                "unit compiler did not finish cleanly: " + unit["name"])
        bound[unit["name"]] = {"path": path, "bytes": source[path]["bytes"], "sha256": source[path]["sha256"]}
    return bound


def check_unit_binding(assembly, native):
    assembly, native = Path(assembly).absolute(), Path(native).absolute()
    index_raw = read(assembly / "ASSEMBLED_FILES.json")
    manifest_raw = read(assembly / "source82" / PREFIX / "manifest.json")
    cold_raw = read(native.parent / "build.json")
    index, manifest, cold = [json.loads(raw, object_pairs_hook=unique) for raw in (index_raw, manifest_raw, cold_raw)]
    require(identity(manifest_raw) == index["source82"][PREFIX + "manifest.json"], "actual manifest identity mismatch")
    bound = validate_records(index, manifest, cold)
    paths = [PREFIX + manifest["runtime"]["path"], *(unit["path"] for unit in bound.values())]
    for path in paths:
        require(identity(read(assembly / "source82" / path)) == index["source82"][path],
                "actual HIA source identity mismatch: " + path)
    native_pin = identity(read(native))
    require(native_pin == {"bytes": cold["native_bytes"], "sha256": cold["native_sha256"]},
            "native executable differs from cold build")
    return {"schema": "heptatorch.current64-unit-binding.r48.v1", "status": "PASS", "units": bound,
            "native": native_pin, "assembly_index": identity(index_raw),
            "manifest": identity(manifest_raw), "cold_report": identity(cold_raw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = check_unit_binding(args.assembly, args.native)
    if args.output is not None:
        with args.output.open("x") as stream:
            json.dump(result, stream, indent=2, sort_keys=True)
            stream.write("\n")
    print(json.dumps({"status": result["status"], "units": len(result["units"]), "native": result["native"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
