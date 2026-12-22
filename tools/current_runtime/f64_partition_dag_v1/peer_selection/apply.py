#!/usr/bin/env python3
"""Compose logical F64 selection and root-release fixes on the complete peer R39 source."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import types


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
    home = Path(__file__).resolve().parent
    delta = json.loads((home / "delta.json").read_bytes())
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
    builder_raw = bind(builder_path, delta["parent_builder_sha256"])
    builder = types.ModuleType("fixed_parent_builder")
    builder.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), "exec"), builder.__dict__)
    old_manifest = json.loads(bind(source / "manifest.json", delta["parent_manifest_sha256"]))
    old_runtime, unit_rows, old_summary = builder.check_sources(old_manifest, source, bind)
    require(sha(old_runtime) == delta["parent_source_sha256"] and old_summary["functions"] == 3889,
            "the complete qualified peer R39 parent is required")
    old_definitions = builder.parse_source(old_runtime)["definitions"]
    definitions = dict(old_definitions)
    replaced, added = [], []
    for name, record in delta["functions"].items():
        raw = bind(home / "functions" / (name + ".hepta"), record["sha256"])
        parsed = builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 f64_partition_dag_delta\n" + raw)
        require(list(parsed["definitions"]) == [name], "unexpected delta function")
        if record["parent_sha256"] is None:
            require(name not in definitions, "added function already exists")
            added.append(name)
        else:
            require(sha(definitions[name]) == record["parent_sha256"], "parent body differs: " + name)
            replaced.append(name)
        definitions[name] = raw
    for name, expected in delta["moved_unchanged"].items():
        require(sha(old_definitions[name]) == expected and definitions[name] == old_definitions[name],
                "moved function body changed: " + name)
    runtime = old_runtime.split(b"\n", 1)[0] + b"\n" + b"".join(definitions.values())
    parsed_runtime = builder.parse_source(runtime)
    by_unit = {entry["name"]: (entry, raw, parsed) for entry, raw, parsed in unit_rows}
    ownership = {name: unit for unit, (_, _, parsed) in by_unit.items() for name in parsed["definitions"]}
    new_ownership = {**ownership, **delta["placements"]}
    bodies = {name: body for _, _, parsed in unit_rows for name, body in parsed["definitions"].items()}
    bodies.update(definitions)
    affected = {ownership[name] for name in replaced}
    for name, destination in delta["placements"].items():
        affected.add(destination)
        if name in ownership:
            affected.add(ownership[name])
    new_manifest = json.loads(encode(old_manifest))
    new_manifest.pop("expected_native_sha256", None)
    new_manifest["name"] += "-f64-logical-selection-v1"
    new_manifest["runtime"] = {"path": "runtime.hepta", "sha256": sha(runtime),
                               **{key: parsed_runtime[key] for key in ("functions", "blocks", "instructions")}}
    for name in delta["new_units"]:
        require(name not in by_unit, "new unit already exists")
        entry = {"name": name, "path": "units/" + name + ".hepta"}
        new_manifest["units"].insert(len(new_manifest["units"]) - 1, entry)
        header = next(iter(by_unit.values()))[1].split(b"\n", 1)[0]
        header = header.rsplit(b" ", 1)[0] + b" " + name.encode() + b"\n"
        by_unit[name] = (entry, header, {"definitions": {}})
    generated = {}
    for entry in new_manifest["units"]:
        unit = entry["name"]
        if unit not in affected:
            continue
        _, old_raw, parsed = by_unit[unit]
        local = {name: bodies[name] for name in parsed["definitions"] if new_ownership[name] == unit}
        local.update({name: bodies[name] for name, owner in new_ownership.items()
                      if owner == unit and name not in local})
        needed = {target.decode() for body in local.values() for target in builder.CALL.findall(body)} - set(local)
        headers = []
        for name in sorted(needed):
            match = builder.HEADER.match(bodies[name])
            require(match is not None, "missing function signature: " + name)
            headers.append(b"fn " + match[1] + b"(" + match[2] + b") -> (" + match[3]
                           + b") effects(" + match[4] + b") external()\n")
        raw = old_raw.split(b"\n", 1)[0] + b"\nexports(" + ",".join(sorted(local)).encode() + b")\n"
        raw += b"".join(headers) + b"".join(local.values())
        try:
            builder.parse_source(raw, unit=True)
        except ValueError as error:
            raise ValueError(unit + ": " + str(error)) from error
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
    require(summary["functions"] == 3901 and len(new_manifest["units"]) == 36,
            "complete runtime composition differs")
    for path, raw in snapshots.items():
        require(path.read_bytes() == raw, "input changed: " + str(path))
    report = {
        "schema": "heptatorch.f64-logical-selection-source.v1", "status": "PASS_SOURCE_COMPOSITION",
        "parent_source_sha256": delta["parent_source_sha256"], "source_sha256": sha(runtime),
        "manifest_sha256": sha(encode(new_manifest)), "replaced_functions": replaced,
        "added_functions": added, "moved_unchanged_functions": delta["moved_unchanged"],
        "preserved_parent_functions": sum(definitions[name] == body for name, body in old_definitions.items()),
        "placements": delta["placements"], "changed_units": sorted(affected), "limits": builder.LIMITS,
        "summary": summary, "native_build_executed": False, "native_numerical_validation_executed": False,
        "default_runtime_changed": False, "full_pytorch_rewrite_complete": False,
    }
    (output / "source-report.json").write_bytes(encode(report))
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "changed_units")}, sort_keys=True))


if __name__ == "__main__":
    main()
