#!/usr/bin/env python3
"""Reconstruct the complete merged HIA source from its pinned warning baseline."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types

BUILDER = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")
ASSETS = ("apply.py", "SOURCE_DELTA.json", "LAYOUT.json",
          "base-manifest.json", "target-manifest.json")

def require(value, message):
    if not value:
        raise ValueError(message)

def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def pin(state):
    return {key: state[key] for key in ("bytes", "sha256")}

def safe(path):
    require(path.is_absolute(), "absolute path required")
    require(not any(item.is_symlink() for item in (path, *path.parents)),
            "symlinked path refused: " + str(path))

def read(path):
    safe(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
                "single-link regular file required")
        identity = {key: str(getattr(before, key)) for key in FIELDS}
        raw = stream.read()
        require(identity == {key: str(getattr(os.fstat(stream.fileno()), key)) for key in FIELDS},
                "open file changed")
    require(identity == {key: str(getattr(path.lstat(), key)) for key in FIELDS},
            "path identity changed")
    return raw, {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                 "physical": identity}

def put(path, raw):
    safe(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    safe(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        require(stream.write(raw) == len(raw), "short write")
        stream.flush()
        os.fsync(stream.fileno())
    actual, state = read(path)
    require(actual == raw, "complete output readback differs")
    return state

def inventory(root):
    safe(root)
    result = []
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            path = Path(directory) / name
            require(not path.is_symlink(), "symlinked directory")
        for name in files:
            path = Path(directory) / name
            require(not path.is_symlink(), "symlinked member")
            result.append(str(path.relative_to(root)))
    return sorted(result)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--basis", type=Path, required=True,
                        help="repository root containing tools/current_runtime/source")
    parser.add_argument("--output", type=Path, required=True,
                        help="absent repository root to create")
    parser.add_argument("--reverse", action="store_true",
                        help="restore the exact warning baseline from the merged source")
    args = parser.parse_args()
    require(not sys.flags.optimize, "assertions must remain enabled")
    basis, output = args.basis.absolute(), args.output.absolute()
    safe(basis)
    safe(output)
    require(basis != output and basis not in output.parents and output not in basis.parents,
            "basis and output must be separate trees")
    require(not output.exists(), "new output path required")
    home = Path(__file__).absolute().parent
    watched = {}
    def watch(path, expected=None):
        raw, state = read(path)
        if expected is not None:
            require(pin(state) == expected, "content commitment differs: " + str(path))
        require(str(path) not in watched or watched[str(path)] == state,
                "accepted input changed")
        watched[str(path)] = state
        return raw
    index_raw = watch(home / "INPUTS.json")
    index = parse(index_raw)
    require(index["schema"] == "heptatorch.merged-peer-source-inputs.v1",
            "unknown input contract")
    require(set(index["files"]) == set(ASSETS), "input file set differs")
    assets = {name: watch(home / name, index["files"][name]) for name in ASSETS}
    delta, layout = parse(assets["SOURCE_DELTA.json"]), parse(assets["LAYOUT.json"])
    require(delta["schema"] == "heptatorch.whole-function-delta.v1"
            and layout["schema"] == "heptatorch.complete-source-layout.v1",
            "unknown source carrier schema")
    current, target = ("target", "base") if args.reverse else ("base", "target")
    current_manifest_raw = assets[current + "-manifest.json"]
    target_manifest_raw = assets[target + "-manifest.json"]
    current_manifest, target_manifest = parse(current_manifest_raw), parse(target_manifest_raw)
    build_path = basis / "tools/current_runtime/build.py"
    build_raw = watch(build_path, index["builder"])
    require(hashlib.sha256(build_raw).hexdigest() == BUILDER, "fixed builder differs")
    builder = types.ModuleType("fixed_complete_source_builder")
    builder.__file__ = str(build_path)
    exec(compile(build_raw, str(build_path), "exec"), builder.__dict__)
    require(builder.LIMITS == index["limits"], "original limits differ")
    inspector_path = basis / "tools/stack_budget/inspect_stack.py"
    inspector_raw = watch(inspector_path, index["inspector"])
    require(hashlib.sha256(inspector_raw).hexdigest() == builder.INSPECTOR,
            "fixed stack inspector differs")
    source = basis / "tools/current_runtime/source"
    require(watch(source / "manifest.json") == current_manifest_raw, "basis manifest differs")
    before_members = inventory(source)
    expected_members = sorted(["manifest.json", current_manifest["runtime"]["path"],
                               *[entry["path"] for entry in current_manifest["units"]]])
    require(before_members == expected_members, "basis source membership differs")
    def bind(path, digest):
        raw = watch(path)
        require(hashlib.sha256(raw).hexdigest() == digest, "basis source differs")
        return raw
    runtime, units, source_summary = builder.check_sources(current_manifest, source, bind)
    definitions = dict(builder.parse_source(runtime)["definitions"])
    names = layout["names"]
    require(isinstance(names, list) and len(names) == len(set(names))
            and all(isinstance(name, str) and re.fullmatch(builder.NAME, name.encode()) for name in names),
            "invalid source name table")
    def decode_ids(ids):
        require(isinstance(ids, list) and len(ids) == len(set(ids))
                and all(type(item) is int and 0 <= item < len(names) for item in ids),
                "invalid ordered function identifiers")
        return [names[item] for item in ids]
    def validate_side(side, manifest, raw_runtime, parsed_units):
        recipe = layout[side]
        ordered_definitions = builder.parse_source(raw_runtime)["definitions"]
        require(recipe["runtime"]["header"].encode() +
                b"".join(ordered_definitions[name]
                         for name in decode_ids(recipe["runtime"]["definitions"])) == raw_runtime,
                "complete aggregate layout differs")
        require(pin(read(source / manifest["runtime"]["path"])[1]) == recipe["runtime"]["pin"],
                "aggregate commitment differs")
        require([item["name"] for item in recipe["units"]] ==
                [entry["name"] for entry in manifest["units"]], "unit order differs")
        for item, (entry, raw, parsed) in zip(recipe["units"], parsed_units):
            require(item["path"] == entry["path"] and item["sha256"] == entry["sha256"]
                    and item["bytes"] == len(raw), "unit record differs")
            if entry["name"] in builder.SUPPORT:
                require(item.get("support") is True, "support marker differs")
            else:
                require(item.get("support") is False
                        and decode_ids(item["definitions"]) == list(parsed["definitions"])
                        and decode_ids(item["imports"]) == list(parsed["imports"])
                        and decode_ids(item["exports"]) == parsed["exports"],
                        "ordered unit layout differs")
    validate_side(current, current_manifest, runtime, units)
    seen = set()
    for change in delta["functions"]:
        name = change["name"]
        require(name not in seen, "duplicate function delta")
        seen.add(name)
        before = change["after"] if args.reverse else change["before"]
        after = change["before"] if args.reverse else change["after"]
        require(before != after and (before is not None or after is not None),
                "empty function delta")
        if before is None:
            require(name not in definitions, "added function already exists")
        else:
            require(definitions.get(name) == before.encode(), "complete function preimage differs: " + name)
        if after is None:
            del definitions[name]
        else:
            body = after.encode()
            parsed = builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 delta_check\n" + body)
            require(list(parsed["definitions"]) == [name], "delta is not exactly one whole function")
            definitions[name] = body
    recipe = layout[target]
    aggregate_order = decode_ids(recipe["runtime"]["definitions"])
    require(set(aggregate_order) == set(definitions), "aggregate coverage differs")
    aggregate = recipe["runtime"]["header"].encode() + b"".join(definitions[name] for name in aggregate_order)
    require({"bytes": len(aggregate), "sha256": hashlib.sha256(aggregate).hexdigest()} ==
            recipe["runtime"]["pin"], "target aggregate bytes differ")
    support = {entry["name"]: raw for entry, raw, _ in units if entry["name"] in builder.SUPPORT}
    providers = dict(definitions)
    for entry, raw, parsed in units:
        if entry["name"] in builder.SUPPORT:
            for name in parsed["exports"]:
                require(name not in providers, "duplicate global function")
                providers[name] = parsed["definitions"][name]
    def external(name):
        raw = providers[name]
        match = builder.HEADER.match(raw)
        require(match is not None, "provider signature missing")
        return raw[:match.start(5)] + b"external()" + raw[match.end(5):match.end()]
    virtual_root = output / "tools/current_runtime/source"
    payloads = {target_manifest["runtime"]["path"]: aggregate,
                "manifest.json": target_manifest_raw}
    require([item["name"] for item in recipe["units"]] ==
            [entry["name"] for entry in target_manifest["units"]], "target unit order differs")
    for item, entry in zip(recipe["units"], target_manifest["units"]):
        require(item["path"] == entry["path"], "target unit path differs")
        builder.relative(virtual_root, item["path"])
        if item.get("support") is True:
            require(entry["name"] in builder.SUPPORT, "unknown support unit")
            raw = support[entry["name"]]
        else:
            require(item.get("support") is False and entry["name"] not in builder.SUPPORT,
                    "support classification differs")
            exports = decode_ids(item["exports"])
            imports = decode_ids(item["imports"])
            defs = decode_ids(item["definitions"])
            raw = item["header"].encode() + b"exports(" + ",".join(exports).encode() + b")\n"
            raw += b"".join(external(name) for name in imports)
            raw += b"".join(definitions[name] for name in defs)
        require(len(raw) == item["bytes"] and hashlib.sha256(raw).hexdigest() ==
                item["sha256"] == entry["sha256"], "complete target unit differs")
        require(item["path"] not in payloads, "duplicate target path")
        payloads[item["path"]] = raw
    def virtual_bind(path, digest):
        rel = str(path.relative_to(virtual_root))
        raw = payloads[rel]
        require(hashlib.sha256(raw).hexdigest() == digest, "virtual source differs")
        return raw
    _, _, target_summary = builder.check_sources(target_manifest, virtual_root, virtual_bind)
    require(source_summary == index[current + "_summary"]
            and target_summary == index[target + "_summary"], "complete source summary differs")
    require(inventory(source) == before_members, "basis membership changed")
    for path, state in watched.items():
        require(read(Path(path))[1] == state, "input changed before publication")
    output.mkdir(mode=0o700)
    outputs = {}
    for rel, raw in payloads.items():
        path = virtual_root / rel
        outputs[str(path)] = put(path, raw)
    for rel, raw in (("tools/current_runtime/build.py", build_raw),
                     ("tools/stack_budget/inspect_stack.py", inspector_raw)):
        path = output / rel
        outputs[str(path)] = put(path, raw)
    expected_output_members = sorted(str(Path(path).relative_to(output)) for path in outputs)
    require(inventory(output) == expected_output_members, "output membership differs")
    def output_bind(path, digest):
        raw, state = read(path)
        require(state == outputs[str(path)] and state["sha256"] == digest,
                "published source changed")
        return raw
    _, _, actual_summary = builder.check_sources(target_manifest, virtual_root, output_bind)
    require(actual_summary == target_summary, "published complete source proof differs")
    require(inventory(source) == before_members, "basis source tree changed")
    for path, state in watched.items():
        require(read(Path(path))[1] == state, "input changed")
    for path, state in outputs.items():
        require(read(Path(path))[1] == state, "output changed")
    require(inventory(output) == expected_output_members, "output membership changed")
    report = {"schema": "heptatorch.complete-source-apply.v1",
              "status": "PASS_COMPLETE_SOURCE", "direction": current + "_to_" + target,
              "source": source_summary, "target": target_summary,
              "whole_functions_changed": len(seen), "limits": builder.LIMITS,
              "inputs": watched, "outputs": outputs,
              "all_input_and_output_bytes_and_nine_physical_fields_unchanged": True,
              "source_tree_membership_unchanged": True,
              "output_tree_membership_unchanged": True,
              "native_build_executed": False, "numerical_qualification": False,
              "full_pytorch_rewrite_complete": False}
    receipt = put(output / "APPLY_REPORT.json", encode(report))
    print(json.dumps({"status": report["status"], "direction": report["direction"],
                      "report": {"path": str(output / "APPLY_REPORT.json"), **pin(receipt)},
                      "source_sha256": actual_summary["source_sha256"],
                      "functions": actual_summary["functions"],
                      "units": actual_summary["units_planned"],
                      "files": len(outputs)}, sort_keys=True))

if __name__ == "__main__":
    main()
