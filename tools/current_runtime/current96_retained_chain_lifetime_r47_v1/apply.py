#!/usr/bin/env python3
"""Preserve native retained rows when inline chained views lose public handles.

Changes five HIA functions on a complete direct-rank-transition assembly.
Both clients remain byte-identical; no tensor computation runs in Python.
"""
import argparse
import hashlib
import json
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parent
SOURCE = "tools/current_runtime/source/"
BUILDER_SHA256 = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def read_tree(root, expected):
    require(root.is_dir() and not any(p.is_symlink() for p in (root, *root.parents)),
            "regular assembly directory required")
    paths = list(root.rglob("*"))
    require(not any(path.is_symlink() for path in paths), "symlink assembly member")
    require({path.relative_to(root).as_posix() for path in paths if path.is_file()}
            == set(expected), "complete assembly membership differs")
    result = {}
    for name, pin in expected.items():
        path = Path(name)
        require(not path.is_absolute() and ".." not in path.parts
                and path.as_posix() == name, "normalized assembly member required")
        raw = (root / path).read_bytes()
        require(identity(raw) == pin, "assembly member differs: " + name)
        result[name] = raw
    return result


def transform_source(files, builder):
    spec = json.loads((ROOT / "SPEC.json").read_bytes())
    runtime_path = SOURCE + "runtime.hepta"
    manifest_path = SOURCE + "manifest.json"
    original = builder.parse_source(files[runtime_path])
    for name, pin in spec["dependencies"].items():
        require(identity(original["definitions"][name]) == pin,
                "required direct-rank-transition dependency differs: " + name)
    changed, replacements = dict(files), {}
    owners = set()
    for name, row in spec["functions"].items():
        owner = SOURCE + "units/" + row["owner"] + ".hepta"
        before = original["definitions"][name]
        after = (ROOT / "native" / (name + ".hepta")).read_bytes()
        require(identity(before) == row["before"] and identity(after) == row["after"],
                "fixed complete function preimage/replacement required: " + name)
        require(builder.parse_source(files[owner], unit=True)["definitions"][name] == before,
                "runtime and owner disagree: " + name)
        for path in (runtime_path, owner):
            require(changed[path].count(before) == 1, "unique complete function required")
            changed[path] = changed[path].replace(before, after, 1)
        owners.add(owner)
        replacements[name] = (before, after, owner)
    modified = builder.parse_source(changed[runtime_path])
    require(original["signatures"] == modified["signatures"], "runtime ABI changed")
    require({name for name in original["definitions"]
             if original["definitions"][name] != modified["definitions"].get(name)}
            == set(spec["functions"]), "unexpected runtime function change")
    for owner in owners:
        before, after = (builder.parse_source(tree[owner], unit=True) for tree in (files, changed))
        for field in ("imports", "exports", "signatures"):
            require(before[field] == after[field], "owning unit ABI changed: " + owner)
    inverse = dict(changed)
    for before, after, owner in replacements.values():
        for path in (runtime_path, owner):
            require(inverse[path].count(after) == 1, "unique complete inverse required")
            inverse[path] = inverse[path].replace(after, before, 1)
    require(inverse == files, "complete source inverse differs")
    manifest = json.loads(files[manifest_path])
    manifest["name"] += "_retained_chain_lifetime_r47_v1"
    manifest["runtime"].update(sha256=identity(changed[runtime_path])["sha256"],
                               **{key: modified[key] for key in ("functions", "blocks", "instructions")})
    for row in manifest["units"]:
        row["sha256"] = identity(changed[SOURCE + row["path"]])["sha256"]
    changed[manifest_path] = encoded(manifest)
    return changed, spec, {key: modified[key] - original[key]
                           for key in ("functions", "blocks", "instructions")}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    base, output = args.base_assembly.absolute(), args.output.absolute()
    require(not output.exists() and not any(path.is_symlink() for path in (output, *output.parents)),
            "new regular output directory required")
    require(not output.is_relative_to(base) and not base.is_relative_to(output),
            "input and output must be disjoint")
    index = json.loads((base / "ASSEMBLED_FILES.json").read_bytes())
    groups = {"source82": "source82", "client14": "client14",
              "canonical_client14": "canonical-client14"}
    before = {name: read_tree(base / path, index[name]) for name, path in groups.items()}
    require([len(before[name]) for name in groups] == [82, 14, 14],
            "complete source82 and both client14 trees required")
    builder_raw = before["source82"]["tools/current_runtime/build.py"]
    require(identity(builder_raw)["sha256"] == BUILDER_SHA256,
            "original complete typed builder required")
    builder = types.ModuleType("fixed_current96_builder")
    builder.__file__ = str(base / "source82/tools/current_runtime/build.py")
    exec(compile(builder_raw, builder.__file__, "exec"), builder.__dict__)
    source, spec, delta = transform_source(before["source82"], builder)
    after = {name: dict(files) for name, files in before.items()}
    after["source82"] = source
    output.mkdir(parents=True)
    pins = {}
    for name, directory in groups.items():
        pins[name] = {}
        for relative, raw in after[name].items():
            path = output / directory / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            pins[name][relative] = identity(raw)

    def bind(path, expected):
        raw = path.read_bytes()
        require(identity(raw)["sha256"] == expected, "source changed during typed check")
        return raw

    _, _, checked = builder.check_sources(json.loads(source[SOURCE + "manifest.json"]),
                                           output / "source82" / SOURCE, bind)
    report = {"schema": "heptatorch.current96.retained-chain-lifetime.assembly.r47.v1",
              "status": "PASS_RETAINED_CHAIN_LIFETIME_SOURCE_ASSEMBLY",
              "changed_hia_functions": sorted(spec["functions"]),
              "dependencies": spec["dependencies"], "count_delta": delta,
              "source_files": 82, "client_files_changed": 0, "clients_unchanged": True,
              "complete_source_inverse": True, "complete_client_inverse": True,
              "original_limits": builder.LIMITS,
              "functions": checked["functions"], "units": checked["units_planned"],
              "compiler_executed": False, "native_executed": False,
              "full_PyTorch_qualification": False}
    (output / "ASSEMBLED_FILES.json").write_bytes(encoded(pins))
    (output / "REPORT.json").write_bytes(encoded(report))
    for name, directory in groups.items():
        require(read_tree(base / directory, index[name]) == before[name], "parent changed during assembly")
        require(read_tree(output / directory, pins[name]) == after[name], "output readback differs")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
