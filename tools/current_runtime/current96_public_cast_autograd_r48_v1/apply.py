#!/usr/bin/env python3
"""Assemble the exact public cast-autograd increment from the 2604 source tree."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import types

sys.dont_write_bytecode = True
GROUPS = {"source82": "source82", "client14": "client14",
          "canonical_client14": "canonical-client14"}
PREFIX = "tools/current_runtime/source/"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read(path, expected):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "nonsymlink input")
    with path.open("rb") as stream:
        first = os.fstat(stream.fileno())
        require(stat.S_ISREG(first.st_mode), "regular input")
        raw = stream.read()
        last = os.fstat(stream.fileno())
    require(all(getattr(first, k) == getattr(last, k) == getattr(path.stat(), k)
                for k in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
            "input changed while reading")
    require(pin(raw) == expected, "complete input identity: " + str(path))
    return raw


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    require(read(path, pin(raw)) == raw, "complete output readback")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    package = Path(__file__).resolve().parent
    spec = json.loads((package / "SPEC.json").read_bytes())
    require(spec["schema"] == "heptatorch.public-cast-autograd.source-delta.r48.v1", "schema")
    source = args.base_assembly.resolve(strict=True)
    output = args.output.absolute()
    require(not output.exists() and source not in output.parents and output not in source.parents
            and not any(p.is_symlink() for p in (output, *output.parents)), "fresh disjoint output")
    before = {}
    for group, directory in GROUPS.items():
        root, expected = source / directory, spec["before"][group]
        require(len(expected) == (82 if group == "source82" else 14), "complete input population")
        require({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()} == set(expected),
                "complete input membership")
        require(all(not Path(name).is_absolute() and ".." not in Path(name).parts for name in expected),
                "relative input names")
        before[group] = {name: read(root / name, identity) for name, identity in expected.items()}
    builder_path = "tools/current_runtime/build.py"
    builder_raw = before["source82"][builder_path]
    require(pin(builder_raw) == spec["builder"], "pinned original typed builder")
    builder = types.ModuleType("public_cast_original_builder")
    builder.__file__ = str(source / "source82" / builder_path)
    ast.parse(builder_raw)
    exec(compile(builder_raw, builder.__file__, "exec"), builder.__dict__)
    require(builder.LIMITS == spec["limits"] and len(builder.LIMITS) == 14, "original fourteen limits")
    after = {group: dict(files) for group, files in before.items()}
    runtime_path = PREFIX + "runtime.hepta"
    manifest_path = PREFIX + "manifest.json"
    original = builder.parse_source(before["source82"][runtime_path])
    manifest = json.loads(before["source82"][manifest_path])
    old_units = {entry["name"]: builder.parse_source(before["source82"][PREFIX + entry["path"]], True)
                 for entry in manifest["units"]}
    changed_units = set()
    raw = before["source82"][runtime_path]
    inverse = []
    require(len(spec["functions"]) == 10 and len(spec["additions"]) == 2, "declared HIA scope")
    for name, item in spec["functions"].items():
        old = read(package / item["before_file"], item["before"])
        new = read(package / item["after_file"], item["after"])
        require(original["definitions"][name] == old
                and old_units[item["owner"]]["definitions"][name] == old, "whole function preimage")
        require(raw.count(old) == 1, "unique whole function")
        raw = raw.replace(old, new, 1)
        changed_units.add(item["owner"])
        inverse.append((old, new))
    additions = []
    for name, item in spec["additions"].items():
        require(name not in original["definitions"], "new native function identity")
        new = read(package / item["after_file"], item["after"])
        raw += new
        additions.append(new)
        changed_units.add(item["owner"])
    reverse = raw
    for new in reversed(additions):
        require(reverse.endswith(new), "complete native append inverse")
        reverse = reverse[:-len(new)]
    for old, new in reversed(inverse):
        require(reverse.count(new) == 1, "unique complete native inverse")
        reverse = reverse.replace(new, old, 1)
    require(reverse == before["source82"][runtime_path], "complete aggregate native inverse")
    parsed = builder.parse_source(raw)
    require(set(parsed["definitions"]) == set(original["definitions"]) | set(spec["additions"]),
            "exact native function population")
    require(all(parsed["signatures"][name] == sig for name, sig in original["signatures"].items()),
            "all existing native ABI signatures preserved")
    after["source82"][runtime_path] = raw
    for entry in manifest["units"]:
        unit_name = entry["name"]
        if unit_name not in changed_units:
            continue
        path = PREFIX + entry["path"]
        old_raw = before["source82"][path]
        names = list(old_units[unit_name]["definitions"])
        names.extend(name for name, item in spec["additions"].items() if item["owner"] == unit_name)
        targets = set().union(*(parsed["calls"][name] for name in names))
        declarations = []
        for name in sorted(targets - set(names)):
            body = parsed["definitions"].get(name)
            if body is None:
                declaration = re.search(rb"^fn " + name.encode() + rb"\([^\n]* external\(\)\n", old_raw, re.M)
                require(declaration is not None, "support import declaration")
                declarations.append(declaration[0])
            else:
                header = body.split(b"\n", 1)[0]
                declarations.append(re.sub(rb"entry\([^\n]+\)$", b"external()", header) + b"\n")
        after["source82"][path] = (old_raw.split(b"\n", 1)[0] + b"\nexports(" +
            ",".join(names).encode() + b")\n" + b"".join(declarations) +
            b"".join(parsed["definitions"][name] for name in names))
        builder.parse_source(after["source82"][path], True)
    after["source82"][manifest_path] = read(package / "manifest.after.json",
                                               spec["after"]["source82"][manifest_path])
    tensor_path = "heptatorch/_tensor.py"
    client = before["canonical_client14"][tensor_path]
    for edit in spec["canonical_client_edits"]:
        old, new = edit["before"].encode(), edit["after"].encode()
        require(client.count(old) == 1 and client.count(new) == 0, "canonical graph-tag preimage")
        client = client.replace(old, new, 1)
    after["canonical_client14"][tensor_path] = client
    for group, files in after.items():
        require({name: pin(body) for name, body in files.items()} == spec["after"][group],
                "complete expected output identities")
        if group != "source82":
            for name, body in files.items():
                ast.parse(body, name)
    output.mkdir(parents=True)
    for group, directory in GROUPS.items():
        for name, body in after[group].items():
            write(output / directory / name, body)
    typed_manifest = json.loads(after["source82"][manifest_path])
    _, _, checked = builder.check_sources(typed_manifest,
        output / "source82/tools/current_runtime/source", builder.read_file)
    require(checked["units_planned"] == 64, "unchanged 64-unit bound")
    for key in ("functions", "blocks", "instructions"):
        require(checked[key] == spec["counts_after"][key], "exact native source count")
    for group, directory in GROUPS.items():
        for name, identity in spec["before"][group].items():
            require(read(source / directory / name, identity) == before[group][name], "unchanged base source")
    result = {"schema": "heptatorch.public-cast-autograd.assembly.r48.v1",
              "status": "PASS_COMPLETE_82_PLUS_TWO14_SOURCE_ASSEMBLY_ONLY",
              "source_files": 82, "client_files": 28, "functions_changed": 10,
              "functions_added": 2, "canonical_graph_tag_files_changed": 1,
              "counts": spec["counts_after"], "expected_native": spec["native_after"],
              "native_executed": False, "compiler_executed": False,
              "full_PyTorch_qualification": False}
    write(output / "ASSEMBLED_FILES.json", encode(spec["after"]))
    write(output / "APPLIED.json", encode(result))
    print(json.dumps(result), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
