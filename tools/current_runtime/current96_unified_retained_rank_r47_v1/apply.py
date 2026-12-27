#!/usr/bin/env python3
"""Apply the exact unified68ce -> retained-rank2604 HIA source increment."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

def require(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def read(path, expected):
    path = Path(path)
    require(not any(p.is_symlink() for p in (path, *path.parents)), "regular path")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode), "regular file")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    require(all(getattr(before, k) == getattr(after, k) == getattr(path.stat(), k)
                for k in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
            "unchanged complete input")
    require(pin(raw) == expected, "complete input identity: " + str(path))
    return raw

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    require(read(path, pin(raw)) == raw, "complete output readback")

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    package = Path(__file__).resolve().parent
    spec = json.loads((package / "SPEC.json").read_bytes())
    require(spec["schema"] == "heptatorch.unified-retained-rank.source-delta.v1", "spec schema")
    source = args.base_assembly.resolve(strict=True)
    output = args.output.absolute()
    require(not output.exists() and not any(p.is_symlink() for p in (output, *output.parents)),
            "fresh output")
    directories = {"source82": "source82", "client14": "client14",
                   "canonical_client14": "canonical-client14"}
    before = {}
    for group, directory in directories.items():
        expected = spec["before"][group]
        root = source / directory
        require(len(expected) == (82 if group == "source82" else 14), "complete input population")
        require({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
                == set(expected), "complete input membership")
        for name in expected:
            rel = Path(name)
            require(not rel.is_absolute() and ".." not in rel.parts, "relative file name")
        before[group] = {name: read(root / name, identity)
                         for name, identity in expected.items()}
    runtime = "tools/current_runtime/source/runtime.hepta"
    manifest = "tools/current_runtime/source/manifest.json"
    builder_path = "tools/current_runtime/build.py"
    builder_raw = before["source82"][builder_path]
    require(pin(builder_raw) == spec["builder"], "fixed original typed builder")
    builder = types.ModuleType("retained_rank_original_builder")
    builder.__file__ = str(source / "source82" / builder_path)
    ast.parse(builder_raw)
    exec(compile(builder_raw, builder.__file__, "exec"), builder.__dict__)
    parsed_before = builder.parse_source(before["source82"][runtime])
    after = {group: dict(files) for group, files in before.items()}
    inverse = []
    require(len(spec["functions"]) == 11, "eleven native function changes")
    for name, item in spec["functions"].items():
        old = read(package / item["before_file"], item["before"])
        new = read(package / item["after_file"], item["after"])
        owner = "tools/current_runtime/source/units/" + item["owner"] + ".hepta"
        require(parsed_before["definitions"][name] == old, "whole function preimage")
        require(builder.parse_source(before["source82"][owner], unit=True)["definitions"][name]
                == old, "whole owner agreement")
        for path in (runtime, owner):
            require(after["source82"][path].count(old) == 1, "unique complete function")
            after["source82"][path] = after["source82"][path].replace(old, new, 1)
        inverse.append((old, new, owner))
    parsed_after = builder.parse_source(after["source82"][runtime])
    require(parsed_before["signatures"] == parsed_after["signatures"], "runtime ABI preserved")
    require(set(parsed_before["definitions"]) == set(parsed_after["definitions"]),
            "complete function population")
    require({name for name in parsed_before["definitions"]
             if parsed_before["definitions"][name] != parsed_after["definitions"][name]}
            == set(spec["functions"]), "all other functions unchanged")
    reverse = dict(after["source82"])
    for old, new, owner in inverse:
        for path in (runtime, owner):
            require(reverse[path].count(new) == 1, "unique whole function inverse")
            reverse[path] = reverse[path].replace(new, old, 1)
    require(reverse == before["source82"], "complete source inverse before manifest replacement")
    after["source82"][manifest] = read(package / "manifest.after.json",
                                       spec["after"]["source82"][manifest])
    route = spec["matching_route"]
    tensor = "heptatorch/_tensor.py"
    old = route["before"].encode()
    new = route["after"].encode()
    body = before["client14"][tensor]
    require(body.count(old) == 1 and body.count(new) == 0, "one matching route preimage")
    patched = body.replace(old, new, 1)
    require(patched.count(new) == 1 and patched.replace(new, old, 1) == body,
            "complete client inverse")
    after["client14"][tensor] = patched
    require(builder.LIMITS == spec["limits"] and len(builder.LIMITS) == 14,
            "all original fourteen limits")
    for group, files in after.items():
        require({name: pin(raw) for name, raw in files.items()} == spec["after"][group],
                "complete expected output identities")
        if group != "source82":
            for name, raw in files.items():
                ast.parse(raw, name)
    output.mkdir(parents=True)
    for group, directory in directories.items():
        for name, raw in after[group].items():
            write(output / directory / name, raw)
    typed_manifest = json.loads(after["source82"][manifest])
    def checked_read(path, digest):
        raw = path.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == digest, "typed input source identity")
        return raw
    unused, unused2, checked = builder.check_sources(
        typed_manifest, output / "source82/tools/current_runtime/source", checked_read)
    require(checked["units_planned"] == 64 and checked["functions"] == 4431,
            "original 64-unit source validation")
    for key in ("functions", "blocks", "instructions"):
        require(parsed_after[key] == spec["counts_after"][key], "exact source count")
    for group, directory in directories.items():
        for name, identity in spec["before"][group].items():
            require(read(source / directory / name, identity) == before[group][name],
                    "unchanged base source")
        for name, identity in spec["after"][group].items():
            require(read(output / directory / name, identity) == after[group][name],
                    "unchanged assembled source")
    result = {"status": "PASS_COMPLETE_82_PLUS_TWO14_SOURCE_ASSEMBLY_ONLY",
              "source_files": 82, "client_files": 28, "functions_changed": 11,
              "matching_route_files_changed": 1, "counts": spec["counts_after"],
              "expected_native": spec["native_after"], "native_executed": False,
              "compiler_executed": False, "full_PyTorch_qualification": False}
    write(output / "APPLIED.json", encode(result))
    print(json.dumps(result), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
