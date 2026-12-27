#!/usr/bin/env python3
"""Compose public cast autograd and native int64 dispatch from the exact r47 tree."""

import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
GROUPS = {"source82": "source82", "client14": "client14",
          "canonical_client14": "canonical-client14"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def tree(root, expected):
    require(root.is_dir() and not any(p.is_symlink() for p in (root, *root.parents)),
            "regular complete source/client tree required")
    members = list(root.rglob("*"))
    require(not any(p.is_symlink() for p in members), "symlink in source/client tree")
    require({p.relative_to(root).as_posix() for p in members if p.is_file()} == set(expected),
            "complete source/client membership mismatch")
    result = {}
    for name, identity in expected.items():
        require(not Path(name).is_absolute() and ".." not in Path(name).parts,
                "relative member required")
        raw = (root / name).read_bytes()
        require(pin(raw) == identity, "complete source/client identity: " + name)
        result[name] = raw
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    package = Path(__file__).resolve().parent
    repository = package.parents[2]
    spec_raw = (package / "SPEC.json").read_bytes()
    spec = json.loads(spec_raw)
    require(spec["schema"] == "heptatorch.cast-int64.source-composition.r48.v1", "schema")
    base, output = args.base_assembly.absolute(), args.output.absolute()
    require(not output.exists() and not any(p.is_symlink() for p in (output, *output.parents)),
            "fresh nonsymlink output required")
    require(base not in output.parents and output not in base.parents and base != output,
            "disjoint input/output required")
    require([len(spec["before"][key]) for key in GROUPS] == [82, 14, 14]
            and [len(spec["after"][key]) for key in GROUPS] == [82, 14, 14],
            "complete independent before/after populations required")
    dependencies = {}
    for name, identity in spec["dependencies"].items():
        require(not Path(name).is_absolute() and ".." not in Path(name).parts,
                "relative dependency required")
        path = repository / name
        require(not any(p.is_symlink() for p in (path, *path.parents)), "regular dependency")
        raw = path.read_bytes()
        require(pin(raw) == identity, "pinned composition dependency: " + name)
        dependencies[name] = raw
    cast_entry = repository / "tools/current_runtime/current96_public_cast_autograd_r48_v1/apply.py"
    cast_spec = json.loads(dependencies[
        "tools/current_runtime/current96_public_cast_autograd_r48_v1/SPEC.json"])
    require(cast_spec["before"] == spec["before"]
            and cast_spec["after"]["source82"] == spec["after"]["source82"]
            and cast_spec["native_after"] == spec["native_after"]
            and cast_spec["counts_after"] == spec["counts_after"]
            and cast_spec["limits"] == spec["limits"],
            "native cast identity preserved by client composition")
    original = {key: tree(base / directory, spec["before"][key])
                for key, directory in GROUPS.items()}
    module_path = repository / "tools/current_runtime/current96_int64_rankn_client_r48_v1/apply.py"
    loader = importlib.util.spec_from_file_location("pinned_int64_rankn_transform", module_path)
    module = importlib.util.module_from_spec(loader)
    exec(compile(dependencies[str(module_path.relative_to(repository))], str(module_path), "exec"),
         module.__dict__)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cast-int64-stage-", dir=output.parent) as temporary:
        stage = Path(temporary) / "cast"
        process = subprocess.run([sys.executable, "-I", "-S", "-B", str(cast_entry),
                                  "--base-assembly", str(base), "--output", str(stage)],
                                 capture_output=True, text=True, check=False)
        require(process.returncode == 0, "pinned native cast stage failed: " + process.stderr)
        cast_record = json.loads((stage / "APPLIED.json").read_bytes())
        require(cast_record["status"] == "PASS_COMPLETE_82_PLUS_TWO14_SOURCE_ASSEMBLY_ONLY",
                "cast source assembly success required")
        after = {key: tree(stage / directory, cast_spec["after"][key])
                 for key, directory in GROUPS.items()}
        for key in ("client14", "canonical_client14"):
            for name, transform in (("heptatorch/_tensor.py", module.transform_tensor),
                                    ("heptatorch/_functional_binary.py", module.transform_functional)):
                after[key][name] = transform(after[key][name])
                ast.parse(after[key][name], name)
        require({key: {name: pin(raw) for name, raw in files.items()}
                 for key, files in after.items()} == spec["after"],
                "independently pinned complete composed output")
        output.mkdir()
        for key, directory in GROUPS.items():
            shutil.move(str(stage / directory), str(output / directory))
            for name, raw in after[key].items():
                path = output / directory / name
                if path.read_bytes() != raw:
                    path.write_bytes(raw)
            require(tree(output / directory, spec["after"][key]) == after[key],
                    "complete composed output readback")
    for key, directory in GROUPS.items():
        require(tree(base / directory, spec["before"][key]) == original[key],
                "original base remained unchanged")
    require((package / "SPEC.json").read_bytes() == spec_raw, "composition spec unchanged")
    for name, raw in dependencies.items():
        require((repository / name).read_bytes() == raw, "composition dependency unchanged")
    result = {
        "schema": "heptatorch.cast-int64.assembly.r48.v1", "status": "PASS_SOURCE_ASSEMBLY",
        "specification": pin(spec_raw), "source_files": 82, "client_files": 28,
        "counts": spec["counts_after"], "limits": spec["limits"],
        "expected_native": spec["native_after"], "dependencies": spec["dependencies"],
        "cast_native_functions_changed": 10, "cast_native_functions_added": 2,
        "int64_native_functions_changed": 0, "client_files_changed": 4,
        "native_executed": False, "compiler_executed": False,
        "full_PyTorch_qualification": False,
    }
    (output / "ASSEMBLED_FILES.json").write_bytes(encode(spec["after"]))
    (output / "CAST_APPLIED.json").write_bytes(encode(cast_record))
    (output / "REPORT.json").write_bytes(encode(result))
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
