#!/usr/bin/env python3
"""Compose native strided F32 square while preserving its ordered derivative."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CHANGED = {"opt_in_square_f32", "opt_in_square_f32_backward"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load_parent():
    path = HERE.parent / "opt_in_unary_strided/project.py"
    spec = importlib.util.spec_from_file_location("square_strided_parent", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def apply_extension(parent):
    """Apply checked HIA bodies to an independently composed common image."""
    utility = load_parent()
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    if set(contract["parent_function_sha256"]) != CHANGED:
        raise ValueError("square predecessor inventory differs")
    for name, digest in contract["unchanged_dependencies_sha256"].items():
        if sha(utility.body(parent, name)) != digest:
            raise ValueError("square dependency differs: " + name)
    result, replacements = parent, []
    for name in sorted(CHANGED):
        old = utility.body(parent, name)
        new = (HERE / (name + ".hepta")).read_bytes()
        if sha(old) != contract["parent_function_sha256"][name]:
            raise ValueError("square predecessor body differs: " + name)
        if sha(new) != contract["native_function_sha256"][name]:
            raise ValueError("square native body differs: " + name)
        if utility.body(new, name) != new or result.count(old) != 1:
            raise ValueError("ambiguous square source replacement")
        result = result.replace(old, new, 1)
        replacements.append((old, new))
    inverse = result
    for old, new in replacements:
        if inverse.count(new) != 1:
            raise ValueError("ambiguous square inverse")
        inverse = inverse.replace(new, old, 1)
    if inverse != parent:
        raise ValueError("square full-source inverse differs")
    helper = (HERE / "gradient_word.hepta").read_bytes()
    if sha(helper) != contract["gradient_word_sha256"]:
        raise ValueError("square gradient word helper differs")
    if set(utility.bodies(helper)) & set(utility.bodies(result)):
        raise ValueError("square gradient helper already exists")
    path = HERE.parent / "native_gradient_layout/project.py"
    spec = importlib.util.spec_from_file_location("square_gradient_layout", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.apply_extension(result + helper)


def project(parent):
    return apply_extension(load_parent().project(parent))


def verify(parent, candidate):
    utility = load_parent()
    previous = utility.project(parent)
    if apply_extension(previous) != candidate:
        raise ValueError("candidate differs from the complete strided-square composition")
    before, after = utility.bodies(previous), utility.bodies(candidate)
    if not before.keys() <= after.keys():
        raise ValueError("native function inventory lost a parent function")
    if {name for name in before if before[name] != after[name]} != CHANGED:
        raise ValueError("unrelated native square function changed")
    return {
        "schema": "heptatorch.strided-square-source.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
        "parent_sha256": sha(parent), "unary_parent_sha256": sha(previous),
        "source_sha256": sha(candidate), "functions": len(after),
        "changed_functions": sorted(CHANGED), "unchanged_functions": len(before) - len(CHANGED),
        "added_functions": sorted(after.keys() - before.keys()),
        "whole_source_inverse_verified": True,
        "wire_operation": 16, "graph_operation": 51,
        "dtype": "F32", "rank": [0, 4], "derivative_order": 1,
        "finite_ordered_gradient_word_and_saved_input_unchanged": True,
        "dual_nan_priority_follows_incoming_and_output_iteration_layout": True,
        "native_stride_aware_loads_and_stores": True,
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }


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
               "--runtime", str(aggregate), "--name", "native-f32-square-strided",
               "--prefix", "squarestrided", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
