#!/usr/bin/env python3
"""Derive complete original file readers for one explicitly bound actual image.

This prepares source only. Every original build receipt remains unchanged and
the prepared readers must subsequently read both complete physical builds.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import sys
import types

FIXED = {
    "build.py": (18770, "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"),
    "qualification.py": (7806, "f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6"),
    "generic-read.py": (22240, "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"),
    "inspect_stack.py": (4962, "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"),
    "common3700-builder_bridge.py": (11069, "8e3fbdd09e7452ae04cd462f0c0d27badba9cb4d6fe93f000956db0606aedca9"),
    "common3700-profile.py": (21998, "db32d5497feed66a2441056e467a20d1f70529d437ab01f88072d33504f45a3c"),
}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    need(path.read_bytes() == raw, "complete source readback")

def module(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def undo(raw, proof, original):
    need(pin(raw) == proof["derived"] and pin(original) == proof["original"], "whole inverse endpoints")
    for row in reversed(proof["edits"]):
        before, after, offset = row["before"].encode(), row["after"].encode(), row["offset"]
        need(raw[offset:offset + len(after)] == after, "whole inverse context")
        raw = raw[:offset] + before + raw[offset + len(after):]
    need(raw == original and proof["whole_original_inverse"], "every original byte recovered")

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--basis", type=Path, required=True)
    parser.add_argument("--configuration", type=Path, required=True)
    parser.add_argument("--reader", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original isolated assertion execution")
    files = {name: (args.basis / name).read_bytes() for name in FIXED}
    for name, (size, digest) in FIXED.items():
        need(pin(files[name]) == dict(bytes=size, sha256=digest), "whole frozen original " + name)
    config_raw = args.configuration.read_bytes()
    config = json.loads(config_raw)
    need(config["schema"] == "heptatorch.original35.retain800.reader-binding.v1", "explicit target schema")
    need(config["namespace"] == "original35_retain800_profile_v1", "independent target namespace")
    profile = config["profile"]
    n, units = profile["functions"], profile["units"]
    need(n == 3632 and units == 31 and config["full_source"]["functions"] == 3836,
         "full source and actually built projection have distinct explicit census")
    need(config["full_source"]["sha256"] == "1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0"
         and config["projected"]["sha256"] == profile["source_sha256"] == "8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
         and config["native"]["sha256"] == profile["native_sha256"] == "b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057",
         "one exact actual joint3836 target")
    need(profile["numerical_qualification_granted"] is False
         and profile["historical_native_PASS_transferred"] is False,
         "no source-only numerical qualification")
    need(len(profile["object_order"]) == len(profile["object_sha256"]) == units
         and set(profile["object_order"]) == set(profile["object_sha256"]), "all actual units")
    for key in ("build_directory", "second_build_directory", "source_manifest"):
        need(Path(profile[key]).is_absolute() and ".." not in Path(profile[key]).parts, "explicit physical path")
    need(Path(config["producer_root"]).is_absolute(), "explicit physical original producer")
    old = module(args.basis / "common3700-builder_bridge.py", files["common3700-builder_bridge.py"],
                 "original3700_complete_bridge_for_joint3836_derivation")
    old_condition = """    need(profile['functions'] == 3700 and profile['units'] == len(profile['object_sha256']) == 32
         and profile['source_sha256'] == 'e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03'
         and profile['native_sha256'] == '020fe49aa06cf8374357cb3d828c7577bcdafe72866171805f3ac4c45a857ba6',
         'only the independently admitted complete actual3700 profile')"""
    new_condition = ("    need(profile['functions'] == " + repr(n)
        + " and profile['units'] == len(profile['object_sha256']) == " + repr(units)
        + "\n         and profile['source_sha256'] == " + repr(profile["source_sha256"])
        + "\n         and profile['native_sha256'] == " + repr(profile["native_sha256"])
        + ",\n         'only the independently admitted complete actual3836 projection profile')")
    namespace = config["namespace"]
    edits = [
        ("same original producer bytes at their actual fresh physical root",
         "PRODUCER_ROOT = Path('/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1/build/builder')",
         "PRODUCER_ROOT = Path(" + repr(config["producer_root"]) + ")"),
        ("explicit complete actual3836 source, native and actual projected census", old_condition, new_condition),
        ("independent qualification bridge source namespace",
         'ROOT / "tools/current_runtime/original35_common3700_profile_v1/builder_bridge.py"',
         'ROOT / "tools/current_runtime/' + namespace + '/builder_bridge.py"'),
        ("independent complete physical adapter source namespace",
         "repository / 'tools/current_runtime/original35_common3700_profile_v1' / name",
         "repository / 'tools/current_runtime/" + namespace + "' / name"),
        ("all actual31 original physical role obligations",
         "need(len(manifest['units']) == 32 and len(paths) == len(set(paths)) == 4 * 32 + 18,\n"
         "         'all 141 original generic paths and five whole-producer paths for actual32 units')",
         "need(len(manifest['units']) == 31 and len(paths) == len(set(paths)) == 4 * 31 + 18,\n"
         "         'all 137 original generic paths and five whole-producer paths for actual31 units')"),
        ("current file-only producer proof schema",
         "schema='heptatorch.full35.actual3700.complete-builder-bridge.v1'",
         "schema='heptatorch.full35.actual3836.complete-builder-bridge.v1'"),
    ]
    bridge_raw, bridge_inverse = old.derive(files["common3700-builder_bridge.py"], edits)
    undo(bridge_raw, bridge_inverse, files["common3700-builder_bridge.py"])
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    bridge_root = output / "tools/current_runtime" / namespace
    initial = {
        "basis-build.py": files["build.py"],
        "basis-qualification.py": files["qualification.py"],
        "basis-common3700-builder_bridge.py": files["common3700-builder_bridge.py"],
        "builder_bridge.py": bridge_raw,
    }
    for name, raw in initial.items():
        write(bridge_root / name, raw)
    bridge = module(bridge_root / "builder_bridge.py", bridge_raw, "joint3836_complete_actual_producer_bridge")
    bound_inputs = {}
    def bind(path, expected=None):
        path = Path(path)
        need(path.parent == bridge_root and path.name in initial, "closed whole-source derivation input")
        raw = path.read_bytes()
        need(raw == initial[path.name] and (expected is None or pin(raw)["sha256"] == expected),
             "complete pinned derivation input")
        bound_inputs[str(path)] = pin(raw)
        return raw
    checker, checker_inverse = bridge.staged_builder(bind)
    recipe, qualification_inverse = bridge.qualification_recipe(files["qualification.py"], profile, bind)
    qualification, repeated = bridge.derive(files["qualification.py"],
        [(row["label"], row["before"], row["after"]) for row in recipe["replacements"]])
    need(repeated == qualification_inverse and len(qualification_inverse["edits"]) == 5
         and len(checker_inverse["edits"]) == 4, "all original five qualifier and four builder adaptations")
    undo(qualification, qualification_inverse, files["qualification.py"])
    undo(checker, checker_inverse, files["build.py"])
    def functions(raw):
        return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(raw).body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    before, after = functions(files["qualification.py"]), functions(qualification)
    need(before.keys() == after.keys() and [name for name in before if before[name] != after[name]] == ["admit_build"],
         "original qualifier changes only its complete build-binding entry")
    outputs = {
        "tools/current_runtime/qualification.py": qualification,
        "tools/current_runtime/build.py": checker,
        "tools/current_runtime/unified_cpu/qualify.py": files["generic-read.py"],
        "tools/stack_budget/inspect_stack.py": files["inspect_stack.py"],
        "basis-common3700-profile.py": files["common3700-profile.py"],
        "reader-policy.json": config_raw,
        "read_originals.py": args.reader.read_bytes(),
        "whole-file-inverses.json": enc(dict(original3700_bridge=bridge_inverse,
            original_qualification=qualification_inverse, original_builder=checker_inverse,
            qualification_recipe=recipe, complete_original_generic_reader_unchanged=True)),
    }
    for relative, raw in outputs.items():
        write(output / relative, raw)
    rows = []
    for path in sorted(output.rglob("*")):
        if path.is_file():
            raw = path.read_bytes()
            if path.suffix == ".py":
                compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            rows.append(dict(path=path.relative_to(output).as_posix(), **pin(raw), mode=0o644))
    lock = dict(schema="heptatorch.original35.joint3836.complete-file-reader-source.v1", files=rows,
                source_preparation_only=True, original_generic_reader_byte_identical=True,
                original_build_receipts_modified=False, numerical_qualification_granted=False)
    write(output / "source-lock.json", enc(lock))
    print(json.dumps(dict(status="PREPARED_COMPLETE_ORIGINAL_FILE_READERS_ONLY", files=len(rows)+1,
        source_lock=pin(enc(lock)), bridge_inverse_edits=len(bridge_inverse["edits"]),
        original_qualification_edits=5, original_builder_edits=4,
        full_source_functions=3836, actual_projected_functions=n, units=units,
        native_or_Torch_executed=False, actual_build_files_admitted=False), sort_keys=True))

if __name__ == "__main__":
    main()
