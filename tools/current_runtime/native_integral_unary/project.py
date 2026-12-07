#!/usr/bin/env python3
"""Compose native Bool/I64 reciprocal into the complete 898-function image."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "bfee021ec49bd3032845f04cf5d89176160e9c7b38904bb9520b1b2fbaedbc23"
ADDED = {"integral_reciprocal_previous_unary", "native_integral_reciprocal", "native_integral_reciprocal_word"}
DEPENDENCIES = {"valid", "tensor_dtype", "dptr", "getw", "terror", "typed_descriptor",
                "dist_dense_layout", "is_contiguous", "incoming_contiguous_layout",
                "pointwise_channels_last", "pointwise_write_order", "tget", "taddr", "typed_store",
                "integer_i64_to_f32", "divf"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def bodies(raw):
    result = {}
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw, re.M):
        name = match[1].decode()
        need(name not in result, "duplicate native function: " + name)
        result[name] = raw[match.start():raw.index(b"\nend\n", match.start()) + 5]
    return result


def apply_extension(parent):
    need(not sys.flags.optimize, "assertions must remain enabled")
    spec = json.loads((HERE / "source-contract.json").read_bytes())
    need(spec["parent_sha256"] == PARENT, "fixed parent identity differs")
    need(set(spec["native_dependencies"]) == DEPENDENCIES, "native dependency inventory differs")
    need(set(spec["kernel_files"]) == {"unary.hepta", "reciprocal.hepta"}, "kernel inventory differs")
    before = bodies(parent)
    need(not (ADDED & before.keys()), "integral reciprocal already projected")
    for name, digest in spec["native_dependencies"].items():
        need(name in before and sha(before[name]) == digest, "native dependency differs: " + name)
    kernels = {}
    for name, digest in spec["kernel_files"].items():
        kernels[name] = (HERE / name).read_bytes()
        need(sha(kernels[name]) == digest, "native kernel differs: " + name)
    old = before["unary"]
    saved = old.replace(b"fn unary(", b"fn integral_reciprocal_previous_unary(", 1)
    need(parent.count(old) == 1, "ambiguous previous unary dispatcher")
    suffix = kernels["unary.hepta"] + kernels["reciprocal.hepta"]
    candidate = parent.replace(old, saved, 1) + suffix
    after = bodies(candidate)
    need(after.keys() == before.keys() | ADDED, "native function inventory differs")
    need(all(after[name] == value for name, value in before.items() if name != "unary"),
         "unrelated native function changed")
    need(candidate[:-len(suffix)].replace(saved, old, 1) == parent, "complete parent byte inverse failed")
    return candidate


def project(parent):
    need(sha(parent) == PARENT and len(bodies(parent)) == 898, "exact 898 parent required")
    return apply_extension(parent)


def verify(parent, candidate):
    need(candidate == project(parent), "complete integral reciprocal source differs")
    return {"schema": "heptatorch.integral-reciprocal-source.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "source_sha256": sha(candidate), "parent_sha256": sha(parent), "functions": len(bodies(candidate)),
            "whole_source_inverse_verified": True, "new_functions": sorted(ADDED),
            "operation": 17, "input_dtypes": [1, 2], "output_dtype": 0, "rank": [0, 4],
            "native_execution_performed": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    parent = a.parent_source.read_bytes()
    candidate = project(parent)
    report = verify(parent, candidate)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    (a.output / "projection.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    argv = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
            "--runtime", str(aggregate), "--name", "native-integral-reciprocal",
            "--prefix", "integralrecip", "--output", str(a.output / "source")]
    if a.expected_build:
        argv += ["--expected-build", str(a.expected_build)]
    subprocess.run(argv, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
