#!/usr/bin/env python3
"""Admit native F32 empty views without allocating their unused storage span."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FUNCTIONS = {"to_strided_view", "so_tensor_live", "public_f64_empty_strided_view"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def parent_project():
    path = HERE.parent / "opt_in_unary_strided/project.py"
    spec = importlib.util.spec_from_file_location("empty_view_parent", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def apply_extension(parent):
    utility = parent_project()
    pins = json.loads((HERE / "source-contract.json").read_bytes())
    if set(pins["parent_function_sha256"]) != FUNCTIONS or set(pins["native_function_sha256"]) != FUNCTIONS:
        raise ValueError("empty-view function inventory differs")
    for name, digest in pins["unchanged_dependencies_sha256"].items():
        if sha(utility.body(parent, name)) != digest:
            raise ValueError("empty-view native dependency differs: " + name)
    result, replacements = parent, []
    for name in sorted(FUNCTIONS):
        old = utility.body(parent, name)
        new = (HERE / (name + ".hepta")).read_bytes()
        if sha(old) != pins["parent_function_sha256"][name] or sha(new) != pins["native_function_sha256"][name]:
            raise ValueError("empty-view predecessor or replacement differs: " + name)
        if utility.body(new, name) != new or result.count(old) != 1:
            raise ValueError("ambiguous native empty-view replacement")
        result = result.replace(old, new, 1)
        replacements.append((old, new))
    inverse = result
    for old, new in replacements:
        if inverse.count(new) != 1:
            raise ValueError("ambiguous empty-view inverse")
        inverse = inverse.replace(new, old, 1)
    if inverse != parent:
        raise ValueError("empty-view whole-source inverse differs")
    for name, digest in pins["added_sources_sha256"].items():
        raw = (HERE / name).read_bytes()
        if sha(raw) != digest or utility.bodies(raw).keys() & utility.bodies(result).keys():
            raise ValueError("empty-view ownership helper differs or collides")
        result += raw
    return result


def project(parent):
    return apply_extension(parent_project().project(parent))


def verify(parent, candidate):
    utility = parent_project()
    previous = utility.project(parent)
    if candidate != apply_extension(previous):
        raise ValueError("candidate differs from the complete empty-view projection")
    before, after = utility.bodies(previous), utility.bodies(candidate)
    if not before.keys() <= after.keys() or {n for n in before if before[n] != after[n]} != FUNCTIONS:
        raise ValueError("empty-view function inventory or unrelated source changed")
    return {"schema": "heptatorch.empty-f32-view-projection.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "parent_sha256": sha(parent), "source_sha256": sha(candidate), "functions": len(after),
            "changed_functions": sorted(FUNCTIONS), "unchanged_functions": len(before) - len(FUNCTIONS),
            "added_functions": sorted(after.keys() - before.keys()),
            "whole_source_inverse_verified": True, "wire_operation": 111,
            "reuses_pinned_empty_constructor_and_alias_ownership": True,
            "native_executed": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parent = args.parent_source.read_bytes()
    source = project(parent)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(verify(parent, source), indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-empty-f32-view", "--prefix", "emptyf32view",
               "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
