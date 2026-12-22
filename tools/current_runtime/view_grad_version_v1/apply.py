#!/usr/bin/env python3
"""Compose native selection gradients on the complete scalar64 SGD runtime."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import types

PARENT_SOURCE = "727cb1b5bc0447a77dec3b7ac353779956ca76d21918a3113dd37530d79d97d5"
PARENT_MANIFEST = "1e8fc8fb47057ac5947847a152c6d1f75b4fa9a615bf1f445d5dd6ee64e4860f"
PARENT_BUILDER = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
ADDED = ('selection_view_tensor_v1', 'selection_view_record_v1', 'selection_view_backward_v1', 'selection_view_command_v1', 'expand_view_tensor_v1', 'expand_view_backward_v1', 'expand_view_command_v1', 'expand_view_compare_v1', 'expand_view_iterator_v1', 'expand_view_index_v1', 'expand_view_reduce_element_v1', 'expand_view_reduce_cascade_v1', 'expand_view_reduce_lane_v1', 'expand_view_reduce_sum_v1', 'expand_view_sum_v1')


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
    definitions = dict(old_definitions)
    functions = Path(__file__).resolve().parent / "functions"
    for name in ADDED:
        raw = bind(functions / (name + ".hepta"))
        parsed = builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 selection_view_delta\n" + raw)
        require(list(parsed["definitions"]) == [name], "unexpected delta function")
        require(name not in definitions, "function already exists")
        definitions[name] = raw

    derive_path = Path(__file__).resolve().parent / "derive.py"
    derive_raw = bind(derive_path)
    derivation = types.ModuleType("fixed_selection_derivation")
    derivation.__file__ = str(derive_path)
    exec(compile(derive_raw, str(derive_path), "exec"), derivation.__dict__)
    generator_path = Path(__file__).resolve().parent / "generate_reductions.py"
    generator_raw = bind(generator_path)
    generator = types.ModuleType("fixed_reduction_derivation")
    generator.__file__ = str(generator_path)
    exec(compile(generator_raw, str(generator_path), "exec"), generator.__dict__)
    for name, raw in generator.generate(parent).items():
        require(raw == bind(functions / (name + ".hepta")), "reduction derivation differs")
    replacements = derivation.derive(parent)
    for name, raw in replacements.items():
        require(raw == bind(functions / (name + ".hepta")), "derived complete body differs")
        definitions[name] = raw
    runtime = old_runtime.split(b"\n", 1)[0] + b"\n" + b"".join(definitions.values())
    parsed_runtime = builder.parse_source(runtime)
    preserved = [name for name in old_definitions if definitions[name] == old_definitions[name]]
    require(len(preserved) == 3856 and len(definitions) == 3875, "unexpected whole-body change")
    by_unit = {entry["name"]: (entry, raw, parsed) for entry, raw, parsed in unit_rows}
    ownership = {name: unit for unit, (_, _, parsed) in by_unit.items()
                 for name in parsed["definitions"]}
    placements = {
        "selection_view_tensor_v1": ownership["rankn_index_views_tensor"],
        "selection_view_record_v1": ownership["rankn_index_views_tensor"],
        "selection_view_backward_v1": ownership["shape_previous_partial_apply_node"],
        "selection_view_command_v1": ownership["command"],
        "expand_view_tensor_v1": ownership["rankn_expand225_tensor"],
        "expand_view_backward_v1": ownership["shape_previous_partial_apply_node"],
        "expand_view_command_v1": ownership["command"],
    }
    placements.update({name: "scan3920v1_07" for name in ADDED if name.startswith("expand_view_") and name not in placements})
    bodies = {name: body for _, _, parsed in unit_rows for name, body in parsed["definitions"].items()}
    bodies.update(definitions)
    affected = set(placements.values()) | {ownership[name] for name in replacements}
    new_manifest = json.loads(encode(old_manifest))
    new_manifest.pop("expected_native_sha256", None)
    new_manifest["name"] += "-view-grad-version-v1"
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
        local.update({name: definitions[name] for name, destination in placements.items() if destination == unit})
        needed = {target.decode() for body in local.values() for target in builder.CALL.findall(body)} - set(local)
        headers = []
        for name in sorted(needed):
            match = builder.HEADER.match(bodies[name])
            require(match is not None, "missing function signature: " + name)
            headers.append(b"fn " + match[1] + b"(" + match[2] + b") -> (" + match[3]
                           + b") effects(" + match[4] + b") external()\n")
        exports = sorted(set(parsed["exports"]) | {name for name, destination in placements.items() if destination == unit})
        raw = old_raw.split(b"\n", 1)[0] + b"\nexports(" + ",".join(exports).encode() + b")\n"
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
    require(summary["functions"] == 3875 and len(new_manifest["units"]) == 31,
            "complete runtime composition differs")
    for path, raw in snapshots.items():
        require(path.read_bytes() == raw, "input changed: " + str(path))
    report = {
        "schema": "heptatorch.view-grad-version-source.v1",
        "status": "PASS_SOURCE_COMPOSITION",
        "parent_source_sha256": PARENT_SOURCE,
        "source_sha256": sha(runtime),
        "manifest_sha256": sha(encode(new_manifest)),
        "replaced_functions": list(replacements),
        "added_functions": list(ADDED),
        "preserved_parent_functions": len(preserved),
        "placements": placements,
        "changed_units": sorted(affected),
        "limits": builder.LIMITS,
        "summary": summary,
        "native_build_executed": False,
        "native_numerical_validation_executed": False,
        "default_runtime_changed": False,
        "full_pytorch_rewrite_complete": False,
    }
    (output / "source-report.json").write_bytes(encode(report))
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "changed_units")}, sort_keys=True))


if __name__ == "__main__":
    main()
