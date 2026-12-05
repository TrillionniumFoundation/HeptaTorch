#!/usr/bin/env python3
"""Extend the pinned F64 unary traversal to valid strided Tensor inputs."""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=4)
def function_offsets(source):
    """Index starts once per immutable source; keep duplicates for rejection."""
    starts = {}
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", source, re.M):
        starts.setdefault(match.group(1).decode(), []).append(match.start())
    return {name: tuple(offsets) for name, offsets in starts.items()}


def body(source, name):
    starts = function_offsets(source).get(name, ())
    if len(starts) != 1:
        raise ValueError("expected one native function: " + name)
    start = starts[0]
    return source[start:source.index(b"\nend\n", start) + 5]


def contract():
    result = json.loads((HERE / "source-contract.json").read_bytes())
    if result["schema"] != "heptatorch.f64-unary-strided-source.v1":
        raise ValueError("unexpected F64 unary source contract")
    if result["changed_functions"] != ["opt_in_f64_unary"]:
        raise ValueError("unexpected changed-function set")
    if sha((HERE / "unary.hepta").read_bytes()) != result["kernel_sha256"]:
        raise ValueError("native F64 unary kernel changed")
    return result


def transform(parent):
    """Check the predecessor and every reused numeric/layout dependency."""
    pins = contract()
    old = body(parent, "opt_in_f64_unary")
    if sha(old) != pins["parent_function_sha256"]:
        raise ValueError("unexpected F64 unary predecessor")
    for name, digest in pins["unchanged_functions"].items():
        if sha(body(parent, name)) != digest:
            raise ValueError("unchanged F64 unary dependency differs: " + name)
    new = (HERE / "unary.hepta").read_bytes()
    if body(new, "opt_in_f64_unary") != new:
        raise ValueError("the HIA file must contain precisely one complete function")
    result = parent.replace(old, new, 1)
    if result.replace(new, old, 1) != parent:
        raise ValueError("source inverse did not recover every parent byte")
    return result


def project(parent):
    if sha(parent) != contract()["parent_source_sha256"]:
        raise ValueError("the qualified 851-function predecessor is required")
    return transform(parent)


def source_report(parent, candidate, composed=False):
    expected = transform(parent) if composed else project(parent)
    if candidate != expected:
        raise ValueError("candidate differs from the exact native projection")
    names = re.findall(rb"^fn ([A-Za-z0-9_]+)\(", parent, re.M)
    if names != re.findall(rb"^fn ([A-Za-z0-9_]+)\(", candidate, re.M):
        raise ValueError("native function inventory changed")
    for name in names:
        if name != b"opt_in_f64_unary" and body(parent, name.decode()) != body(candidate, name.decode()):
            raise ValueError("unrelated native function changed")
    pins = contract()
    return {"schema": "heptatorch.f64-unary-strided-source-review.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_source_sha256": sha(parent),
            "source_sha256": sha(candidate), "functions": len(names),
            "changed_functions": pins["changed_functions"],
            "kernel_sha256": pins["kernel_sha256"],
            "unchanged_functions": pins["unchanged_functions"],
            "all_unrelated_functions_byte_identical": True,
            "exact_inverse_verified": True, "composed_parent": composed,
            "native_executed": False, "canonical_credit": False,
            "full_unary_declaration_contracts_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parent = args.parent_source.read_bytes()
    result = project(parent)
    report = source_report(parent, result)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(result)
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-f64-unary-strided",
               "--prefix", "f64strided", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
