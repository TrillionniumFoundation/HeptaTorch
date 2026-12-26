#!/usr/bin/env python3
"""Use the native dtype-width table when auditing live Tensor descriptors."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE = "tools/current_runtime/source/"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read_tree(root, pins):
    require(root.is_dir() and not any(p.is_symlink() for p in (root, *root.parents)),
            "regular assembly directory required")
    paths = list(root.rglob("*"))
    require(not any(p.is_symlink() for p in paths), "symlink assembly member")
    require({p.relative_to(root).as_posix() for p in paths if p.is_file()} == set(pins),
            "complete assembly membership differs")
    files = {}
    for name, pin in pins.items():
        path = Path(name)
        require(not path.is_absolute() and ".." not in path.parts
                and path.as_posix() == name, "normalized member required")
        raw = (root / path).read_bytes()
        require(identity(raw) == pin, "assembly member changed: " + name)
        files[name] = raw
    return files


def transform_source(files, builder):
    spec = json.loads((ROOT / "SPEC.json").read_bytes())
    name = spec["function"]
    unit = SOURCE + "units/" + spec["owner"] + ".hepta"
    runtime = SOURCE + "runtime.hepta"
    old_unit = builder.parse_source(files[unit], unit=True)
    old_runtime = builder.parse_source(files[runtime])
    before = old_unit["definitions"][name]
    after = (ROOT / "native" / (name + ".hepta")).read_bytes()
    require(identity(before) == spec["before"] and identity(after) == spec["after"],
            "fixed complete function preimage/replacement required")
    require(old_runtime["definitions"][name] == before, "runtime/unit preimages differ")
    old_fragment, new_fragment = (spec[k].encode() for k in ("before_fragment", "after_fragment"))
    require(before.count(old_fragment) == after.count(new_fragment) == 1
            and before.replace(old_fragment, new_fragment, 1) == after
            and after.replace(new_fragment, old_fragment, 1) == before,
            "only the dtype admission predicate may change")
    changed = dict(files)
    for path in (unit, runtime):
        require(files[path].count(before) == 1, "unique complete function required")
        changed[path] = files[path].replace(before, after, 1)
        require(changed[path].replace(after, before, 1) == files[path], "full source inverse failed")
    new_unit = builder.parse_source(changed[unit], unit=True)
    new_runtime = builder.parse_source(changed[runtime])
    for field in ("imports", "exports", "signatures"):
        require(old_unit[field] == new_unit[field], "unit ABI changed: " + field)
    for field in ("functions", "blocks"):
        require(old_runtime[field] == new_runtime[field], "unexpected source count change")
    require(new_runtime["instructions"] == old_runtime["instructions"] + spec["instruction_delta"],
            "unexpected instruction count")
    require({n for n in old_runtime["definitions"]
             if old_runtime["definitions"][n] != new_runtime["definitions"].get(n)} == {name},
            "another function changed")
    manifest_path = SOURCE + "manifest.json"
    manifest = json.loads(files[manifest_path])
    manifest["name"] += "_live_dtype_audit_r47_v1"
    manifest["runtime"].update(sha256=identity(changed[runtime])["sha256"],
                               **{k: new_runtime[k] for k in ("functions", "blocks", "instructions")})
    for row in manifest["units"]:
        row["sha256"] = identity(changed[SOURCE + row["path"]])["sha256"]
    changed[manifest_path] = encoded(manifest)
    return changed, spec


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    base, output = args.base_assembly.absolute(), args.output.absolute()
    require(not any(p.is_symlink() for p in (output, *output.parents)) and not output.exists(),
            "fresh output directory required")
    require(not output.is_relative_to(base) and not base.is_relative_to(output),
            "assembly input and output must be disjoint")
    index = json.loads((base / "ASSEMBLED_FILES.json").read_bytes())
    groups = {"source82": "source82", "client14": "client14"}
    if "canonical_client14" in index:
        groups["canonical_client14"] = "canonical-client14"
    before = {key: read_tree(base / directory, index[key]) for key, directory in groups.items()}
    builder_path = base / "source82/tools/current_runtime/build.py"
    require(identity(before["source82"]["tools/current_runtime/build.py"])["sha256"] ==
            "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46",
            "original complete typed builder required")
    loader = importlib.util.spec_from_file_location("original_current96_builder", builder_path)
    builder = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(builder)
    source, spec = transform_source(before["source82"], builder)
    after = dict(before, source82=source)
    output.mkdir(parents=True)
    pins = {}
    for key, directory in groups.items():
        pins[key] = {}
        for name, raw in after[key].items():
            path = output / directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            pins[key][name] = identity(raw)

    def bind(path, digest):
        raw = path.read_bytes()
        require(identity(raw)["sha256"] == digest, "source changed during typed validation")
        return raw

    builder.check_sources(json.loads(source[SOURCE + "manifest.json"]),
                          output / "source82" / SOURCE, bind)
    report = {
        "schema": "heptatorch.current96.live-dtype-audit.assembly.v1",
        "status": "PASS_LIVE_DTYPE_AUDIT_SOURCE_ASSEMBLY",
        "changed_hia_functions": [spec["function"]],
        "changed_source_files": [name for name in source if source[name] != before["source82"][name]],
        "source_files": len(source), "clients_unchanged": True,
        "complete_function_inverse": True, "complete_source_inverse": True,
        "original_limits": builder.LIMITS, "instruction_delta": 1,
        "compiler_executed": False, "native_executed": False,
        "full_pytorch_qualification": False,
    }
    (output / "ASSEMBLED_FILES.json").write_bytes(encoded(pins))
    (output / "REPORT.json").write_bytes(encoded(report))
    for key, directory in groups.items():
        require(read_tree(base / directory, index[key]) == before[key], "parent changed during assembly")
        require(read_tree(output / directory, pins[key]) == after[key], "output changed during assembly")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
