#!/usr/bin/env python3
"""Repair F32 SGD arithmetic in the complete qualified scalar64 SGD runtime."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import types

PARENT_SOURCE = "727cb1b5bc0447a77dec3b7ac353779956ca76d21918a3113dd37530d79d97d5"
PARENT_MANIFEST = "1e8fc8fb47057ac5947847a152c6d1f75b4fa9a615bf1f445d5dd6ee64e4860f"
PARENT_BUILDER = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
TARGET = "f64sgd2971_previous_sgd"
F64_TARGET = "f64sgd_scalar64_step_v1"
AUDIT_TARGET = "f64ad_audit_node"
DTYPE_AUDIT_TARGET = "f64_dtype_audit"
ADDED = "sgd_f64_node_valid_v1"
MOVED = "ranknmmad3128_audit_private"
MOVE_TO = "scan3920v1_20"
BEFORE = b'''  v141:u64 = call(v122,v139) {"function":"mulf"}
  v142:u64 = call(v140,v141) {"function":"subf"}
'''
AFTER = b'''  v141:u64 = call(v122) {"function":"negf"}
  v142:u64 = call(v139,v141,v140) {"function":"tsgd_ieee_fma32"}
'''


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent, output = args.parent.resolve(strict=True), args.output.absolute()
    require(not output.exists() and not output.is_symlink(), "output must be new")
    source = parent / "tools/current_runtime/source"
    snapshots = {}

    def bind(path, expected=None):
        path = Path(path)
        require(path.is_file() and not path.is_symlink(), "regular source required")
        raw = path.read_bytes()
        require(expected is None or sha(raw) == expected, "input differs: " + str(path))
        require(path not in snapshots or snapshots[path] == raw, "input changed during derivation")
        snapshots[path] = raw
        return raw

    builder_path = parent / "tools/current_runtime/build.py"
    builder_raw = bind(builder_path, PARENT_BUILDER)
    builder = types.ModuleType("fixed_parent_builder")
    builder.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), "exec"), builder.__dict__)
    old_manifest = json.loads(bind(source / "manifest.json", PARENT_MANIFEST))
    old_runtime, unit_rows, old_summary = builder.check_sources(old_manifest, source, bind)
    require(sha(old_runtime) == PARENT_SOURCE and old_summary["functions"] == 3860,
            "the complete scalar64 SGD parent is required")
    old_definitions = builder.parse_source(old_runtime)["definitions"]
    old_body = old_definitions[TARGET]
    require(old_body.count(BEFORE) == 1, "F32 SGD arithmetic site changed")
    body = bind(Path(__file__).resolve().parent / "functions" / (TARGET + ".hepta"))
    require(body == old_body.replace(BEFORE, AFTER), "delta exceeds the two declared arithmetic calls")
    require(body.replace(AFTER, BEFORE) == old_body, "inverse F32 SGD body differs")
    definitions = dict(old_definitions)
    definitions[TARGET] = body
    functions = Path(__file__).resolve().parent / "functions"
    old_f64 = old_definitions[F64_TARGET]
    old_gate = b'v1:u64 = call(start_s,start_node) {"function":"f64ad_node_valid"}'
    new_gate = b'v1:u64 = call(start_s,start_node) {"function":"sgd_f64_node_valid_v1"}'
    require(old_f64.count(old_gate) == 1, "scalar64 SGD entry validation changed")
    definitions[F64_TARGET] = bind(functions / (F64_TARGET + ".hepta"))
    require(definitions[F64_TARGET] == old_f64.replace(old_gate, new_gate),
            "scalar64 delta exceeds the dedicated optimizer validator")
    old_audit = old_definitions[AUDIT_TARGET]
    require(old_audit.count(old_gate) == 1, "F64 ownership audit entry validation changed")
    definitions[AUDIT_TARGET] = bind(functions / (AUDIT_TARGET + ".hepta"))
    require(definitions[AUDIT_TARGET] == old_audit.replace(old_gate, new_gate),
            "audit delta exceeds fully checked leaf-state admission")
    old_dtype_audit = old_definitions[DTYPE_AUDIT_TARGET]
    old_leaf_gate = b'leaf_view_valid:u64 = call(leaf_view_s,leaf_view_index) {"function":"f64leafviewad_requires_v1"}'
    new_leaf_gate = b'leaf_view_valid:u64 = call(leaf_view_s,leaf_view_index) {"function":"f64leafview_valid_v1"}'
    require(old_dtype_audit.count(old_leaf_gate) == 1, "F64 dtype leaf-view audit gate changed")
    definitions[DTYPE_AUDIT_TARGET] = bind(functions / (DTYPE_AUDIT_TARGET + ".hepta"))
    require(definitions[DTYPE_AUDIT_TARGET] == old_dtype_audit.replace(old_leaf_gate, new_leaf_gate),
            "dtype audit delta exceeds fully checked leaf-view admission")
    definitions[ADDED] = bind(functions / (ADDED + ".hepta"))
    parsed_helper = builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 sgd_view_validator\n" + definitions[ADDED])
    require(list(parsed_helper["definitions"]) == [ADDED] and ADDED not in old_definitions,
            "unexpected optimizer validator function")
    runtime = old_runtime.split(b"\n", 1)[0] + b"\n" + b"".join(definitions.values())
    parsed_runtime = builder.parse_source(runtime)
    preserved = [name for name in old_definitions if definitions[name] == old_definitions[name]]
    require(len(preserved) == 3856 and len(definitions) == 3861, "unexpected whole-body change")
    by_unit = {entry["name"]: (entry, raw, parsed) for entry, raw, parsed in unit_rows}
    ownership = {name: unit for unit, (_, _, parsed) in by_unit.items()
                 for name in parsed["definitions"]}
    affected = {ownership[TARGET], ownership[F64_TARGET], ownership[AUDIT_TARGET], ownership[DTYPE_AUDIT_TARGET]}
    affected.update((ownership[MOVED], MOVE_TO))
    bodies = {name: item for _, _, parsed in unit_rows for name, item in parsed["definitions"].items()}
    bodies.update(definitions)
    new_manifest = json.loads(encode(old_manifest))
    new_manifest.pop("expected_native_sha256", None)
    new_manifest["name"] += "-sgd-f32-exact-v1"
    new_manifest["runtime"] = {"path": "runtime.hepta", "sha256": sha(runtime),
                               **{key: parsed_runtime[key] for key in ("functions", "blocks", "instructions")}}
    generated = {}
    for entry in new_manifest["units"]:
        unit = entry["name"]
        if unit not in affected:
            continue
        _, old_raw, parsed = by_unit[unit]
        local = dict(parsed["definitions"])
        for name in local:
            local[name] = definitions.get(name, local[name])
        if unit == ownership[MOVED]:
            del local[MOVED]
        if unit == MOVE_TO:
            local[MOVED] = definitions[MOVED]
        if unit == ownership[AUDIT_TARGET]:
            local[ADDED] = definitions[ADDED]
        needed = {target.decode() for item in local.values() for target in builder.CALL.findall(item)} - set(local)
        headers = []
        for name in sorted(needed):
            match = builder.HEADER.match(bodies[name])
            require(match is not None, "missing function signature: " + name)
            headers.append(b"fn " + match[1] + b"(" + match[2] + b") -> (" + match[3]
                           + b") effects(" + match[4] + b") external()\n")
        exports = set(parsed["exports"])
        if unit == ownership[MOVED]:
            exports.remove(MOVED)
        if unit == MOVE_TO:
            exports.add(MOVED)
        if unit == ownership[AUDIT_TARGET]:
            exports.add(ADDED)
        raw = old_raw.split(b"\n", 1)[0] + b"\nexports(" + ",".join(sorted(exports)).encode() + b")\n"
        raw += b"".join(headers) + b"".join(local.values())
        builder.parse_source(raw, unit=True)
        generated[entry["path"]] = raw
        entry["sha256"] = sha(raw)
        entry.pop("expected_object_sha256", None)

    output.mkdir(parents=True)
    basis = output / "basis"
    shutil.copytree(parent, basis)
    destination = basis / "tools/current_runtime/source"
    (destination / "runtime.hepta").write_bytes(runtime)
    for path, raw in generated.items():
        (destination / path).write_bytes(raw)
    (destination / "manifest.json").write_bytes(encode(new_manifest))
    _, _, summary = builder.check_sources(new_manifest, destination, builder.read_file)
    require(summary["functions"] == 3861 and len(new_manifest["units"]) == 31,
            "complete runtime composition differs")
    require(all(new_manifest.get(key) == value for key, value in old_manifest.items()
                if key not in ("name", "runtime", "units", "expected_native_sha256")),
            "parent manifest metadata changed")
    for path, raw in snapshots.items():
        require(path.read_bytes() == raw, "input changed: " + str(path))
    report = {
        "schema": "heptatorch.sgd-f32-exact-source.v1",
        "status": "PASS_SOURCE_COMPOSITION",
        "parent_source_sha256": PARENT_SOURCE,
        "source_sha256": sha(runtime),
        "manifest_sha256": sha(encode(new_manifest)),
        "replaced_functions": [TARGET, F64_TARGET, AUDIT_TARGET, DTYPE_AUDIT_TARGET], "added_functions": [ADDED],
        "preserved_parent_functions": len(preserved),
        "moved_whole_functions": {MOVED: {"from": ownership[MOVED], "to": MOVE_TO,
                                          "unchanged_body_sha256": sha(old_definitions[MOVED])}},
        "changed_units": sorted(affected), "limits": builder.LIMITS, "summary": summary,
        "native_build_executed": False, "native_numerical_validation_executed": False,
        "default_runtime_changed": False, "full_pytorch_rewrite_complete": False,
    }
    (output / "source-report.json").write_bytes(encode(report))
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "changed_units")}, sort_keys=True))


if __name__ == "__main__":
    main()
