#!/usr/bin/env python3
"""Compose native Half direct views, square and reciprocal at exact source identities."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
CHANGED = {"native_half_square", "native_half_reciprocal"}
DEPENDENCIES = {
    "dist_probability_stride", "divf", "dptr", "dtype_width", "getw",
    "half_mul_cast", "half_mul_inner_extent", "half_mul_nan_word", "half_mul_to_f32",
    "half_narrow_bf16", "half_widen_bf16", "integer_as_f32", "integer_i64_to_f32",
    "integer_i64_to_f64", "integer_pointwise_layout", "mulf",
    "native_float_empty_byte_offset_live", "native_half_empty_byte_offset_live",
    "native_half_reciprocal_word", "native_half_square_word", "object_address",
    "packf", "public_f64_empty_strided_view", "shrjam", "so_data_base",
    "so_tensor_live", "so_uget", "taddr", "tensor_dtype", "terror", "tget",
    "to_command", "to_strided_view", "typed_descriptor", "typed_store", "valid",
    "widen32", "widen_f16", "wrapped_f64_to_f32",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def load(relative):
    path = RUNTIME / relative
    spec = importlib.util.spec_from_file_location("half_view_arithmetic_" + relative.replace("/", "_"), path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def bodies(raw):
    result = {}
    for match in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw):
        name = match[1].decode()
        need(name not in result, "duplicate HIA function: " + name)
        result[name] = raw[match.start():raw.index(b"\nend\n", match.start()) + 5]
    return result


def contract():
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    for relative, digest in contract["inputs"].items():
        need(sha((RUNTIME / relative).read_bytes()) == digest, "composition input changed: " + relative)
    need(set(contract["original_functions"]) == CHANGED, "incorrect replacement inventory")
    need(set(contract["kernel_files"]) == {name + ".hepta" for name in CHANGED},
         "incorrect native file inventory")
    need(set(contract["native_dependencies"]) == DEPENDENCIES, "incorrect dependency inventory")
    return contract


def unfixed(parent):
    """Reproduce the recorded predecessor without silently applying the repair."""
    need(sha(parent) == PARENT, "exact fixed858 source required")
    contract()
    views = load("opt_in_half_strided_view/project.py").project(parent)
    squared = load("opt_in_half_square/project.py").apply_extension(views)
    return load("opt_in_half_reciprocal/project.py").apply_extension(squared)


def apply_extension(parent):
    """Repair only the two unary iterator extents on admitted direct Half views."""
    specification = contract()
    before = bodies(parent)
    for name, digest in specification["native_dependencies"].items():
        need(name in before and sha(before[name]) == digest,
             "Half view arithmetic dependency differs: " + name)
    original_call = b'  inner:u64 = call(sv,yv,xv,xv,zerov) {"function":"half_mul_inner_extent"}\n'
    repaired_call = b'  inner:u64 = call(sv,yv,xv,yv,zerov) {"function":"half_mul_inner_extent"}\n'
    candidate, replacements = parent, []
    for name in sorted(CHANGED):
        old = before.get(name, b"")
        need(sha(old) == specification["original_functions"][name],
             "Half view arithmetic predecessor differs: " + name)
        new = (HERE / (name + ".hepta")).read_bytes()
        need(sha(new) == specification["kernel_files"][name + ".hepta"],
             "Half view arithmetic replacement differs: " + name)
        need(bodies(new) == {name: new}, "replacement must be exactly one native function")
        need(old.count(original_call) == 1 and new == old.replace(original_call, repaired_call, 1),
             "repair must change only the unary iterator operand: " + name)
        need(candidate.count(old) == 1, "ambiguous native replacement")
        candidate = candidate.replace(old, new, 1)
        replacements.append((old, new))
    after = bodies(candidate)
    need(after.keys() == before.keys(), "unexpected native inventory change")
    need({name for name in before if before[name] != after[name]} == CHANGED,
         "unrelated native function changed")
    inverse = candidate
    for old, new in replacements:
        need(inverse.count(new) == 1, "ambiguous source inverse")
        inverse = inverse.replace(new, old, 1)
    need(inverse == parent, "complete source inverse failed")
    return candidate


def project(parent):
    return apply_extension(unfixed(parent))


def verify(parent, candidate):
    expected = project(parent)
    need(candidate == expected, "complete Half view arithmetic source differs")
    need(len(bodies(candidate)) == 869, "unexpected composition function inventory")
    return {"schema": "heptatorch.half-view-arithmetic-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_sha256": sha(parent),
            "source_sha256": sha(candidate), "functions": 869,
            "components": ["empty-f32-view", "half-strided-view", "half-square", "half-reciprocal"],
            "changed_functions": sorted(CHANGED), "whole_source_inverse_verified": True,
            "whole_source_projection_checked": True, "native_execution_performed": False,
            "canonical_credit": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    need(not sys.flags.optimize, "Python optimization is not admitted")
    parent = args.parent_source.read_bytes()
    source = project(parent)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    report = verify(parent, source)
    (args.output / "projection.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-half-view-arithmetic",
               "--prefix", "halfviewarith", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
