#!/usr/bin/env python3
"""Add native Half/BFloat16 reciprocal to a source-bound HIA runtime."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
NEW_NAMES = {"half_reciprocal_previous_unary", "native_half_reciprocal", "native_half_reciprocal_word"}
DEPENDENCIES = {
    'dist_probability_stride',
    'dptr',
    'dtype_width',
    'getw',
    'half_mul_cast',
    'half_mul_inner_extent',
    'half_mul_nan_word',
    'half_mul_to_f32',
    'half_narrow_bf16',
    'half_widen_bf16',
    'integer_as_f32',
    'integer_i64_to_f32',
    'integer_i64_to_f64',
    'integer_pointwise_layout',
    'divf',
    'object_address',
    'packf',
    'shrjam',
    'so_data_base',
    'so_uget',
    'taddr',
    'tensor_dtype',
    'terror',
    'tget',
    'typed_descriptor',
    'typed_store',
    'valid',
    'widen32',
    'widen_f16',
    'wrapped_f64_to_f32',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def bodies(raw):
    result = {}
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw, re.M):
        name = match[1].decode()
        need(name not in result, "duplicate HIA function: " + name)
        end = raw.index(b"\nend\n", match.start()) + 5
        result[name] = raw[match.start():end]
    return result


def apply_extension(parent):
    """Compose with independent extensions when native dependencies are identical."""
    before = bodies(parent)
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    need(set(contract["native_dependencies"]) == DEPENDENCIES, "Half reciprocal dependency inventory changed")
    need(set(contract["kernel_files"]) == {"unary.hepta", "reciprocal.hepta"}, "Half reciprocal source inventory changed")
    for name, digest in contract["native_dependencies"].items():
        need(name in before and sha(before[name]) == digest,
             "Half reciprocal dependency changed: " + name)
    need("unary" in before and not (before.keys() & NEW_NAMES),
         "expected an unprojected unary dispatcher")
    sources = {}
    for name, digest in contract["kernel_files"].items():
        raw = (HERE / name).read_bytes()
        need(sha(raw) == digest, "Half reciprocal source differs: " + name)
        sources[name] = raw
    original = before["unary"]
    previous = original.replace(b"fn unary(", b"fn half_reciprocal_previous_unary(", 1)
    need(parent.count(original) == 1, "ambiguous unary dispatcher")
    candidate = parent.replace(original, previous, 1) + sources["unary.hepta"] + sources["reciprocal.hepta"]
    after = bodies(candidate)
    need(after.keys() == before.keys() | NEW_NAMES, "unexpected function inventory")
    need(all(after[name] == body for name, body in before.items() if name != "unary"),
         "unrelated native function changed")
    suffix = sources["unary.hepta"] + sources["reciprocal.hepta"]
    inverse = candidate[:-len(suffix)].replace(previous, original, 1)
    need(inverse == parent, "whole-source inverse failed")
    return candidate


def project(parent):
    need(sha(parent) == PARENT, "the exact fixed858 parent is required")
    return apply_extension(parent)


def verify(parent, candidate):
    expected = apply_extension(parent)
    need(candidate == expected, "native source differs from Half reciprocal projection")
    return {"schema": "heptatorch.half-reciprocal-source.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "parent_functions": len(bodies(parent)), "functions": len(bodies(candidate)),
            "new_functions": sorted(NEW_NAMES), "whole_source_inverse_verified": True,
            "native_execution_performed_here": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    need(not sys.flags.optimize, "assertions must remain enabled")
    parent = a.parent_source.read_bytes()
    candidate = project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    report = verify(parent, candidate)
    (a.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    argv = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
            "--runtime", str(aggregate), "--name", "native-half-reciprocal", "--prefix", "halfreciprocal",
            "--output", str(a.output / "source")]
    if a.expected_build:
        argv += ["--expected-build", str(a.expected_build)]
    subprocess.run(argv, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
