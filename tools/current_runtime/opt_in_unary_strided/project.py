#!/usr/bin/env python3
"""Extend the common sign/frac runtime with native strided F32 unary inputs."""
import argparse
import hashlib
import importlib.util
import json
from functools import lru_cache
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CHANGED = {"opt_in_sign_f32", "opt_in_round_f32"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=4)
def bodies(raw):
    result = {}
    for match in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw):
        name = match.group(1).decode()
        if name in result:
            raise ValueError("ambiguous native function: " + name)
        start = match.start()
        result[name] = raw[start:raw.index(b"\nend\n", start) + 5]
    return result


def body(raw, name):
    return bodies(raw)[name]


def sign_frac():
    path = HERE.parent / "opt_in_sign_frac_autograd/project.py"
    spec = importlib.util.spec_from_file_location("strided_sign_frac_parent", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def apply_extension(parent):
    """Replace two pinned functions and preserve all independent additions."""
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    if set(contract["parent_function_sha256"]) != CHANGED:
        raise ValueError("unexpected unary strided function inventory")
    result, replacements = parent, {}
    for name in sorted(CHANGED):
        old = body(parent, name)
        new = (HERE / (name + ".hepta")).read_bytes()
        if sha(old) != contract["parent_function_sha256"][name]:
            raise ValueError("unary predecessor function changed: " + name)
        if sha(new) != contract["native_function_sha256"][name]:
            raise ValueError("unary native source changed: " + name)
        if body(new, name) != new or result.count(old) != 1:
            raise ValueError("ambiguous unary function replacement: " + name)
        result = result.replace(old, new, 1)
        replacements[name] = (old, new)
    inverse = result
    for old, new in replacements.values():
        if inverse.count(new) != 1:
            raise ValueError("ambiguous unary source inverse")
        inverse = inverse.replace(new, old, 1)
    if inverse != parent:
        raise ValueError("whole source inverse differs")
    return result


def project(parent):
    return apply_extension(sign_frac().project(parent))


def verify(parent, candidate):
    previous = sign_frac().project(parent)
    if candidate != apply_extension(previous):
        raise ValueError("candidate does not reproduce the native unary extension")
    names = re.findall(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", previous)
    unchanged = [name.decode() for name in names if name.decode() not in CHANGED]
    if any(body(previous, name) != body(candidate, name) for name in unchanged):
        raise ValueError("unrelated native function changed")
    return {
        "schema": "heptatorch.strided-f32-unary-source.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
        "parent_sha256": sha(parent), "sign_frac_parent_sha256": sha(previous),
        "source_sha256": sha(candidate), "functions": len(names),
        "changed_functions": sorted(CHANGED), "unchanged_functions": len(unchanged),
        "whole_source_inverse_verified": True,
        "wire_operations": {"sign": 18, "trunc": 19, "floor": 20, "ceil": 21, "frac": 22},
        "dtype": "F32", "rank": [0, 4], "native_stride_aware_loads_and_stores": True,
        "existing_numerical_and_backward_functions_unchanged": True,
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
               "--runtime", str(aggregate), "--name", "native-f32-unary-strided",
               "--prefix", "unarystrided", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
