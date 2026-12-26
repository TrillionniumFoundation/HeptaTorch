#!/usr/bin/env python3
"""Extend only native opcode159 storage permutations for dtype9..13."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
PREFIX = "tools/current_runtime/source/"

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()

def function(raw, name):
    matches = list(re.finditer(rb"^fn " + re.escape(name.encode()) + rb"\([^\n]* entry\([^\n]*\n.*?^end\n", raw, re.M | re.S))
    if len(matches) != 1:
        raise ValueError("one whole native function required: " + name)
    return matches[0].group()

def instructions(raw):
    return sum(bool(re.match(rb"  [^\s].* = ", line)) for line in raw.splitlines())

def transform_source(files):
    spec = json.loads((ROOT / "SPEC.json").read_bytes())
    name = spec["function"]
    before = (ROOT / "native_before" / (name + ".hepta")).read_bytes()
    after = (ROOT / "native" / (name + ".hepta")).read_bytes()
    if pin(before)["sha256"] != spec["before_sha256"] or pin(after)["sha256"] != spec["after_sha256"]:
        raise ValueError("whole function pins differ")
    unit, runtime = PREFIX + "units/" + spec["owner"] + ".hepta", PREFIX + "runtime.hepta"
    result = dict(files)
    for path in (unit, runtime):
        if function(files[path], name) != before or files[path].count(before) != 1:
            raise ValueError("whole function preimage differs: " + path)
        result[path] = files[path].replace(before, after, 1)
        if result[path].replace(after, before, 1) != files[path]:
            raise ValueError("complete function inverse failed")
    for dependency, digest in spec["dependency_sha256"].items():
        if pin(function(files[runtime], dependency))["sha256"] != digest:
            raise ValueError("scoped root-validation dependency changed: " + dependency)
    if len(re.findall(rb"^fn ", result[unit], re.M)) != 256:
        raise ValueError("owning unit must preserve its 256 declarations")
    manifest_path = PREFIX + "manifest.json"
    manifest = json.loads(files[manifest_path])
    manifest["name"] += "_storage_permute_r47_v1"
    manifest["runtime"]["instructions"] += instructions(after) - instructions(before)
    manifest["runtime"]["blocks"] += after.count(b"\nblock ") - before.count(b"\nblock ")
    manifest["runtime"]["sha256"] = pin(result[runtime])["sha256"]
    for row in manifest["units"]:
        row["sha256"] = pin(result[PREFIX + row["path"]])["sha256"]
    result[manifest_path] = encoded(manifest)
    return result

def read_tree(root, entries):
    if {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()} != set(entries):
        raise ValueError("complete input membership differs: " + str(root))
    result = {}
    for name, expected in entries.items():
        path = root / name
        if Path(name).is_absolute() or ".." in Path(name).parts or any(p.is_symlink() for p in (path, *path.parents)):
            raise ValueError("normalized nonsymlink input required")
        raw = path.read_bytes()
        if pin(raw) != {k: expected[k] for k in ("bytes", "sha256")}:
            raise ValueError("complete input identity differs: " + name)
        result[name] = raw
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base, output = args.base_assembly.resolve(strict=True), args.output.resolve()
    if output.exists() or base in output.parents or output in base.parents:
        raise ValueError("a new disjoint output directory is required")
    index = json.loads((base / "ASSEMBLED_FILES.json").read_bytes())
    groups = {"source82": "source82", "client14": "client14", "canonical-client14": "canonical_client14"}
    before = {name: read_tree(base / name, index[key]) for name, key in groups.items()}
    after = dict(before)
    after["source82"] = transform_source(before["source82"])
    result_index = {}
    for name, files in after.items():
        result_index[groups[name]] = {}
        for relative, raw in files.items():
            path = output / name / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            result_index[groups[name]][relative] = pin(raw)
    report = dict(schema="heptatorch.current96.storage-permute.assembly.r47.v1",
        status="PASS_STORAGE_PERMUTE_SOURCE_ASSEMBLY", base=str(base),
        changed_function="rankn_views_tensor", new_unit_external=None, existing_root_validation_import="to_view_refresh",
        source_changes=[name for name in after["source82"] if after["source82"][name] != before["source82"][name]],
        both_client14_unchanged=True, numeric_shared_admission_unchanged=True,
        native_executed=False, torch_executed=False, full_pytorch_qualification=False)
    (output / "ASSEMBLED_FILES.json").write_bytes(encoded(result_index))
    (output / "REPORT.json").write_bytes(encoded(report))
    print(json.dumps(report, sort_keys=True))

if __name__ == "__main__":
    main()
