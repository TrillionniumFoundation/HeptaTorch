#!/usr/bin/env python3
"""Compose exact non-last-axis log-softmax VJPs into the complete HIA source."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import types

PARENT_SOURCE = "727cb1b5bc0447a77dec3b7ac353779956ca76d21918a3113dd37530d79d97d5"
PARENT_MANIFEST = "1e8fc8fb47057ac5947847a152c6d1f75b4fa9a615bf1f445d5dd6ee64e4860f"
PARENT_BUILDER = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
REPLACED = ("classndlog3613_backward_exp", "classndlog3613_backward_value")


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
        require(path not in snapshots or snapshots[path] == raw, "input changed during composition")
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
            "the complete binary64 SGD parent is required")
    old_definitions = builder.parse_source(old_runtime)["definitions"]
    definitions = dict(old_definitions)
    functions = Path(__file__).resolve().parent / "functions"
    for name in REPLACED:
        raw = bind(functions / (name + ".hepta"))
        parsed = builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 softmax_axis_delta\n" + raw)
        require(list(parsed["definitions"]) == [name] and name in definitions,
                "unexpected replacement function")
        before, after = builder.HEADER.match(definitions[name]), builder.HEADER.match(raw)
        require(before is not None and after is not None and before.groups() == after.groups(),
                "public function signature changed")
        definitions[name] = raw
    runtime = old_runtime.split(b"\n", 1)[0] + b"\n" + b"".join(definitions.values())
    parsed_runtime = builder.parse_source(runtime)
    preserved = [name for name in old_definitions if definitions[name] == old_definitions[name]]
    require(len(preserved) == 3858 and len(definitions) == 3860,
            "unexpected whole-function modification")
    by_unit = {entry["name"]: (entry, raw, parsed) for entry, raw, parsed in unit_rows}
    ownership = {name: unit for unit, (_, _, parsed) in by_unit.items()
                 for name in parsed["definitions"]}
    affected = {ownership[name] for name in REPLACED}
    bodies = {name: body for _, _, parsed in unit_rows for name, body in parsed["definitions"].items()}
    bodies.update(definitions)
    manifest = json.loads(encode(old_manifest))
    manifest.pop("expected_native_sha256", None)
    manifest["name"] += "-softmax-axis-backward-v1"
    manifest["runtime"] = {"path": "runtime.hepta", "sha256": sha(runtime),
                           **{key: parsed_runtime[key] for key in ("functions", "blocks", "instructions")}}
    generated = {}
    for entry in manifest["units"]:
        if entry["name"] not in affected:
            continue
        _, old_raw, parsed = by_unit[entry["name"]]
        local = {name: definitions.get(name, body) for name, body in parsed["definitions"].items()}
        needed = {target.decode() for body in local.values() for target in builder.CALL.findall(body)} - set(local)
        headers = []
        for name in sorted(needed):
            match = builder.HEADER.match(bodies[name])
            require(match is not None, "missing function signature: " + name)
            headers.append(b"fn " + match[1] + b"(" + match[2] + b") -> (" + match[3]
                           + b") effects(" + match[4] + b") external()\n")
        raw = old_raw.split(b"\n", 1)[0] + b"\nexports(" + ",".join(sorted(parsed["exports"])).encode() + b")\n"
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
    (destination / "manifest.json").write_bytes(encode(manifest))
    _, _, summary = builder.check_sources(manifest, destination, builder.read_file)
    require(summary["functions"] == 3860 and len(manifest["units"]) == 31,
            "complete runtime composition differs")
    for path, raw in snapshots.items():
        require(path.read_bytes() == raw, "input changed: " + str(path))
    report = {
        "schema": "heptatorch.softmax-axis-backward-source.v1",
        "status": "PASS_SOURCE_COMPOSITION",
        "parent_source_sha256": PARENT_SOURCE,
        "source_sha256": sha(runtime),
        "manifest_sha256": sha(encode(manifest)),
        "replaced_functions": list(REPLACED),
        "added_functions": [],
        "preserved_parent_functions": len(preserved),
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
